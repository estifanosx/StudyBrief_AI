
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth.database import get_db
from backend.auth.model import User, EmailVerification
from backend.auth.schemas import RegisterRequest
from backend.auth.security import hash_password
from backend.auth.otp import generate_otp, hash_otp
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
            status_code=status.HTTP_409_CONFLICT,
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
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create account"
        )

  
    try:
        await send_otp_email(new_user.email, otp)

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Account created, but email delivery failed. Please try resending the OTP."
        )

  
    return {
        "message": "Account created. Verification code sent to your email.",
        "user_id": new_user.id,
        "email": new_user.email
    }
