import itertools
import os
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

# Must be set before the auth modules are used.
os.environ.setdefault("JWT_SECRET", "test-jwt-secret")
os.environ.setdefault("OTP_SECRET", "test-otp-secret")

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.auth import routes
from backend.auth.model import User, EmailVerification

EMAIL = "student@school.org"
PASSWORD = "correct-horse-1"


@pytest.fixture
def env(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    User.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False)

    def override_get_db():
        db = Session()
        try:
            yield db
        finally:
            db.close()

    app = FastAPI()
    app.include_router(routes.router)
    app.dependency_overrides[routes.get_db] = override_get_db

    mail = SimpleNamespace(fail=False, sent=[])

    async def fake_send_otp_email(email, otp):
        if mail.fail:
           raise RuntimeError("mock email provider failure")
        mail.sent.append(("verify", email, otp))

    async def fake_send_reset_email(email, otp):
        if mail.fail:
          raise RuntimeError("mock email provider failure")
        mail.sent.append(("reset", email, otp))

    codes = itertools.count(111111, 111111)

    monkeypatch.setattr(routes, "send_otp_email", fake_send_otp_email)
    monkeypatch.setattr(routes, "send_password_reset_email", fake_send_reset_email)
    monkeypatch.setattr(routes, "generate_otp", lambda: str(next(codes)))
    monkeypatch.delenv("SHOWCASE_MODE", raising=False)
    monkeypatch.delenv("TRUSTED_PROXY_HOPS", raising=False)
    monkeypatch.delenv("RENDER", raising=False)
    routes._login_failures.clear()

    yield SimpleNamespace(client=TestClient(app), Session=Session, mail=mail)

    routes._login_failures.clear()


def register(env, email=EMAIL, password=PASSWORD):
    return env.client.post(
        "/auth/register", json={"email": email, "password": password}
    )


def verify(env, otp, email=EMAIL):
    return env.client.post("/auth/verify-otp", json={"email": email, "otp": otp})


def login(env, password=PASSWORD, email=EMAIL, headers=None):
    return env.client.post(
        "/auth/login",
        json={"email": email, "password": password},
        headers=headers or {},
    )


def get_user(env, email=EMAIL):
    with env.Session() as session:
        return session.execute(
            select(User).where(User.email == email)
        ).scalar_one()


def set_otp_age(env, seconds, email=EMAIL):
    """Pretend the current OTP was issued `seconds` ago."""
    with env.Session() as session:
        user = session.execute(
            select(User).where(User.email == email)
        ).scalar_one()
        verification = session.execute(
            select(EmailVerification).where(
                EmailVerification.user_id == user.id
            )
        ).scalar_one()
        verification.expires_at = (
            datetime.now(timezone.utc)
            + routes.OTP_VALIDITY
            - timedelta(seconds=seconds)
        )
        session.commit()


# ----- Registration and OTP delivery -----------------------------------

def test_register_creates_unverified_user_and_sends_otp(env):
    response = register(env)

    assert response.status_code == 201
    assert response.json()["is_verified"] is False
    assert env.mail.sent == [("verify", EMAIL, "111111")]
    assert get_user(env).is_verified is False


def test_register_delivery_failure_returns_502_and_stays_unverified(env):
    env.mail.fail = True

    response = register(env)

    assert response.status_code == 502
    assert get_user(env).is_verified is False
    assert env.mail.sent == []


def test_resend_allowed_immediately_after_delivery_failure(env):
    env.mail.fail = True
    register(env)
    env.mail.fail = False

    response = env.client.post("/auth/resend-otp", json={"email": EMAIL})

    assert response.status_code == 200
    assert env.mail.sent == [("verify", EMAIL, "222222")]


def test_verify_otp_marks_user_verified_and_allows_login(env):
    register(env)

    assert verify(env, "111111").status_code == 200
    assert get_user(env).is_verified is True
    assert login(env).status_code == 200


def test_unverified_login_is_forbidden(env):
    register(env)

    assert login(env).status_code == 403


def test_verify_rejects_wrong_otp_and_locks_after_five_attempts(env):
    register(env)

    for _ in range(routes.MAX_OTP_ATTEMPTS):
        assert verify(env, "000000").status_code == 400

    assert verify(env, "111111").status_code == 429
    assert get_user(env).is_verified is False


