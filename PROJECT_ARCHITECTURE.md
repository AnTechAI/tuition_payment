# Project Architecture - Tuition iBanking System

## Tổng quan kiến trúc

Hệ thống thanh toán học phí iBanking được xây dựng theo kiến trúc **3-tier architecture** với **FastAPI** backend, **Vue.js** frontend, và **SQLite** database.

## Kiến trúc tổng thể

```
Frontend (Vue.js) ←→ Backend (FastAPI) ←→ Database (SQLite)
    Port: 5173         Port: 8000         File-based
```

## Kiến trúc Backend

### Project Structure
```
be_tuition_ibanking/
├── main.py                    # FastAPI application
├── database.py                # Database connection
├── models.py                  # SQLAlchemy models
├── schemas.py                 # Pydantic schemas
├── crud.py                    # CRUD operations
├── routers/                   # API routes
│   ├── auth.py               # Authentication
│   ├── payments.py           # Payment processing
│   └── students.py           # Student management
├── utils/otp.py              # Gmail API & OTP utilities
└── seeds.py                   # Demo data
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

## Luồng Logic Nghiệp vụ

### Payment Processing Flow
```
1. User Login
2. Student Lookup (MSSV validation)
3. Balance Check
4. Create Transaction
5. Send OTP to Payer Email
6. Verify OTP (3 attempts max)
7. Confirm Payment
8. Deduct Balance
9. Mark Student Paid
10. Send Email Notifications
```

### OTP Security Flow
```
1. Generate 6-digit OTP
2. Store in DB with 5min expiry
3. Send to Payer Email
4. Verify OTP
5. Check Retry Count (max 3)
6. Mark Used or Increment Retry
```

## Tính năng Bảo mật

### Input Validation
- **MSSV**: 8 characters, alphanumeric only
- **OTP**: 6 digits
- **Email**: Proper format validation
- **Amount**: Positive numbers

### Authentication
- Password hashing
- JWT token validation
- Session management
- User authorization

### Payment Security
- Balance verification
- OTP-based verification
- Transaction state validation
- Duplicate payment prevention

## API Endpoints

### Authentication
- `POST /auth/login` - User login

### Student Management
- `GET /api/students/{student_id}` - Get student by MSSV
- `POST /api/students` - Create student
- `PUT /api/students/{student_id}` - Update student
- `DELETE /api/students/{student_id}` - Delete student

### Payment Processing
- `POST /payments/init` - Initialize payment
- `POST /payments/send-otp` - Send OTP
- `POST /payments/verify-otp` - Verify OTP
- `POST /payments/confirm` - Confirm payment

## Tính năng Chính

### OTP Retry Logic
- Maximum 3 attempts per OTP
- Retry count tracking
- Transaction cancellation after max retries
- OTP regeneration on resend

### MSSV Validation
- 8-character alphanumeric validation
- No special characters or Vietnamese accents
- Real-time validation
- Error handling

### Balance Checking
- Pre-payment balance verification
- Insufficient funds handling
- Real-time balance updates
- Transaction rollback on failure

### Gmail API Integration
- OTP delivery to payer via Gmail API
- Payment confirmation to payer via Gmail API
- Payment notification to student via Gmail API
- OAuth 2.0 authentication with Google Cloud
- Error handling for Gmail API failures

## Phát triển

### Installation
```bash
pip install -r requirements.txt
pip install pydantic[email]
# Setup Gmail API credentials
python scripts/gmail_authorize.py
python seeds.py
uvicorn main:app --reload
```

### Testing
```bash
python -m pytest
curl http://localhost:8000/health
```

## Hiệu suất

### Optimization
- Database connection pooling
- Query optimization
- Response caching
- Async operations

### Monitoring
- Request/response logging
- Performance metrics
- Error tracking
- Database query analysis

## 🔮 Future Considerations

### Technology Upgrades
- PostgreSQL migration
- Redis caching
- Message queue integration
- Advanced monitoring

### Feature Enhancements
- WebSocket support
- Mobile API optimization
- Data analytics
- Fraud detection

### Infrastructure
- Docker containerization
- Kubernetes orchestration
- Cloud deployment
- CI/CD pipeline

---

**Project Architecture** - Scalable, secure, và maintainable system design
