
import os
import aiosmtplib

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


async def send_otp_email(receiver_email: str, otp: str):

    message = EmailMessage()

    message["From"] = os.getenv("EMAIL_FROM")
    message["To"] = receiver_email
    message["Subject"] = "StudyBrief AI - Email Verification"

    message.set_content(
        f"""
Welcome to StudyBrief AI!

Your verification code is: {otp}

This code expires in 5 minutes.

If you did not create this account, ignore this email.
"""
    )

    await aiosmtplib.send(
        message,
        hostname=os.getenv("SMTP_HOST"),
        port=int(os.getenv("SMTP_PORT", "587")),
        username=os.getenv("SMTP_USERNAME"),
        password=os.getenv("SMTP_PASSWORD"),
        start_tls=True
    )
