from database import SessionLocal, engine
import utils.otp as otp_utils
import crud
from routers.payments import send_otp
from schemas import OTPRequest
from sqlalchemy import text


def _ensure_student_email_column():
    with engine.connect() as conn:
        cols = conn.execute(text("PRAGMA table_info(students)")).fetchall()
        names = {c[1] for c in cols}
        if "email" not in names:
            conn.execute(text("ALTER TABLE students ADD COLUMN email VARCHAR(100)"))
            conn.commit()


def test_send_otp_targets_student_email(monkeypatch):
    _ensure_student_email_column()
    sent = {}

    def fake_send(to: str, code: str):
        sent["to"] = to
        sent["code"] = code

    monkeypatch.setattr(otp_utils, "send_otp_email", fake_send)

    db = SessionLocal()
    try:
        # Ensure seed user/student exist (startup usually seeds, but just in case)
        # Create tx and trigger send_otp
        payer = crud.get_user_by_username(db, "demo")
        assert payer is not None
        student = crud.get_student_by_student_id(db, "SV001")
        assert student is not None
        tx = crud.create_transaction(db, payer_id=payer.id, student_id=student.id, amount=student.tuition_amount)
        send_otp(OTPRequest(transaction_id=tx.id), db)
    finally:
        db.close()

    assert "@" in sent.get("to", "")


def test_send_otp_fallback_to_payer_when_student_email_missing(monkeypatch):
    _ensure_student_email_column()
    db = SessionLocal()
    try:
        student = crud.get_student_by_student_id(db, "SV003")
        assert student is not None
        student.email = None
        db.commit()
    finally:
        db.close()

    sent = {}

    def fake_send(to: str, code: str):
        sent["to"] = to
        sent["code"] = code

    monkeypatch.setattr(otp_utils, "send_otp_email", fake_send)

    db = SessionLocal()
    try:
        payer = crud.get_user_by_username(db, "demo")
        assert payer is not None
        student = crud.get_student_by_student_id(db, "SV003")
        assert student is not None
        tx = crud.create_transaction(db, payer_id=payer.id, student_id=student.id, amount=student.tuition_amount)
        send_otp(OTPRequest(transaction_id=tx.id), db)
    finally:
        db.close()

    # Payer email in seeds may be customized; assert equals current payer email
    db = SessionLocal()
    try:
        payer = crud.get_user_by_username(db, "demo")
        assert sent["to"] == payer.email
    finally:
        db.close()


def test_email_sender_gmail_then_mock(monkeypatch):
    called = {"gmail": False, "mock": False}

    def fake_gmail(email, subject, body):
        called["gmail"] = True
        return True

    def fake_mock(email, otp):
        called["mock"] = True

    monkeypatch.setattr(otp_utils, "_send_via_gmail_api", fake_gmail)
    monkeypatch.setattr(otp_utils, "send_otp_mock", fake_mock)

    otp_utils.send_otp_email("someone@example.com", "654321")
    assert called["gmail"] is True
    assert called["mock"] is False

    called = {"gmail": False, "mock": False}

    def fake_gmail_fail(email, subject, body):
        return False

    monkeypatch.setattr(otp_utils, "_send_via_gmail_api", fake_gmail_fail)
    otp_utils.send_otp_email("someone@example.com", "111222")
    assert called["mock"] is True