from datetime import datetime, timedelta
import random
import os
from email.mime.text import MIMEText
import base64

def generate_otp(length: int = 6) -> str:
    return "".join(random.choice("0123456789") for _ in range(length))

def expiry(minutes: int) -> datetime:
    return datetime.utcnow() + timedelta(minutes=minutes)

def send_otp_mock(email: str, otp: str) -> None:
    print(f"[DEV] Send OTP {otp} to {email}")

def send_otp_email(email: str, otp: str) -> None:
    subject = os.getenv("MAIL_SUBJECT_OTP", "Your OTP Code")
    body_tpl = os.getenv("MAIL_BODY_OTP", "Your OTP code is: {otp}. It expires in 5 minutes.")
    body = body_tpl.format(otp=otp)
    # Prefer Gmail API if configured
    if _send_via_gmail_api(email, subject, body):
        return
    send_otp_mock(email, otp)

def diagnose_smtp() -> dict:
    # Deprecated: SMTP removed per user request. Keep function for compatibility.
    return {"smtp_support": False}

def send_email(to_email: str, subject: str, body: str) -> None:
    if _send_via_gmail_api(to_email, subject, body):
        return
    # DEV fallback
    print(f"[DEV] Send EMAIL to {to_email} | subject={subject} | body={body}")

def _send_via_gmail_api(email: str, subject: str, body: str) -> bool:
    if os.getenv("USE_GMAIL_API", "").lower() not in ("1", "true", "yes"):
        # Also auto-enable if credentials file exists
        if not os.path.exists("credentials_desktop_apps.json"):
            return False
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except Exception:
        return False

    SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
    creds = None
    token_path = os.getenv("GMAIL_TOKEN_PATH", "token.json")
    cred_path = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials_desktop_apps.json")
    try:
        if os.path.exists(token_path):
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception:
                    return False
            else:
                # No interactive flow here; require pre-provisioned token.json
                return False
        service = build("gmail", "v1", credentials=creds)
        msg = MIMEText(body, "plain", "utf-8")
        msg["To"] = email
        msg["Subject"] = subject
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        service.users().messages().send(userId="me", body={"raw": raw}).execute()
        return True
    except Exception:
        return False
