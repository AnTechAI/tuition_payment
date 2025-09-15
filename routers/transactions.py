from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, desc
from database import get_db
from schemas import TransactionOut, TransactionDetailOut
from models import Transaction, User, Student
from datetime import datetime, timedelta
import crud

router = APIRouter()

@router.get("/transactions/{user_id}", response_model=list[TransactionDetailOut])
def get_user_transactions(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    status: str = Query(None),
    start_date: datetime = Query(None),
    end_date: datetime = Query(None),
    student_id: str = Query(None),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    query = db.query(Transaction).options(
        joinedload(Transaction.payer),
        joinedload(Transaction.student)
    ).filter(Transaction.payer_id == user_id)
    
    if status:
        query = query.filter(Transaction.status == status)
    
    if start_date:
        query = query.filter(Transaction.created_at >= start_date)
    
    if end_date:
        query = query.filter(Transaction.created_at <= end_date)
    
    if student_id:
        query = query.join(Student).filter(Student.student_id == student_id)
    
    return query.order_by(desc(Transaction.created_at)).offset(skip).limit(limit).all()

@router.get("/transactions/all", response_model=list[TransactionDetailOut])
def get_all_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    status: str = Query(None),
    start_date: datetime = Query(None),
    end_date: datetime = Query(None),
    student_id: str = Query(None),
    payer_username: str = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Transaction).options(
        joinedload(Transaction.payer),
        joinedload(Transaction.student)
    )
    
    if status:
        query = query.filter(Transaction.status == status)
    
    if start_date:
        query = query.filter(Transaction.created_at >= start_date)
    
    if end_date:
        query = query.filter(Transaction.created_at <= end_date)
    
    if student_id:
        query = query.join(Student).filter(Student.student_id == student_id)
    
    if payer_username:
        query = query.join(User).filter(User.username == payer_username)
    
    return query.order_by(desc(Transaction.created_at)).offset(skip).limit(limit).all()

@router.get("/transactions/stats/summary")
def get_transaction_stats(
    start_date: datetime = Query(None),
    end_date: datetime = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Transaction)
    
    if start_date:
        query = query.filter(Transaction.created_at >= start_date)
    
    if end_date:
        query = query.filter(Transaction.created_at <= end_date)
    
    transactions = query.all()
    
    total_transactions = len(transactions)
    successful_transactions = len([t for t in transactions if t.status == "success"])
    pending_transactions = len([t for t in transactions if t.status == "pending"])
    failed_transactions = len([t for t in transactions if t.status == "failed"])
    
    total_amount = sum(t.amount for t in transactions if t.status == "success")
    
    return {
        "total_transactions": total_transactions,
        "successful_transactions": successful_transactions,
        "pending_transactions": pending_transactions,
        "failed_transactions": failed_transactions,
        "success_rate": (successful_transactions / total_transactions * 100) if total_transactions > 0 else 0,
        "total_amount": total_amount
    }