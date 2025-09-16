from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from pydantic import ConfigDict

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    user_id: int
    username: str
    full_name: str
    phone_number: str
    email: EmailStr
    available_balance: float
    token: str

class StudentBase(BaseModel):
    student_id: str
    full_name: str
    email: EmailStr | None = None

class StudentCreate(StudentBase):
    tuition_amount: float = Field(gt=0)

class StudentUpdate(BaseModel):
    student_id: str | None = None
    full_name: str | None = None
    email: EmailStr | None = None
    tuition_amount: float | None = Field(default=None, gt=0)
    is_paid: bool | None = None

class StudentOut(StudentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tuition_amount: float
    is_paid: bool
    created_at: datetime
    updated_at: datetime | None

class TransactionCreate(BaseModel):
    payer_username: str
    student_id: str
    amount: float | None = None

class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    payer_id: int
    student_id: int
    amount: float
    status: str
    created_at: datetime
    completed_at: datetime | None

class TransactionDetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    amount: float
    status: str
    created_at: datetime
    completed_at: datetime | None
    payer: dict
    student: dict
    
    @classmethod
    def from_transaction(cls, transaction):
        return cls(
            id=transaction.id,
            amount=transaction.amount,
            status=transaction.status,
            created_at=transaction.created_at,
            completed_at=transaction.completed_at,
            payer={
                "id": transaction.payer.id,
                "username": transaction.payer.username,
                "full_name": transaction.payer.full_name,
                "email": transaction.payer.email
            },
            student={
                "id": transaction.student.id,
                "student_id": transaction.student.student_id,
                "full_name": transaction.student.full_name,
                "tuition_amount": transaction.student.tuition_amount,
                "is_paid": transaction.student.is_paid
            }
        )

class OTPRequest(BaseModel):
    transaction_id: int

class OTPDevPreview(BaseModel):
    otp: str
    expires_at: datetime

class OTPSent(BaseModel):
    message: str = "OTP sent"
    expires_at: datetime | None = None

class OTPVerify(BaseModel):
    transaction_id: int
    otp_code: str

class PaymentResult(BaseModel):
    transaction_id: int
    status: str
    new_balance: float