def test_verify_rejects_expired_otp(env):
    register(env)
    set_otp_age(env, routes.OTP_VALIDITY.total_seconds() + 1)

    assert verify(env, "111111").status_code == 400
    assert get_user(env).is_verified is False


def test_resend_cooldown_blocks_rapid_resend(env):
    register(env)

    response = env.client.post("/auth/resend-otp", json={"email": EMAIL})

    assert response.status_code == 429
    assert "Retry-After" in response.headers
    assert len(env.mail.sent) == 1


def test_resend_after_cooldown_issues_new_otp_and_invalidates_old(env):
    register(env)
    set_otp_age(env, 61)

    assert env.client.post("/auth/resend-otp", json={"email": EMAIL}).status_code == 200
    assert verify(env, "111111").status_code == 400
    assert verify(env, "222222").status_code == 200


# ----- Unverified-email takeover protection ----------------------------

def test_reregister_unverified_replaces_password_and_otp(env):
    register(env, password="attacker-password-1")
    set_otp_age(env, 61)

    response = register(env, password=PASSWORD)

    assert response.status_code == 201
    assert verify(env, "111111").status_code == 400
    assert verify(env, "222222").status_code == 200
    assert login(env, password="attacker-password-1").status_code == 401
    assert login(env, password=PASSWORD).status_code == 200


def test_reregister_unverified_respects_cooldown(env):
    register(env)

    assert register(env).status_code == 429
    assert len(env.mail.sent) == 1


def test_register_verified_email_conflicts(env):
    register(env)
    verify(env, "111111")

    assert register(env, password="another-password-1").status_code == 409
    assert login(env, password=PASSWORD).status_code == 200


# ----- Login rate limiting ---------------------------------------------

def test_login_rate_limit_blocks_after_repeated_failures(env):
    for _ in range(routes.MAX_LOGIN_FAILURES):
        assert login(env, email="nobody@school.org").status_code == 401

    assert login(env, email="nobody@school.org").status_code == 429


def test_login_rate_limit_is_per_client_ip_behind_trusted_proxy(env, monkeypatch):
    monkeypatch.setenv("TRUSTED_PROXY_HOPS", "1")
    attacker = {"X-Forwarded-For": "1.1.1.1"}
    other_user = {"X-Forwarded-For": "2.2.2.2"}

    for _ in range(routes.MAX_LOGIN_FAILURES):
        assert login(env, email="nobody@school.org", headers=attacker).status_code == 401

    assert login(env, email="nobody@school.org", headers=attacker).status_code == 429
    assert login(env, email="nobody@school.org", headers=other_user).status_code == 401


# ----- Password reset --------------------------------------------------

def test_forgot_password_unknown_email_is_generic_and_sends_nothing(env):
    response = env.client.post(
        "/auth/forgot-password",
        json={"email": "nobody@school.org"},
    )

    assert response.status_code == 200
    assert env.mail.sent == []


def test_forgot_password_delivery_failure_allows_immediate_retry(env):
    register(env)
    verify(env, "111111")
    env.mail.sent.clear()

    env.mail.fail = True
    assert env.client.post(
        "/auth/forgot-password",
        json={"email": EMAIL},
    ).status_code == 502

    env.mail.fail = False
    assert env.client.post(
        "/auth/forgot-password",
        json={"email": EMAIL},
    ).status_code == 200
    assert env.mail.sent == [("reset", EMAIL, "333333")]

    reset = env.client.post(
        "/auth/reset-password",
        json={
            "email": EMAIL,
            "otp": "333333",
            "new_password": "brand-new-pass-1",
        },
    )
    assert reset.status_code == 200
    assert login(env, password="brand-new-pass-1").status_code == 200


# ----- Showcase-mode guard ---------------------------------------------

def test_showcase_mode_is_never_active_on_render(monkeypatch):
    monkeypatch.setenv("SHOWCASE_MODE", "true")
    monkeypatch.setattr(routes, "DATABASE_URL", "sqlite:///local.db")
    monkeypatch.delenv("RENDER", raising=False)
    assert routes.is_showcase_mode() is True

    monkeypatch.setenv("RENDER", "true")
    assert routes.is_showcase_mode() is False
