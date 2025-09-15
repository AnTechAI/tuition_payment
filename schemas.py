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
    email: EmailStr
    available_balance: float
    token: str

class StudentBase(BaseModel):
    student_id: str
    full_name: str

class StudentCreate(StudentBase):
    tuition_amount: float = Field(gt=0)

class StudentOut(StudentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tuition_amount: float
    is_paid: bool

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

class OTPRequest(BaseModel):
    transaction_id: int

class OTPDevPreview(BaseModel):
    otp: str
    expires_at: datetime

class OTPVerify(BaseModel):
    transaction_id: int
    otp_code: str

class PaymentResult(BaseModel):
    transaction_id: int
    status: str
    new_balance: float