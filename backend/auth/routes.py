
import os
import time
import logging
from collections import OrderedDict, deque
from datetime import datetime, timezone, timedelta

import jwt
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, status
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


# Login rate limiting.
MAX_LOGIN_FAILURES = 10
LOGIN_WINDOW_SECONDS = 15 * 60
MAX_TRACKED_LOGIN_KEYS = 10_000

# Bounded, in-memory storage. This is a single-process safeguard,
# not a replacement for shared production rate limiting.
_login_failures = OrderedDict()


def _login_blocked(key: str) -> bool:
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
    return len(failures) >= MAX_LOGIN_FAILURES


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


def is_showcase_mode():
    return (
        os.getenv("SHOWCASE_MODE", "false").strip().lower() == "true"
        and DATABASE_URL.startswith("sqlite")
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

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    hashed_password = hash_password(request.password)

    new_user = User(
        email=str(request.email),
        password_hash=hashed_password,
        is_verified=showcase_mode
    )

    try:
        db.add(new_user)
        db.flush()

        if not showcase_mode:
            otp = generate_otp()
            otp_digest = hash_otp(otp)

            verification = EmailVerification(
                user_id=new_user.id,
                otp_hash=otp_digest,
                expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
                attempts=0
            )

            db.add(verification)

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
    expires_at = verification.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if now < expires_at:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Please wait until your current OTP expires."
        )

    otp = generate_otp()

    verification.otp_hash = hash_otp(otp)
    verification.expires_at = now + timedelta(minutes=5)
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

    if existing_reset:
        expires_at = existing_reset.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if now < expires_at:
            return generic_response

    otp = generate_otp()

    password_reset = existing_reset or PasswordReset(
        user_id=user.id
    )

    password_reset.otp_hash = hash_otp(otp)
    password_reset.expires_at = now + timedelta(minutes=5)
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

    if password_reset.attempts >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many attempts. Request a new reset code."
        )

    expires_at = password_reset.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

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

    if verification.attempts >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many attempts. Request a new OTP."
        )

    expires_at = verification.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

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
    db: Session = Depends(get_db)
):
    login_key = str(request.email).lower()

    if _login_blocked(login_key):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Try again in 15 minutes."
        )

    user = db.execute(
        select(User).where(User.email == request.email)
    ).scalar_one_or_none()

    if not user or not verify_password(
        request.password,
        user.password_hash
    ):
        _record_login_failure(login_key)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    _login_failures.pop(login_key, None)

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
