from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import update, select
from models import User, Student, Transaction, OTP

def get_user_by_username(db: Session, username: str) -> User | None:
    return db.execute(select(User).where(User.username == username)).scalar_one_or_none()

def get_student_by_student_id(db: Session, student_code: str) -> Student | None:
    return db.execute(select(Student).where(Student.student_id == student_code)).scalar_one_or_none()

def get_transaction(db: Session, tx_id: int) -> Transaction | None:
    return db.execute(select(Transaction).where(Transaction.id == tx_id)).scalar_one_or_none()

def create_transaction(db: Session, payer_id: int, student_id: int, amount: float) -> Transaction:
    tx = Transaction(payer_id=payer_id, student_id=student_id, amount=amount, status="pending")
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx

def create_otp(db: Session, transaction_id: int, code: str, email: str, expires_at: datetime) -> OTP:
    record = OTP(transaction_id=transaction_id, otp_code=code, email=email, expires_at=expires_at, is_used=False)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def mark_otp_used(db: Session, otp_id: int) -> None:
    db.execute(update(OTP).where(OTP.id == otp_id).values(is_used=True))
    db.commit()

def increment_otp_retry_count(db: Session, otp_id: int) -> int:
    """Increment OTP retry count and return the new count"""
    # First get current retry count
    otp = db.execute(select(OTP).where(OTP.id == otp_id)).scalar_one_or_none()
    if otp is None:
        raise ValueError(f"OTP with id {otp_id} not found")
    
    current_count = otp.retry_count or 0
    new_count = current_count + 1
    
    # Update with new count
    db.execute(
        update(OTP)
        .where(OTP.id == otp_id)
        .values(retry_count=new_count)
    )
    db.commit()
    return new_count

def reset_otp_retry_count(db: Session, otp_id: int) -> None:
    """Reset OTP retry count to 0"""
    db.execute(update(OTP).where(OTP.id == otp_id).values(retry_count=0))
    db.commit()

def set_tx_status(db: Session, tx_id: int, status: str, completed_at: datetime | None = None) -> None:
    db.execute(update(Transaction).where(Transaction.id == tx_id).values(status=status, completed_at=completed_at))
    db.commit()

def deduct_balance_if_enough(db: Session, user_id: int, amount: float) -> bool:
    result = db.execute(
        update(User)
        .where(User.id == user_id, User.available_balance >= amount)
        .values(available_balance=User.available_balance - amount)
    )
    db.commit()
    return result.rowcount == 1

def mark_student_paid_if_not(db: Session, student_id: int) -> bool:
    result = db.execute(
        update(Student)
        .where(Student.id == student_id, Student.is_paid.is_(False))
        .values(is_paid=True)
    )
    db.commit()
    return result.rowcount == 1