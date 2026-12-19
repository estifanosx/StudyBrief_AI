import math
import os
import time
import logging
from collections import OrderedDict, deque
from datetime import datetime, timezone, timedelta

import jwt
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth.database import get_db, DATABASE_URL
from backend.auth.model import User, EmailVerification, PasswordReset
from backend.auth.schemas import (
    RegisterRequest,
    VerifyOTPRequest,
    LoginRequest,
    ResendOTPRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)
from backend.auth.security import hash_password, verify_password
from backend.auth.otp import generate_otp, hash_otp, verify_otp
from backend.auth.email import send_otp_email, send_password_reset_email


load_dotenv()

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# OTP policy. OTP_VALIDITY must match the "expires in 5 minutes" text
# in backend/auth/email.py.
OTP_VALIDITY = timedelta(minutes=5)
OTP_RESEND_COOLDOWN = timedelta(seconds=60)
MAX_OTP_ATTEMPTS = 5


# Login rate limiting.
# A login is blocked when ANY of these counters is exhausted:
#   - the (email, client IP) pair: stops guessing from one place
#   - the email alone: stops distributed guessing against one account
#   - the client IP alone: stops one client spraying many accounts
MAX_LOGIN_FAILURES = 10          # per email + IP pair
MAX_LOGIN_FAILURES_PER_EMAIL = 30
MAX_LOGIN_FAILURES_PER_IP = 50
LOGIN_WINDOW_SECONDS = 15 * 60
MAX_TRACKED_LOGIN_KEYS = 10_000

# Bounded, in-memory storage. This is a single-process safeguard,
# not a replacement for shared production rate limiting.
_login_failures = OrderedDict()


def _login_blocked(key: str, limit: int = MAX_LOGIN_FAILURES) -> bool:
    failures = _login_failures.get(key)

    if failures is None:
        return False

    now = time.monotonic()

    while failures and now - failures[0] > LOGIN_WINDOW_SECONDS:
        failures.popleft()

    if not failures:
        _login_failures.pop(key, None)
        return False

    _login_failures.move_to_end(key)
    return len(failures) >= limit


def _record_login_failure(key: str) -> None:
    now = time.monotonic()

    failures = _login_failures.get(key)

    if failures is None:
        # Prevent unbounded memory growth from arbitrary email addresses.
        while len(_login_failures) >= MAX_TRACKED_LOGIN_KEYS:
            _login_failures.popitem(last=False)

        failures = deque()
        _login_failures[key] = failures

    while failures and now - failures[0] > LOGIN_WINDOW_SECONDS:
        failures.popleft()

    failures.append(now)
    _login_failures.move_to_end(key)


def _client_ip(request: Request) -> str:
    """Return the client IP.

    X-Forwarded-For is only trusted when TRUSTED_PROXY_HOPS is set to the
    number of proxies in front of the app; the address is then taken that
    many entries from the right, because anything further left can be
    forged by the client.
    """
    try:
        hops = int(os.getenv("TRUSTED_PROXY_HOPS", "0") or 0)
    except ValueError:
        hops = 0

    if hops > 0:
        forwarded = request.headers.get("x-forwarded-for", "")
        parts = [part.strip() for part in forwarded.split(",") if part.strip()]

        if len(parts) >= hops:
            return parts[-hops]

    return request.client.host if request.client else "unknown"


def _login_keys(email: str, ip: str):
    return (
        (f"pair:{email}|{ip}", MAX_LOGIN_FAILURES),
        (f"email:{email}", MAX_LOGIN_FAILURES_PER_EMAIL),
        (f"ip:{ip}", MAX_LOGIN_FAILURES_PER_IP),
    )


def _aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _resend_wait_seconds(expires_at: datetime, now: datetime) -> int:
    """Seconds left before another code may be issued (0 if allowed).

    The issue time is derived from the expiry, so no schema change is needed.
    A record whose expiry was forced to 'now' after a failed email delivery
    is treated as issued long ago, so the user can retry immediately.
    """
    issued_at = _aware(expires_at) - OTP_VALIDITY
    remaining = (issued_at + OTP_RESEND_COOLDOWN) - now
    return max(0, math.ceil(remaining.total_seconds()))


def _cooldown_error(wait_seconds: int) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail=f"Please wait {wait_seconds} seconds before requesting a new code.",
        headers={"Retry-After": str(wait_seconds)}
    )


