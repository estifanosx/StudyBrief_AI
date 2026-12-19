from pydantic import BaseModel, EmailStr, Field, field_validator

MAX_PASSWORD_BYTES = 72  # bcrypt limit, measured in UTF-8 bytes


def _validate_password_bytes(value: str) -> str:
    if "\x00" in value:
        raise ValueError("Password contains invalid characters.")

    try:
        byte_length = len(value.encode("utf-8"))
    except UnicodeEncodeError:
        # e.g. a lone surrogate sent through JSON
        raise ValueError("Password contains invalid characters.")

    if byte_length > MAX_PASSWORD_BYTES:
        raise ValueError(
            "Password is too long: it must be at most 72 bytes in UTF-8 "
            "(72 Latin letters or about 24 Amharic characters)."
        )

    return value


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def password_within_bcrypt_limit(cls, value: str) -> str:
        return _validate_password_bytes(value)


class VerifyOTPRequest(BaseModel):
    email: EmailStr
    otp: str = Field(pattern=r"^\d{6}$")


class LoginRequest(BaseModel):
    email: EmailStr
    # Over-long passwords simply fail verification; the cap only bounds payload size.
    password: str = Field(max_length=1024)


class ResendOTPRequest(BaseModel):
    email: EmailStr


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    otp: str = Field(pattern=r"^\d{6}$")
    new_password: str = Field(min_length=8)

    @field_validator("new_password")
    @classmethod
    def password_within_bcrypt_limit(cls, value: str) -> str:
        return _validate_password_bytes(value)