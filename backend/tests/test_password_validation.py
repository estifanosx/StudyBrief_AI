import pytest
from pydantic import ValidationError

from backend.auth.schemas import RegisterRequest, ResetPasswordRequest
from backend.auth.security import hash_password, verify_password

EMAIL = "student@school.org"

AMHARIC_72_BYTES = "ሰላም" * 8
AMHARIC_75_BYTES = "ሰ" * 25
AFAAN_OROMO = "Ayyaana'aa-Barumsa1"


def register(password):
    return RegisterRequest(email=EMAIL, password=password)


def test_register_accepts_amharic_password_within_72_bytes():
    assert len(AMHARIC_72_BYTES.encode("utf-8")) == 72
    assert register(AMHARIC_72_BYTES).password == AMHARIC_72_BYTES


def test_register_rejects_amharic_password_over_72_bytes():
    assert len(AMHARIC_75_BYTES) == 25
    with pytest.raises(ValidationError):
        register(AMHARIC_75_BYTES)


def test_register_accepts_72_byte_ascii_password():
    assert register("a" * 72).password == "a" * 72


def test_register_rejects_73_byte_ascii_password():
    with pytest.raises(ValidationError):
        register("a" * 73)


def test_register_rejects_short_password():
    with pytest.raises(ValidationError):
        register("short")


def test_register_accepts_afaan_oromo_password():
    assert register(AFAAN_OROMO).password == AFAAN_OROMO


def test_reset_password_uses_same_byte_rules():
    ResetPasswordRequest(
        email=EMAIL,
        otp="123456",
        new_password=AMHARIC_72_BYTES,
    )

    with pytest.raises(ValidationError):
        ResetPasswordRequest(
            email=EMAIL,
            otp="123456",
            new_password=AMHARIC_75_BYTES,
        )


def test_register_rejects_nul_byte():
    with pytest.raises(ValidationError):
        register("abcdefgh\x00ijkl")


def test_register_rejects_lone_surrogate():
    with pytest.raises(ValidationError):
        register("abcdefgh\ud800")


def test_hash_and_verify_amharic_round_trip():
    hashed = hash_password(AMHARIC_72_BYTES)

    assert verify_password(AMHARIC_72_BYTES, hashed) is True
    assert verify_password("ሰላም" * 7, hashed) is False


def test_hash_password_never_truncates():
    with pytest.raises(ValueError):
        hash_password("a" * 73)


def test_verify_password_over_limit_returns_false_instead_of_raising():
    hashed = hash_password("correct-horse-1")

    assert verify_password("a" * 500, hashed) is False


def test_verify_password_malformed_hash_returns_false():
    assert verify_password("correct-horse-1", "not-a-bcrypt-hash") is False
