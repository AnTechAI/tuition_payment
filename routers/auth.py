import time
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from schemas import LoginRequest, LoginResponse
import crud

router = APIRouter()

@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, payload.username)
    if not user or user.password != payload.password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = f"mock-{user.id}-{int(time.time())}"
    return LoginResponse(
        user_id=user.id,
        username=user.username,
        full_name=user.full_name,
        phone_number=user.phone_number,
        email=user.email,
        available_balance=user.available_balance,
        token=token,
    )