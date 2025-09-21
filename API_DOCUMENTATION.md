# API Documentation - Tuition iBanking System

## Tổng quan

Tài liệu API chi tiết cho hệ thống thanh toán học phí iBanking. API được xây dựng với **FastAPI** và cung cấp các endpoint RESTful cho authentication, student management, và payment processing.

## Base URL

```
Development: http://localhost:8000
Production: https://your-domain.com
```

## Authentication

### Đăng nhập
**POST** `/auth/login`

Đăng nhập người dùng vào hệ thống.

#### Request Body
```json
{
  "username": "string",
  "password": "string"
}
```

#### Response
```json
{
  "user_id": 1,
  "username": "demo",
  "full_name": "Demo User",
  "phone_number": "0900000000",
  "email": "demo@example.com",
  "available_balance": 5000000.0,
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### Error Responses
- **400 Bad Request**: Invalid credentials
- **404 Not Found**: User not found
- **422 Unprocessable Entity**: Validation error

---

## Quản lý Sinh viên

### Lấy thông tin Sinh viên theo MSSV
**GET** `/api/students/{student_id}`

Lấy thông tin sinh viên bằng mã số sinh viên (MSSV).

#### Path Parameters
- `student_id` (string, required): MSSV của sinh viên (phải có đúng 8 ký tự, chỉ chữ cái và số)

#### Response
```json
{
  "id": 1,
  "student_id": "SV001234",
  "full_name": "Pham Hoang Son",
  "email": "hsondz1910@gmail.com",
  "tuition_amount": 2000000.0,
  "is_paid": false
}
```

#### Error Responses
- **400 Bad Request**: Invalid MSSV format
- **404 Not Found**: Student not found
- **422 Unprocessable Entity**: Validation error

### Tạo Sinh viên mới
**POST** `/api/students`

Tạo thông tin sinh viên mới trong hệ thống.

#### Request Body
```json
{
  "student_id": "SV001234",
  "full_name": "Pham Hoang Son",
  "email": "hsondz1910@gmail.com",
  "tuition_amount": 2000000.0
}
```

#### Response
```json
{
  "id": 1,
  "student_id": "SV001234",
  "full_name": "Pham Hoang Son",
  "email": "hsondz1910@gmail.com",
  "tuition_amount": 2000000.0,
  "is_paid": false
}
```

### Cập nhật Sinh viên
**PUT** `/api/students/{student_id}`

Cập nhật thông tin sinh viên hiện có.

#### Path Parameters
- `student_id` (string, required): MSSV của sinh viên

#### Request Body
```json
{
  "full_name": "Pham Hoang Son Updated",
  "email": "newemail@gmail.com",
  "tuition_amount": 2500000.0
}
```

### Xóa Sinh viên
**DELETE** `/api/students/{student_id}`

Xóa thông tin sinh viên khỏi hệ thống.

#### Path Parameters
- `student_id` (string, required): MSSV của sinh viên

#### Response
```json
{
  "message": "Student deleted successfully"
}
```

---

## Xử lý Thanh toán

### Khởi tạo Thanh toán
**POST** `/payments/init`

Khởi tạo giao dịch thanh toán học phí.

#### Request Body
```json
{
  "payer_username": "demo",
  "student_id": "SV001234",
  "amount": 2000000.0
}
```

#### Response
```json
{
  "id": 1,
  "payer_id": 1,
  "student_id": 1,
  "amount": 2000000.0,
  "status": "pending",
  "created_at": "2025-09-21T14:00:00",
  "completed_at": null
}
```

#### Error Responses
- **400 Bad Request**: Invalid input data
- **404 Not Found**: Payer or student not found
- **409 Conflict**: Tuition already paid
- **409 Conflict**: Insufficient funds

### Gửi mã OTP
**POST** `/payments/send-otp`

Gửi mã xác thực OTP đến email của người nộp tiền.

#### Request Body
```json
{
  "transaction_id": 1
}
```

#### Response
```json
{
  "message": "OTP sent",
  "expires_at": "2025-09-21T14:05:00"
}
```

#### Error Responses
- **400 Bad Request**: Payer email is not configured
- **400 Bad Request**: Invalid transaction state
- **404 Not Found**: Transaction not found
- **500 Internal Server Error**: Failed to send OTP email

### Xác thực mã OTP
**POST** `/payments/verify-otp`

Xác thực mã OTP để tiếp tục giao dịch.

#### Request Body
```json
{
  "transaction_id": 1,
  "otp_code": "123456"
}
```

#### Response
```json
{
  "id": 1,
  "payer_id": 1,
  "student_id": 1,
  "amount": 2000000.0,
  "status": "otp_verified",
  "created_at": "2025-09-21T14:00:00",
  "completed_at": null
}
```

#### Error Responses
- **400 Bad Request**: OTP invalid or expired
- **400 Bad Request**: OTP already used
- **400 Bad Request**: Invalid OTP. You have X attempts remaining.
- **400 Bad Request**: OTP verification failed 3 times. Transaction has been cancelled.
- **404 Not Found**: Transaction not found
- **400 Bad Request**: Invalid transaction state

### Xác nhận Thanh toán
**POST** `/payments/confirm`

Xác nhận và hoàn tất giao dịch thanh toán học phí.

#### Request Body
```json
{
  "transaction_id": 1
}
```

#### Response
```json
{
  "transaction_id": 1,
  "status": "success",
  "new_balance": 3000000.0
}
```

#### Error Responses
- **400 Bad Request**: OTP not verified
- **404 Not Found**: Transaction not found
- **409 Conflict**: Insufficient funds
- **409 Conflict**: Already paid

---

## Thông báo Email

### Email OTP
Gửi đến email của người nộp tiền khi khởi tạo giao dịch.

**Tiêu đề**: "Mã xác thực OTP"
**Content**:
```
Xin chào [Payer Name],

