"""Send emails (password reset codes) through Gmail - free.

If GMAIL_ADDRESS and GMAIL_APP_PASSWORD are set in .env, the email is sent with
Gmail's SMTP server. Otherwise (local development) it is printed in the
terminal where the server runs.

GMAIL_APP_PASSWORD is a 16-character "App password", not your normal Gmail
password: https://myaccount.google.com/apppasswords (needs 2-Step Verification).
"""
import os
import smtplib
from email.message import EmailMessage


def send_email(to: str, subject: str, text: str) -> None:
    sender = os.environ.get("GMAIL_ADDRESS")
    app_password = (os.environ.get("GMAIL_APP_PASSWORD") or "").replace(" ", "")

    if not (sender and app_password):
        print(f"[DEV EMAIL] to {to}: {subject} - {text}", flush=True)
        return

    msg = EmailMessage()
    msg["From"] = f"Gems' Paradise <{sender}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(text)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as smtp:
            smtp.login(sender, app_password)
            smtp.send_message(msg)
    except (smtplib.SMTPException, OSError) as e:
        print(f"[EMAIL ERROR] Gmail: {e}", flush=True)
        raise RuntimeError("Could not send email.") from e