def is_showcase_mode():
    return (
        os.getenv("SHOWCASE_MODE", "false").strip().lower() == "true"
        and DATABASE_URL.startswith("sqlite")
        # Never allow showcase mode on a hosted (Render) deployment.
        and not os.getenv("RENDER")
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    showcase_mode = is_showcase_mode()

    existing_user = db.execute(
        select(User).where(User.email == request.email)
    ).scalar_one_or_none()

    if existing_user and existing_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    hashed_password = hash_password(request.password)

    # An unverified account has never proven ownership of the mailbox, so
    # registering again replaces its password and OTP. This stops someone
    # from squatting on another person's email address.
    verification = None

    if existing_user is not None and not showcase_mode:
        verification = db.execute(
            select(EmailVerification).where(
                EmailVerification.user_id == existing_user.id
            )
        ).scalar_one_or_none()

        if verification is not None:
            wait = _resend_wait_seconds(
                verification.expires_at,
                datetime.now(timezone.utc)
            )

            if wait > 0:
                raise _cooldown_error(wait)

    otp = None

    try:
        if existing_user is None:
            new_user = User(
                email=str(request.email),
                password_hash=hashed_password,
                is_verified=showcase_mode
            )
            db.add(new_user)
            db.flush()
        else:
            new_user = existing_user
            new_user.password_hash = hashed_password

            if showcase_mode:
                new_user.is_verified = True

        if not showcase_mode:
            otp = generate_otp()
            otp_digest = hash_otp(otp)
            expires_at = datetime.now(timezone.utc) + OTP_VALIDITY

            if verification is None:
                verification = EmailVerification(
                    user_id=new_user.id,
                    otp_hash=otp_digest,
                    expires_at=expires_at,
                    attempts=0
                )
                db.add(verification)
            else:
                verification.otp_hash = otp_digest
                verification.expires_at = expires_at
                verification.attempts = 0

        db.commit()
        db.refresh(new_user)

    except Exception:
        db.rollback()
        logger.exception("Account creation failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create account"
        )

    if not showcase_mode:
        try:
            await send_otp_email(new_user.email, otp)

        except Exception:
            logger.exception("OTP email delivery failed")

            # Expire the existing OTP so the user can resend immediately.
            # The account stays unverified.
            try:
                verification.expires_at = datetime.now(timezone.utc)
                db.commit()
            except Exception:
                db.rollback()
                logger.exception("Could not expire failed-delivery OTP")

            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=(
                    "Account created, but email delivery failed. "
                    "Use resend to get a new code."
                )
            )

    return {
        "message": (
            "Showcase account created successfully."
            if showcase_mode
            else "Verification code sent to your email."
        ),
        "user_id": new_user.id,
        "email": new_user.email,
        "is_verified": new_user.is_verified
    }


@router.post("/resend-otp")
async def resend_otp(
    request: ResendOTPRequest,
    db: Session = Depends(get_db)
):
    if is_showcase_mode():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP verification is disabled in showcase mode."
        )

    user = db.execute(
        select(User).where(User.email == request.email)
    ).scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already verified"
        )

    verification = db.execute(
        select(EmailVerification).where(
            EmailVerification.user_id == user.id
        )
    ).scalar_one_or_none()

    if not verification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Verification record not found"
        )

    now = datetime.now(timezone.utc)
    wait = _resend_wait_seconds(verification.expires_at, now)

    if wait > 0:
        raise _cooldown_error(wait)

    otp = generate_otp()

    verification.otp_hash = hash_otp(otp)
    verification.expires_at = now + OTP_VALIDITY
    verification.attempts = 0

    try:
        await send_otp_email(user.email, otp)
        db.commit()

    except Exception:
        db.rollback()
        logger.exception("OTP resend email failed")

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not resend verification email."
        )

    return {
        "message": "A new verification code has been sent.",
        "email": user.email
    }


