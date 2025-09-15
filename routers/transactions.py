from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas import TransactionOut
import crud

router = APIRouter()

@router.get("/transactions/{user_id}", response_model=list[TransactionOut])
def get_user_transactions(user_id: int, db: Session = Depends(get_db)):
    return db.query(crud.Transaction).filter(crud.Transaction.payer_id == user_id).all()