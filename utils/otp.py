from datetime import datetime, timedelta
import random
import os
from email.mime.text import MIMEText
import base64

def generate_otp(length: int = 6) -> str:
    return "".join(random.choice("0123456789") for _ in range(length))

def expiry(minutes: int) -> datetime:
    return datetime.utcnow() + timedelta(minutes=minutes)

def send_otp_email(email: str, otp: str) -> None:
    subject = os.getenv("MAIL_SUBJECT_OTP", "Your OTP Code")
    body_tpl = os.getenv("MAIL_BODY_OTP", "Your OTP code is: {otp}. It expires in 5 minutes.")
    body = body_tpl.format(otp=otp)
    ok = _send_via_gmail_api(email, subject, body)
    if not ok:
        raise RuntimeError("Email delivery failed. Gmail API not configured or token invalid.")

def diagnose_smtp() -> dict:
    # Deprecated: SMTP removed per user request. Keep function for compatibility.
    return {"smtp_support": False}

def send_email(to_email: str, subject: str, body: str) -> None:
    ok = _send_via_gmail_api(to_email, subject, body)
    if not ok:
        raise RuntimeError("Email delivery failed. Gmail API not configured or token invalid.")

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

def gmail_diagnostics() -> dict:
    configured_flag = os.getenv("USE_GMAIL_API", "").lower() in ("1", "true", "yes")
    credentials_path = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials_desktop_apps.json")
    token_path = os.getenv("GMAIL_TOKEN_PATH", "token.json")
    credentials_exists = os.path.exists(credentials_path)
    token_exists = os.path.exists(token_path)
    imports_ok = True
    try:
        from google.auth.transport.requests import Request  # noqa: F401
        from google.oauth2.credentials import Credentials  # noqa: F401
        from googleapiclient.discovery import build  # noqa: F401
    except Exception:
        imports_ok = False
    token_valid = False
    if imports_ok and token_exists:
        try:
            from google.oauth2.credentials import Credentials
            SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
            if creds and creds.valid:
                token_valid = True
        except Exception:
            token_valid = False
    will_use = (configured_flag or credentials_exists) and imports_ok and token_valid
    return {
        "use_gmail_env": configured_flag,
        "credentials_file": credentials_path,
        "credentials_exists": credentials_exists,
        "token_file": token_path,
        "token_exists": token_exists,
        "imports_ok": imports_ok,
        "token_valid": token_valid,
        "will_use_gmail_api": will_use,
    }

def send_test_email(to_email: str) -> dict:
    subject = "Tuition iBanking Gmail Test"
    body = "This is a test email from Tuition iBanking."
    sent = _send_via_gmail_api(to_email, subject, body)
    return {"sent": sent}