Mã OTP của bạn là: [6-digit code]
Mã này có hiệu lực trong 5 phút.

Vui lòng không chia sẻ mã này với bất kỳ ai.

Cảm ơn bạn đã sử dụng iBanking.
```

### Email Xác nhận Thanh toán
Gửi đến email của người nộp tiền sau khi thanh toán thành công.

**Tiêu đề**: "Xác nhận Thanh toán"
**Content**:
```
Xin chào [Payer Name],

Bạn đã thanh toán thành công [Amount] VND cho MSSV [Student ID] - [Student Name].
Số dư mới: [New Balance] VND.

Cảm ơn bạn đã sử dụng iBanking.
```

### Email Thông báo cho Sinh viên
Gửi đến email của sinh viên sau khi thanh toán thành công.

**Tiêu đề**: "Thông báo Thanh toán Học phí"
**Content**:
```
Xin chào [Student Name],

Học phí của bạn (MSSV: [Student ID]) đã được thanh toán thành công.
Số tiền: [Amount] VND
Người thanh toán: [Payer Name]
Thời gian: [Completion Time]

Cảm ơn bạn.
```

---

## Tính năng Bảo mật

### Input Validation

#### MSSV Validation
- **Format**: 8 characters exactly
- **Characters**: Only letters and numbers (A-Z, a-z, 0-9)
- **No**: Special characters, Vietnamese accents, spaces

#### OTP Validation
- **Format**: 6 digits exactly
- **Characters**: Only numbers (0-9)
- **Expiration**: 5 minutes from generation

#### Amount Validation
- **Type**: Positive decimal number
- **Range**: 1 VND to 100,000,000 VND
- **Precision**: Up to 2 decimal places

### Authentication Security
- **Password**: Hashed with secure algorithm
- **JWT Token**: Signed with secret key
- **Session**: Stateless authentication
- **Authorization**: Role-based access control

### Payment Security
- **Balance Check**: Verify sufficient funds before payment
- **OTP Verification**: 6-digit code with expiration
- **Retry Limit**: Maximum 3 OTP attempts
- **Transaction State**: Validate transaction status
- **Duplicate Prevention**: Check for existing payments

---

## Xử lý Lỗi

### HTTP Status Codes
- **200 OK**: Request successful
- **400 Bad Request**: Invalid request data
- **401 Unauthorized**: Authentication required
- **403 Forbidden**: Access denied
- **404 Not Found**: Resource not found
- **409 Conflict**: Business logic conflict
- **422 Unprocessable Entity**: Validation error
- **500 Internal Server Error**: Server error

### Error Response Format
```json
{
  "detail": "Error message description"
}
```

### Common Error Messages
- **"Student ID must be exactly 8 characters"**: MSSV format invalid
- **"Student ID must contain only letters and numbers"**: MSSV contains invalid characters
- **"Student not found"**: MSSV không tồn tại
- **"Payer not found"**: Username không tồn tại
- **"Tuition already paid"**: Học phí đã được thanh toán
- **"Insufficient funds"**: Số dư không đủ
- **"OTP invalid or expired"**: OTP không hợp lệ hoặc hết hạn
- **"OTP already used"**: OTP đã được sử dụng
- **"Invalid OTP. You have X attempts remaining."**: OTP sai, còn X lần thử
- **"OTP verification failed 3 times. Transaction has been cancelled."**: Đã nhập sai OTP 3 lần

---

## Kiểm thử

### Test Endpoints
```bash
# Health check
curl http://localhost:8000/health

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "demo", "password": "demo123"}'

