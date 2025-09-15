from datetime import datetime, timedelta
import random

def generate_otp(length: int = 6) -> str:
    return "".join(random.choice("0123456789") for _ in range(length))

def expiry(minutes: int) -> datetime:
    return datetime.utcnow() + timedelta(minutes=minutes)

def send_otp_mock(email: str, otp: str) -> None:
    print(f"[DEV] Send OTP {otp} to {email}")