@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    generic_response = {
        "message": (
            "If an account exists for that email, "
            "a password reset code has been sent."
        )
    }

    user = db.execute(
        select(User).where(User.email == request.email)
    ).scalar_one_or_none()

    if not user or not user.is_verified:
        return generic_response

    existing_reset = db.execute(
        select(PasswordReset).where(
            PasswordReset.user_id == user.id
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)

    if existing_reset and _resend_wait_seconds(
        existing_reset.expires_at, now
    ) > 0:
        return generic_response

    otp = generate_otp()

    password_reset = existing_reset or PasswordReset(
        user_id=user.id
    )

    password_reset.otp_hash = hash_otp(otp)
    password_reset.expires_at = now + OTP_VALIDITY
    password_reset.attempts = 0

    try:
        db.add(password_reset)
        db.commit()

    except Exception:
        db.rollback()
        logger.exception("Password reset record creation failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not process password reset request."
        )

    try:
        await send_password_reset_email(user.email, otp)

    except Exception:
        logger.exception("Password reset email delivery failed")

        # Expire the undelivered code so the user can request another
        # one immediately instead of waiting out its validity period.
        try:
            password_reset.expires_at = datetime.now(timezone.utc)
            db.commit()
        except Exception:
            db.rollback()
            logger.exception("Could not expire failed-delivery reset code")

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not send password reset email."
        )

    return generic_response


@router.post("/reset-password")
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    user = db.execute(
        select(User).where(User.email == request.email)
    ).scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset code."
        )

    # Lock the reset record to prevent parallel attempt-counter bypass.
    password_reset = db.execute(
        select(PasswordReset)
        .where(PasswordReset.user_id == user.id)
        .with_for_update()
    ).scalar_one_or_none()

    if not password_reset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset code."
        )

    if password_reset.attempts >= MAX_OTP_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many attempts. Request a new reset code."
        )

    expires_at = _aware(password_reset.expires_at)

    if datetime.now(timezone.utc) > expires_at:
        db.delete(password_reset)
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset code."
        )

    if not verify_otp(request.otp, password_reset.otp_hash):
        password_reset.attempts += 1
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect reset code."
        )

    user.password_hash = hash_password(request.new_password)
    db.delete(password_reset)

    try:
        db.commit()

    except Exception:
        db.rollback()
        logger.exception("Password reset failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not reset password."
        )

    return {
        "message": "Password reset successfully. You can now log in."
    }


@router.post("/verify-otp")
def verify_email(
    request: VerifyOTPRequest,
    db: Session = Depends(get_db)
):
    if is_showcase_mode():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP verification is disabled in showcase mode."
        )

    user = db.execute(
        select(User).where(User.email == request.email)
    ).scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already verified"
        )

    # Lock the verification record to prevent parallel attempt-counter bypass.
    verification = db.execute(
        select(EmailVerification)
        .where(EmailVerification.user_id == user.id)
        .with_for_update()
    ).scalar_one_or_none()

    if not verification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Verification code not found"
        )

    if verification.attempts >= MAX_OTP_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many attempts. Request a new OTP."
        )

    expires_at = _aware(verification.expires_at)

    if datetime.now(timezone.utc) > expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP expired. Request a new one."
        )

    if not verify_otp(request.otp, verification.otp_hash):
        verification.attempts += 1
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect OTP"
        )

    user.is_verified = True
    db.delete(verification)
    db.commit()

    return {
        "message": "Email verified successfully!",
        "email": user.email,
        "is_verified": True
    }


@router.post("/login")
def login(
    request: LoginRequest,
    http_request: Request,
    db: Session = Depends(get_db)
):
    email_key = str(request.email).lower()
    client_ip = _client_ip(http_request)
    keys = _login_keys(email_key, client_ip)

    if any(_login_blocked(key, limit) for key, limit in keys):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Try again in 15 minutes.",
            headers={"Retry-After": str(LOGIN_WINDOW_SECONDS)}
        )

    user = db.execute(
        select(User).where(User.email == request.email)
    ).scalar_one_or_none()

    if not user or not verify_password(
        request.password,
        user.password_hash
    ):
        for key, _limit in keys:
            _record_login_failure(key)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Only the pair counter is cleared on success, so a successful login to
    # one's own account cannot be used to reset the per-IP or per-email counters.
    _login_failures.pop(keys[0][0], None)

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email first"
        )

    secret = os.getenv("JWT_SECRET")

    if not secret:
        raise RuntimeError("JWT_SECRET is missing from .env")

    algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    expiration_minutes = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=expiration_minutes
    )

    payload = {
        "sub": str(user.id),
        "exp": expires_at
    }

    access_token = jwt.encode(
        payload,
        secret,
        algorithm=algorithm
    )

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer"
    }