# Get student
curl http://localhost:8000/api/students/SV001234

# Init payment
curl -X POST http://localhost:8000/payments/init \
  -H "Content-Type: application/json" \
  -d '{"payer_username": "demo", "student_id": "SV001234", "amount": 2000000}'

# Send OTP
curl -X POST http://localhost:8000/payments/send-otp \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1}'

# Verify OTP
curl -X POST http://localhost:8000/payments/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1, "otp_code": "123456"}'

# Confirm payment
curl -X POST http://localhost:8000/payments/confirm \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1}'
```

### Test Data
```json
{
  "users": [
    {
      "username": "demo",
      "password": "demo123",
      "full_name": "Demo User",
      "phone_number": "0900000000",
      "email": "hoangsondz1910@gmail.com",
      "available_balance": 5000000.0
    }
  ],
  "students": [
    {
      "student_id": "SV001234",
      "full_name": "Pham Hoang Son",
      "email": "hsondz1910@gmail.com",
      "tuition_amount": 2000000.0,
      "is_paid": false
    },
    {
      "student_id": "SV002345",
      "full_name": "Max Noah",
      "email": "maxnoah901@gmail.com",
      "tuition_amount": 3500000.0,
      "is_paid": false
    }
  ]
}
```

---

## Hiệu suất

### Response Times
- **Authentication**: < 100ms
- **Student Lookup**: < 50ms
- **Payment Init**: < 200ms
- **OTP Send**: < 1000ms
- **OTP Verify**: < 100ms
- **Payment Confirm**: < 300ms

### Rate Limiting
- **Login**: 5 attempts per minute
- **OTP Send**: 3 attempts per minute
- **OTP Verify**: 10 attempts per minute
- **Payment Init**: 10 attempts per minute

### Caching
- **Student Data**: 5 minutes
- **User Data**: 10 minutes
- **Transaction Data**: No caching

---

## Phát triển

### API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Environment Variables
```bash
DATABASE_URL=sqlite:///./tuition_ibanking.db
SECRET_KEY=your-secret-key
USE_GMAIL_API=true
GMAIL_CREDENTIALS_PATH=credentials_desktop_apps.json
GMAIL_TOKEN_PATH=token.json
```

### Database Schema
```sql
-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(20),
    email VARCHAR(100),
    available_balance DECIMAL(15,2) DEFAULT 0.0
);

-- Students table
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    tuition_amount DECIMAL(15,2) NOT NULL,
    is_paid BOOLEAN DEFAULT FALSE
);

-- Transactions table
CREATE TABLE transactions (
    id INTEGER PRIMARY KEY,
    payer_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    amount DECIMAL(15,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    FOREIGN KEY (payer_id) REFERENCES users (id),
    FOREIGN KEY (student_id) REFERENCES students (id)
);

-- OTPs table
CREATE TABLE otps (
    id INTEGER PRIMARY KEY,
    transaction_id INTEGER NOT NULL,
    otp_code VARCHAR(6) NOT NULL,
    email VARCHAR(100) NOT NULL,
    is_used BOOLEAN DEFAULT FALSE,
    retry_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    FOREIGN KEY (transaction_id) REFERENCES transactions (id)
);
```

---

## Triển khai

### Production Configuration
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="sqlite:///./tuition_ibanking.db"
export SECRET_KEY="your-production-secret-key"

# Run with Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Lịch sử Thay đổi

### Version 1.0.0
- Initial release
- Authentication system
- Student management
- Payment processing
- OTP verification
- Email notifications

### Version 1.1.0
- OTP retry logic (3 attempts)
- MSSV validation (8 characters)
- Balance checking before payment
- Enhanced error handling
- Improved email templates

### Version 1.2.0
- Database schema updates
- Performance optimizations
- Security enhancements
- API documentation improvements

---

**API Documentation** - Comprehensive guide for Tuition iBanking System integration