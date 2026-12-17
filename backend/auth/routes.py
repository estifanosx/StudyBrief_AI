
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth.database import get_db
from backend.auth.model import User, EmailVerification
from backend.auth.schemas import RegisterRequest, VerifyOTPRequest
from backend.auth.security import hash_password
from backend.auth.otp import generate_otp, hash_otp, verify_otp
from backend.auth.email import send_otp_email


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    result = db.execute(
        select(User).where(User.email == request.email)
    )

    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    hashed_password = hash_password(request.password)

    new_user = User(
        email=str(request.email),
        password_hash=hashed_password
    )

    try:
        db.add(new_user)
        db.flush()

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
        raise HTTPException(
            status_code=500,
            detail="Could not create account"
        )

    try:
        await send_otp_email(new_user.email, otp)

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Account created, but email delivery failed."
        )

    return {
        "message": "Verification code sent to your email.",
        "user_id": new_user.id,
        "email": new_user.email
    }



@router.post("/verify-otp")
def verify_email(
    request: VerifyOTPRequest,
    db: Session = Depends(get_db)
):
    user = db.execute(
        select(User).where(User.email == request.email)
    ).scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.is_verified:
        raise HTTPException(
            status_code=400,
            detail="Email already verified"
        )

    verification = db.execute(
        select(EmailVerification).where(
            EmailVerification.user_id == user.id
        )
    ).scalar_one_or_none()

    if not verification:
        raise HTTPException(
            status_code=404,
            detail="Verification code not found"
        )

    if verification.attempts >= 5:
        raise HTTPException(
            status_code=429,
            detail="Too many attempts. Request a new OTP."
        )

    expires_at = verification.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if datetime.now(timezone.utc) > expires_at:
        raise HTTPException(
            status_code=400,
            detail="OTP expired. Request a new one."
        )

    if not verify_otp(request.otp, verification.otp_hash):
        verification.attempts += 1
        db.commit()

        raise HTTPException(
            status_code=400,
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
