
import logging
import os

import aiosmtplib
import httpx

from email.message import EmailMessage
from email.utils import formataddr
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

SENDER_NAME = "StudyBrief AI"
RESEND_API_URL = "https://api.resend.com/emails"
SMTP_TIMEOUT_SECONDS = 15
HTTP_TIMEOUT = httpx.Timeout(15.0, connect=5.0)


def _provider() -> str:
    return os.getenv("EMAIL_PROVIDER", "smtp").strip().lower() or "smtp"


if os.getenv("RENDER") and _provider() == "smtp":
    logger.warning(
        "EMAIL_PROVIDER is 'smtp' on Render. Free Render services block "
        "outbound SMTP, so emails will fail. Set EMAIL_PROVIDER=resend."
    )


# ---------------------------------------------------------------------------
# Email content
# ---------------------------------------------------------------------------

def _otp_content(otp: str):
    subject = "Verify your email | StudyBrief AI"

    text = f"""
Welcome to StudyBrief AI!

Thank you for creating an account.

Your email verification code is:

{otp}

This code expires in 5 minutes.

If you did not create this account, please ignore this email.

StudyBrief AI Team
"""

    html = f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0; padding:30px; background-color:#f4f6fb;
                     font-family:Arial,sans-serif; color:#202938;">
            <div style="max-width:480px; margin:auto; background:white;
                        padding:35px; border-radius:12px;">
                <h2 style="color:#3157d5; text-align:center;">
                    StudyBrief AI
                </h2>
                <h2 style="text-align:center;">Verify your email</h2>
                <p style="text-align:center; color:#596579;">
                    Welcome to StudyBrief AI!
                    Use the verification code below
                    to activate your account.
                </p>
                <div style="background:#f0f3ff; padding:20px;
                            text-align:center; border-radius:8px;
                            margin:25px 0;">
                    <span style="font-size:32px; font-weight:bold;
                                 letter-spacing:8px; color:#3157d5;">
                        {otp}
                    </span>
                </div>
                <p style="text-align:center; color:#d97706;">
                    This code expires in 5 minutes.
                </p>
                <hr style="border:none; border-top:1px solid #eee;">
                <p style="font-size:13px; color:#7b8494;
                          text-align:center;">
                    If you did not create this account,
                    you can safely ignore this email.
                </p>
                <p style="font-size:12px; color:#9aa2af;
                          text-align:center;">
                    © StudyBrief AI
                </p>
            </div>
        </body>
        </html>
    """

    return subject, text, html


def _password_reset_content(otp: str):
    subject = "Reset your password | StudyBrief AI"

    text = f"""
Hello!

We received a request to reset your StudyBrief AI password.

Your password reset code is:

{otp}

This code expires in 5 minutes.

If you did not request a password reset, please ignore this email.
Your current password will remain unchanged.

StudyBrief AI Team
"""

    html = f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0; padding:30px; background-color:#f4f6fb;
                     font-family:Arial,sans-serif; color:#202938;">
            <div style="max-width:480px; margin:auto; background:white;
                        padding:35px; border-radius:12px;">
                <h2 style="color:#3157d5; text-align:center;">
                    StudyBrief AI
                </h2>
                <h2 style="text-align:center;">Reset your password</h2>
                <p style="text-align:center; color:#596579;">
                    We received a request to reset your password.
                    Use the code below to continue.
                </p>
                <div style="background:#f0f3ff; padding:20px;
                            text-align:center; border-radius:8px;
                            margin:25px 0;">
                    <span style="font-size:32px; font-weight:bold;
                                 letter-spacing:8px; color:#3157d5;">
                        {otp}
                    </span>
                </div>
                <p style="text-align:center; color:#d97706;">
                    This code expires in 5 minutes.
                </p>
                <hr style="border:none; border-top:1px solid #eee;">
                <p style="font-size:13px; color:#7b8494;
                          text-align:center;">
                    If you did not request this reset,
                    ignore this email. Your password remains unchanged.
                </p>
                <p style="font-size:12px; color:#9aa2af;
                          text-align:center;">
                    © StudyBrief AI
                </p>
            </div>
        </body>
        </html>
    """

    return subject, text, html


# ---------------------------------------------------------------------------
# Delivery providers
# ---------------------------------------------------------------------------

async def _send_via_smtp(
    receiver_email: str,
    subject: str,
    text: str,
    html: str,
):
    sender_email = os.getenv("EMAIL_FROM", "").strip()
    smtp_host = os.getenv("SMTP_HOST")
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    if not all([sender_email, smtp_host, smtp_username, smtp_password]):
        raise RuntimeError(
            "Email configuration is incomplete. Set EMAIL_FROM, SMTP_HOST, "
            "SMTP_USERNAME and SMTP_PASSWORD."
        )

    message = EmailMessage()
    message["From"] = formataddr((SENDER_NAME, sender_email))
    message["To"] = receiver_email
    message["Subject"] = subject
    message.set_content(text)
    message.add_alternative(html, subtype="html")

    await aiosmtplib.send(
        message,
        hostname=smtp_host,
        port=smtp_port,
        username=smtp_username,
        password=smtp_password,
        start_tls=True,
        timeout=SMTP_TIMEOUT_SECONDS,
    )


async def _send_via_resend(
    receiver_email: str,
    subject: str,
    text: str,
    html: str,
):
    api_key = os.getenv("RESEND_API_KEY", "").strip()
    sender_email = os.getenv("EMAIL_FROM", "").strip()

    missing = [
        name
        for name, value in (
            ("RESEND_API_KEY", api_key),
            ("EMAIL_FROM", sender_email),
        )
        if not value
    ]

    if missing:
        raise RuntimeError(
            "Email configuration is incomplete. Missing: " + ", ".join(missing)
        )

    logger.info(
        "Resend configuration: provider=%s sender=%r",
        _provider(),
        sender_email,
    )

    payload = {
        "from": f"{SENDER_NAME} <{sender_email}>",
        "to": [receiver_email],
        "subject": subject,
        "html": html,
        "text": text,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
            response = await client.post(
                RESEND_API_URL,
                headers=headers,
                json=payload,
            )

    except httpx.HTTPError as exc:
        logger.exception(
            "Resend network request failed: %s",
            type(exc).__name__,
        )
        raise RuntimeError(
            f"Email provider request failed ({type(exc).__name__})."
        ) from None

    if response.status_code >= 300:
        logger.error(
            "Resend API rejected email: status=%s response=%s",
            response.status_code,
            response.text[:1000],
        )

        raise RuntimeError(
            f"Email provider rejected the request (HTTP {response.status_code})."
        )


async def _deliver(
    receiver_email: str,
    subject: str,
    text: str,
    html: str,
):
    provider = _provider()

    if provider == "resend":
        await _send_via_resend(receiver_email, subject, text, html)

    elif provider == "smtp":
        await _send_via_smtp(receiver_email, subject, text, html)

    else:
        raise RuntimeError(
            "EMAIL_PROVIDER must be 'smtp' or 'resend'."
        )

    logger.info("Email sent using provider '%s'", provider)


# ---------------------------------------------------------------------------
# Public API (unchanged names and signatures)
# ---------------------------------------------------------------------------

async def send_otp_email(receiver_email: str, otp: str):
    subject, text, html = _otp_content(otp)
    await _deliver(receiver_email, subject, text, html)


async def send_password_reset_email(receiver_email: str, otp: str):
    subject, text, html = _password_reset_content(otp)
    await _deliver(receiver_email, subject, text, html)
