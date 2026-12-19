import asyncio
import json

import httpx
import pytest

from backend.auth import email as email_module

API_KEY = "test-brevo-key-do-not-leak"


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for key in (
        "EMAIL_PROVIDER",
        "BREVO_API_KEY",
        "EMAIL_FROM",
        "SMTP_HOST",
        "SMTP_PORT",
        "SMTP_USERNAME",
        "SMTP_PASSWORD",
    ):
        monkeypatch.delenv(key, raising=False)


def use_mock_transport(monkeypatch, handler):
    real_client = httpx.AsyncClient

    def factory(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(handler)
        return real_client(*args, **kwargs)

    monkeypatch.setattr(email_module.httpx, "AsyncClient", factory)


def configure_brevo(monkeypatch):
    monkeypatch.setenv("EMAIL_PROVIDER", "brevo")
    monkeypatch.setenv("BREVO_API_KEY", API_KEY)
    monkeypatch.setenv("EMAIL_FROM", "sender@example.com")


def test_smtp_is_the_default_provider(monkeypatch):
    monkeypatch.setenv("EMAIL_FROM", "sender@example.com")
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_USERNAME", "user")
    monkeypatch.setenv("SMTP_PASSWORD", "pw")

    captured = {}

    async def fake_send(message, **kwargs):
        captured["message"] = message
        captured["kwargs"] = kwargs

    monkeypatch.setattr(email_module.aiosmtplib, "send", fake_send)

    asyncio.run(email_module.send_otp_email("student@example.com", "111222"))

    assert captured["kwargs"]["hostname"] == "smtp.example.com"
    assert captured["kwargs"]["port"] == 587
    assert captured["kwargs"]["start_tls"] is True
    assert captured["kwargs"]["timeout"] == email_module.SMTP_TIMEOUT_SECONDS
    assert captured["message"]["To"] == "student@example.com"
    plain = captured["message"].get_body(preferencelist=("plain",))
    assert "111222" in plain.get_content()


def test_smtp_incomplete_configuration_raises():
    with pytest.raises(RuntimeError, match="Email configuration is incomplete"):
        asyncio.run(email_module.send_otp_email("student@example.com", "111222"))


def test_brevo_sends_expected_request(monkeypatch):
    configure_brevo(monkeypatch)
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["key"] = request.headers.get("api-key")
        seen["body"] = json.loads(request.content)
        return httpx.Response(201, json={"messageId": "abc"})

    use_mock_transport(monkeypatch, handler)

    asyncio.run(email_module.send_otp_email("student@example.com", "482913"))

    body = seen["body"]
    assert seen["url"] == email_module.BREVO_API_URL
    assert seen["key"] == API_KEY
    assert body["sender"]["email"] == "sender@example.com"
    assert body["to"] == [{"email": "student@example.com"}]
    assert "Verify your email" in body["subject"]
    assert "482913" in body["htmlContent"]
    assert "482913" in body["textContent"]


def test_brevo_password_reset_email(monkeypatch):
    configure_brevo(monkeypatch)
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(201, json={"messageId": "abc"})

    use_mock_transport(monkeypatch, handler)

    asyncio.run(
        email_module.send_password_reset_email("student@example.com", "739104")
    )

    assert "Reset your password" in seen["body"]["subject"]
    assert "739104" in seen["body"]["htmlContent"]


def test_brevo_missing_api_key_raises(monkeypatch):
    monkeypatch.setenv("EMAIL_PROVIDER", "brevo")
    monkeypatch.setenv("EMAIL_FROM", "sender@example.com")

    with pytest.raises(RuntimeError, match="BREVO_API_KEY"):
        asyncio.run(email_module.send_otp_email("student@example.com", "123456"))


def test_brevo_http_error_does_not_leak_key(monkeypatch):
    configure_brevo(monkeypatch)
    use_mock_transport(
        monkeypatch,
        lambda request: httpx.Response(401, json={"message": "Key not found"}),
    )

    with pytest.raises(RuntimeError, match="401") as error:
        asyncio.run(email_module.send_otp_email("student@example.com", "123456"))

    assert API_KEY not in str(error.value)


def test_brevo_network_error_does_not_leak_key(monkeypatch):
    configure_brevo(monkeypatch)

    def handler(request):
        raise httpx.ConnectError("connection refused")

    use_mock_transport(monkeypatch, handler)

    with pytest.raises(RuntimeError, match="ConnectError") as error:
        asyncio.run(email_module.send_otp_email("student@example.com", "123456"))

    assert API_KEY not in str(error.value)


def test_unknown_provider_raises(monkeypatch):
    monkeypatch.setenv("EMAIL_PROVIDER", "carrier-pigeon")

    with pytest.raises(RuntimeError, match="EMAIL_PROVIDER"):
        asyncio.run(email_module.send_otp_email("student@example.com", "123456"))
