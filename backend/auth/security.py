import bcrypt

MAX_PASSWORD_BYTES = 72  # bcrypt ignores or rejects anything beyond this


def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")

    if len(password_bytes) > MAX_PASSWORD_BYTES:
        # Never silently truncate.
        raise ValueError(
            f"Password exceeds bcrypt's {MAX_PASSWORD_BYTES}-byte limit."
        )

    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed.decode("utf-8")


def verify_password(password: str, hashed_password: str) -> bool:
    try:
        password_bytes = password.encode("utf-8")
    except UnicodeEncodeError:
        return False

    if len(password_bytes) > MAX_PASSWORD_BYTES:
        # No stored hash can match a password this long.
        return False

    try:
        return bcrypt.checkpw(
            password_bytes,
            hashed_password.encode("utf-8")
        )
    except ValueError:
        # Malformed stored hash: treat as a failed login, not a 500.
        return False