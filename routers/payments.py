from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
import crud
import utils.otp as otp_utils
from schemas import (
    TransactionCreate, TransactionOut,
    OTPRequest, OTPVerify, OTPDevPreview, PaymentResult, OTPSent
)

router = APIRouter()

@router.post("/init", response_model=TransactionOut)
def init_payment(payload: TransactionCreate, db: Session = Depends(get_db)):
    payer = crud.get_user_by_username(db, payload.payer_username)
    if payer is None:
        raise HTTPException(status_code=404, detail="Payer not found")
    student = crud.get_student_by_student_id(db, payload.student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    if student.is_paid:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tuition already paid")
    amount = payload.amount if payload.amount not in (None, 0) else float(student.tuition_amount)
    tx = crud.create_transaction(db, payer_id=payer.id, student_id=student.id, amount=amount)
    return tx

@router.post("/send-otp", response_model=OTPSent)
def send_otp(payload: OTPRequest, db: Session = Depends(get_db)):
    tx = crud.get_transaction(db, payload.transaction_id)
    if tx is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    if tx.status != "pending":
        raise HTTPException(status_code=400, detail="Invalid transaction state")
    payer = db.get(crud.User, tx.payer_id)
    student = db.get(crud.Student, tx.student_id)
    code = otp_utils.generate_otp()
    exp = otp_utils.expiry(5)
    if not student.email:
        raise HTTPException(status_code=400, detail="Student email is not configured")
    target_email = student.email
    record = crud.create_otp(db, transaction_id=tx.id, code=code, email=target_email, expires_at=exp)
    try:
        otp_utils.send_otp_email(target_email, code)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to send OTP email")
    return OTPSent(message="OTP sent", expires_at=record.expires_at)

@router.post("/verify-otp", response_model=TransactionOut)
def verify_otp(payload: OTPVerify, db: Session = Depends(get_db)):
    tx = crud.get_transaction(db, payload.transaction_id)
    if tx is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    if tx.status != "pending":
        raise HTTPException(status_code=400, detail="Invalid transaction state")
    otp = db.query(crud.OTP).filter(crud.OTP.transaction_id == tx.id).order_by(crud.OTP.id.desc()).first()  # latest OTP
    if otp is None or otp.is_used or otp.otp_code != payload.otp_code or otp.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="OTP invalid or expired")
    crud.mark_otp_used(db, otp.id)
    crud.set_tx_status(db, tx.id, "otp_verified")
    return crud.get_transaction(db, tx.id)

@router.post("/confirm", response_model=PaymentResult)
def confirm_payment(payload: OTPRequest, db: Session = Depends(get_db)):
    tx = crud.get_transaction(db, payload.transaction_id)
    if tx is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    if tx.status != "otp_verified":
        raise HTTPException(status_code=400, detail="OTP not verified")

    success = False
    # Thực hiện tuần tự vì các hàm CRUD đã tự commit.
    ok_balance = crud.deduct_balance_if_enough(db, tx.payer_id, tx.amount)
    if not ok_balance:
        crud.set_tx_status(db, tx.id, "failed")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Insufficient funds")

    ok_mark = crud.mark_student_paid_if_not(db, tx.student_id)
    if not ok_mark:
        crud.set_tx_status(db, tx.id, "failed")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already paid")

    crud.set_tx_status(db, tx.id, "success", completed_at=datetime.utcnow())
    success = True

    user = db.get(crud.User, tx.payer_id)
    # Send confirmation email to payer
    try:
        subject = "Payment Confirmation"
        student = db.get(crud.Student, tx.student_id)
        body = (
            f"Xin chào {user.full_name},\n\n"
            f"Bạn đã thanh toán thành công {tx.amount:.0f} VND cho MSSV {student.student_id} - {student.full_name}.\n"
            f"Số dư mới: {user.available_balance:.0f} VND.\n\n"
            f"Cảm ơn bạn đã sử dụng iBanking."
        )
        otp_utils.send_email(user.email, subject, body)
    except Exception:
        # Do not fail payment if email fails
        pass

    if not success:
        raise HTTPException(status_code=400, detail="Payment failed")
    return PaymentResult(transaction_id=tx.id, status="success", new_balance=float(user.available_balance))