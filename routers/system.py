from fastapi import APIRouter, Query
import os
from utils import otp as otp_utils

router = APIRouter()

@router.get("/email/health")
def email_health(to: str | None = None):
    diag = otp_utils.gmail_diagnostics()
    if to:
        test = otp_utils.send_test_email(to)
    else:
        test = {"sent": False}
    return {"gmail": diag, "test": test}

@router.post("/email/authorize")
def email_authorize():
    # This endpoint cannot perform interactive OAuth. It only reports next steps.
    diag = otp_utils.gmail_diagnostics()
    return {
        "message": "Interactive OAuth must be done locally to generate token.json",
        "gmail": diag,
        "next_steps": [
            "Ensure credentials_desktop_apps.json exists at project root",
            "Run a local auth script to create token.json with gmail.send scope",
        ],
    }


