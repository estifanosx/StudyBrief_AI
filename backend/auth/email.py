

import os
import aiosmtplib

from email.message import EmailMessage
from email.utils import formataddr
from dotenv import load_dotenv

load_dotenv()


async def send_otp_email(receiver_email: str, otp: str):

    sender_email = os.getenv("EMAIL_FROM")
    smtp_host = os.getenv("SMTP_HOST")
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    if not all([sender_email, smtp_host, smtp_username, smtp_password]):
        raise RuntimeError("Email configuration is incomplete in .env")

    message = EmailMessage()

    message["From"] = formataddr(("StudyBrief AI", sender_email))
    message["To"] = receiver_email
    message["Subject"] = "Verify your email | StudyBrief AI"

    message.set_content(
        f"""
Welcome to StudyBrief AI!

Thank you for creating an account.

Your email verification code is:

{otp}

This code expires in 5 minutes.

If you did not create this account, please ignore this email.

StudyBrief AI Team
"""
    )

    message.add_alternative(
        f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0; padding:30px; background-color:#f4f6fb;
                     font-family:Arial,sans-serif; color:#202938;">

            <div style="max-width:480px; margin:auto; background:white;
                        padding:35px; border-radius:12px;">

                <h2 style="color:#3157d5; text-align:center;">
                    StudyBrief AI
                </h2>

                <h2 style="text-align:center;">
                    Verify your email
                </h2>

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
        """,
        subtype="html"
    )

    await aiosmtplib.send(
        message,
        hostname=smtp_host,
        port=smtp_port,
        username=smtp_username,
        password=smtp_password,
        start_tls=True
    )


async def send_password_reset_email(receiver_email: str, otp: str):

    sender_email = os.getenv("EMAIL_FROM")
    smtp_host = os.getenv("SMTP_HOST")
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    if not all([sender_email, smtp_host, smtp_username, smtp_password]):
        raise RuntimeError("Email configuration is incomplete in .env")

    message = EmailMessage()

    message["From"] = formataddr(("StudyBrief AI", sender_email))
    message["To"] = receiver_email
    message["Subject"] = "Reset your password | StudyBrief AI"

    message.set_content(
        f"""
Hello!

We received a request to reset your StudyBrief AI password.

Your password reset code is:

{otp}

This code expires in 5 minutes.

If you did not request a password reset, please ignore this email.
Your current password will remain unchanged.

StudyBrief AI Team
"""
    )

    message.add_alternative(
        f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0; padding:30px; background-color:#f4f6fb;
                     font-family:Arial,sans-serif; color:#202938;">

            <div style="max-width:480px; margin:auto; background:white;
                        padding:35px; border-radius:12px;">

                <h2 style="color:#3157d5; text-align:center;">
                    StudyBrief AI
                </h2>

                <h2 style="text-align:center;">
                    Reset your password
                </h2>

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
        """,
        subtype="html"
    )

    await aiosmtplib.send(
        message,
        hostname=smtp_host,
        port=smtp_port,
        username=smtp_username,
        password=smtp_password,
        start_tls=True
    )
