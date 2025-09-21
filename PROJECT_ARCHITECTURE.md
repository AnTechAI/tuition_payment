# 🏗️ Tuition iBanking - Project Architecture

> **Tài liệu kiến trúc hệ thống thanh toán học phí**

## 📋 **Tổng quan kiến trúc**

Tuition iBanking được thiết kế theo mô hình **Service-Oriented Architecture (SOA)** với các thành phần được tách biệt rõ ràng, đảm bảo tính mở rộng, bảo trì và kiểm thử.

## 🎯 **Kiến trúc tổng thể**

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                      │
├─────────────────────────────────────────────────────────────┤
│  Web Interface (HTML/CSS/JS)  │  API Documentation         │
│  - Responsive Design          │  - Swagger UI              │
│  - Real-time Validation       │  - ReDoc                   │
│  - Progress Indicators        │  - Interactive Testing     │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                       │
├─────────────────────────────────────────────────────────────┤
│  FastAPI Application          │  Business Logic            │
│  - Route Handlers             │  - Payment Processing      │
│  - Request/Response Models    │  - OTP Management          │
│  - Error Handling             │  - Concurrency Control     │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                     DATA ACCESS LAYER                      │
├─────────────────────────────────────────────────────────────┤
│  CRUD Operations              │  Database Models           │
│  - User Management            │  - SQLAlchemy ORM          │
│  - Student Management         │  - Relationship Mapping    │
│  - Transaction Management     │  - Data Validation         │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                      DATA LAYER                            │
├─────────────────────────────────────────────────────────────┤
│  SQLite Database              │  Data Storage              │
│  - User Data                  │  - Transaction Logs        │
│  - Student Records            │  - OTP Records             │
│  - Payment History            │  - System Metadata         │
└─────────────────────────────────────────────────────────────┘
```

## 📁 **Cấu trúc thư mục chi tiết**

```
tuition_ibanking/
├── 📄 main.py                          # FastAPI application entry point
├── 📄 database.py                      # Database configuration & connection
├── 📄 models.py                        # SQLAlchemy ORM models
├── 📄 schemas.py                       # Pydantic request/response models
├── 📄 crud.py                         # Database operations layer
├── 📄 seeds.py                        # Demo data seeding
├── 📁 routers/                        # API route handlers
│   ├── 📄 __init__.py                 # Package initialization
│   ├── 📄 auth.py                     # Authentication endpoints
│   ├── 📄 payments.py                 # Payment processing endpoints
│   ├── 📄 students.py                 # Student management endpoints
│   └── 📄 transactions.py             # Transaction history endpoints
├── 📁 utils/                          # Utility functions
│   ├── 📄 __init__.py                 # Package initialization
│   └── 📄 otp.py                      # OTP generation & management
├── 📁 templates/                      # HTML templates
│   └── 📄 index.html                  # Main web interface
├── 📁 static/                         # Static assets
│   ├── 📁 css/                        # Stylesheets
│   │   ├── 📄 main.css                # Main styles
│   │   └── 📄 additional.css          # Additional styles
│   └── 📁 js/                         # JavaScript files
│       └── 📄 app.js                  # Frontend logic
├── 📁 tests/                          # Test suite
│   ├── 📄 test_edge_cases.py          # Edge case testing
│   ├── 📄 test_concurrency.py         # Concurrency testing
│   └── 📄 test_performance.py         # Performance testing
├── 📄 run_tests.py                    # Test runner script
├── 📄 requirements.txt                # Python dependencies
└── 📄 tuition_ibanking.db             # SQLite database file
```

## 🔧 **Thành phần kiến trúc**

### **1. Presentation Layer**

#### **Web Interface (`templates/index.html`)**
- **Responsive Design:** Bootstrap 5 framework
- **Real-time Validation:** JavaScript validation
- **Progress Indicators:** Step-by-step payment flow
- **Loading States:** User feedback during operations
- **Error Handling:** Toast notifications và alert system

#### **API Documentation**
- **Swagger UI:** Interactive API testing
- **ReDoc:** Alternative documentation format
- **Auto-generated:** Từ Pydantic schemas

### **2. Application Layer**

#### **FastAPI Application (`main.py`)**
```python
# Core application setup
app = FastAPI(title="Tuition iBanking", version="0.1.0")

# Router registration
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(payments.router, prefix="/payments", tags=["payments"])
app.include_router(students.router, prefix="/api", tags=["students"])
app.include_router(transactions.router, prefix="/api", tags=["transactions"])

# Static file serving
app.mount("/static", StaticFiles(directory="static"), name="static")
```

#### **Route Handlers**
- **Authentication (`routers/auth.py`):** User login/logout
- **Payments (`routers/payments.py`):** Payment processing flow
- **Students (`routers/students.py`):** Student CRUD operations
- **Transactions (`routers/transactions.py`):** Transaction history & analytics

### **3. Data Access Layer**

#### **CRUD Operations (`crud.py`)**
```python
# Database operations abstraction
def get_user_by_username(db: Session, username: str) -> User | None
def create_transaction(db: Session, payer_id: int, student_id: int, amount: float) -> Transaction
def deduct_balance_if_enough(db: Session, user_id: int, amount: float) -> bool
def mark_student_paid_if_not(db: Session, student_id: int) -> bool
```

#### **Database Models (`models.py`)**
```python
# SQLAlchemy ORM models
class User(Base):
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    # ... other fields

class Student(Base):
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(20), unique=True, index=True, nullable=False)
    # ... other fields

class Transaction(Base):
    id = Column(Integer, primary_key=True, index=True)
    payer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    # ... other fields

class OTP(Base):
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    # ... other fields
```

### **4. Data Layer**

#### **Database Configuration (`database.py`)**
```python
# SQLite database setup
DATABASE_URL = "sqlite:///./tuition_ibanking.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
```

## 🔄 **Data Flow Architecture**

### **Payment Processing Flow**
```
1. User Login
   ↓
2. Initialize Payment (POST /payments/init)
   ↓
3. Send OTP to Payer Email (POST /payments/send-otp)
   ↓
4. Verify OTP (POST /payments/verify-otp) - Cho phép 3 lần thử
   ↓
5. Confirm Payment (POST /payments/confirm)
   ↓
6. Update Database (Atomic Operations)
   ↓
7. Send Email Notifications (Payer + Student)
```

### **Concurrency Control**
```python
# Atomic balance update
def deduct_balance_if_enough(db: Session, user_id: int, amount: float) -> bool:
    result = db.execute(
        update(User)
        .where(User.id == user_id, User.available_balance >= amount)
        .values(available_balance=User.available_balance - amount)
    )
    return result.rowcount == 1

# Double-payment prevention
def mark_student_paid_if_not(db: Session, student_id: int) -> bool:
    result = db.execute(
        update(Student)
        .where(Student.id == student_id, Student.is_paid.is_(False))
        .values(is_paid=True)
    )
    return result.rowcount == 1
```

## 🛡️ **Security Architecture**

### **Input Validation**
- **Pydantic Schemas:** Type validation và data sanitization
- **SQLAlchemy ORM:** SQL injection prevention
- **FastAPI Validation:** Automatic request validation

### **Concurrency Safety**
- **Atomic Operations:** Database-level concurrency control
- **Race Condition Prevention:** WHERE conditions trong UPDATE statements
- **Transaction Isolation:** SQLite ACID properties

### **Error Handling**
- **HTTP Status Codes:** Standard REST API responses
- **Error Messages:** User-friendly error descriptions
- **Logging:** Comprehensive error logging

## 📊 **Database Schema**

### **Entity Relationship Diagram**
```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│    User     │     │  Transaction │     │   Student   │
├─────────────┤     ├──────────────┤     ├─────────────┤
│ id (PK)     │────▶│ payer_id (FK)│     │ id (PK)     │
│ username    │     │ student_id   │────▶│ student_id  │
│ password    │     │ amount       │     │ full_name   │
│ full_name   │     │ status       │     │ tuition_amt │
│ phone       │     │ created_at   │     │ is_paid     │
│ email       │     │ completed_at │     │ created_at  │
│ balance     │     │ id (PK)      │     │ updated_at  │
│ created_at  │     └──────────────┘     └─────────────┘
│ updated_at  │              │
└─────────────┘              │
                             │
                    ┌─────────────┐
                    │     OTP     │
                    ├─────────────┤
                    │ id (PK)     │
                    │ transaction │
                    │ _id (FK)    │
                    │ otp_code    │
                    │ email       │
                    │ is_used     │
                    │ expires_at  │
                    │ created_at  │
                    └─────────────┘
```

## 🧪 **Testing Architecture**

### **Test Structure**
```
tests/
├── test_edge_cases.py      # Boundary conditions
├── test_concurrency.py     # Race conditions
└── test_performance.py     # Load testing
```

### **Test Categories**
1. **Unit Tests:** Individual function testing
2. **Integration Tests:** API endpoint testing
3. **Concurrency Tests:** Multi-threaded scenarios
4. **Performance Tests:** Load và stress testing

## 🚀 **Deployment Architecture**

### **Development Environment**
```
Local Machine
├── Python 3.11+
├── Virtual Environment
├── SQLite Database
└── FastAPI Development Server
```

### **Production Considerations**
- **Database:** PostgreSQL/MySQL thay vì SQLite
- **Authentication:** JWT tokens thay vì mock
- **Email Service:** SMTP integration cho OTP
- **Load Balancer:** Multiple application instances
- **Monitoring:** Logging và metrics collection

## 📈 **Scalability Considerations**

### **Horizontal Scaling**
- **Stateless Design:** No server-side session storage
- **Database Connection Pooling:** Efficient connection management
- **API Gateway:** Request routing và load balancing

### **Performance Optimization**
- **Database Indexing:** Optimized query performance
- **Caching:** Redis cho frequently accessed data
- **Async Operations:** Non-blocking I/O operations

## 🔮 **Future Enhancements**

### **Phase 2 Features**
1. **JWT Authentication:** Production-ready security
2. **Email Integration:** Real OTP delivery
3. **Payment Gateways:** Multiple payment methods
4. **Admin Dashboard:** System management interface
5. **Mobile App:** React Native/Flutter client

### **Phase 3 Features**
1. **Microservices:** Service decomposition
2. **Event Sourcing:** Audit trail và event replay
3. **CQRS:** Command Query Responsibility Segregation
4. **Message Queues:** Asynchronous processing
5. **API Versioning:** Backward compatibility

---

## 📚 **References**

- **[FastAPI Documentation](https://fastapi.tiangolo.com/)**
- **[SQLAlchemy Documentation](https://docs.sqlalchemy.org/)**
- **[Pydantic Documentation](https://pydantic-docs.helpmanual.io/)**
- **[Bootstrap Documentation](https://getbootstrap.com/docs/)**

---

**📅 Cập nhật lần cuối:** 2024-01-01  
**👨‍💻 Tác giả:** Nguyễn Văn A - 521H0476  
**🏫 Trường:** Đại học Tôn Đức Thắng

#### **Student (Mở rộng)**
- `StudentBase`: student_id: str, full_name: str
- `StudentCreate`: student_id: str, full_name: str, tuition_amount: float = Field(gt=0)
- `StudentUpdate`: **Mới** - student_id: str | None, full_name: str | None, tuition_amount: float | None, is_paid: bool | None
- `StudentOut`: id: int, student_id: str, full_name: str, tuition_amount: float, is_paid: bool, created_at: datetime, updated_at: datetime | None

#### **Transaction (Mở rộng)**
- `TransactionCreate`: payer_username: str, student_id: str, amount: float | None
- `TransactionOut`: id: int, payer_id: int, student_id: int, amount: float, status: str, created_at: datetime, completed_at: datetime | None
- `TransactionDetailOut`: **Mới** - Detailed transaction với payer và student info

#### **OTP**
- `OTPRequest`: transaction_id: int
- `OTPDevPreview`: otp: str, expires_at: datetime
- `OTPVerify`: transaction_id: int, otp_code: str

#### **PaymentResult**
- `PaymentResult`: transaction_id: int, status: str, new_balance: float

---

## **2) File seeds.py (Seed dữ liệu demo) - Đã hoàn thiện**

**Mục tiêu**: Có sẵn 1 user nộp tiền và 2–3 sinh viên.

### **Hàm run(db: Session)**:
- Tạo user demo: username=demo, password=demo123 (plaintext), balance=10_000_000
- Thêm 3 Student:
  - SV001, Nguyen Van A, tuition_amount=2_000_000
  - SV002, Tran Thi B, tuition_amount=3_500_000  
  - SV003, Le Van C, tuition_amount=1_800_000
- Chỉ thêm nếu chưa tồn tại (check theo username/student_id)

---

## **3) File utils/otp.py - Đã hoàn thiện**

**Mục tiêu**: Sinh OTP và "gửi" email giả lập.

### **Hàm đã implement**:
- `generate_otp(length: int = 6) -> str`: Random 0-9, đủ length
- `expiry(minutes: int = 5) -> datetime`: now + 5'
- `send_otp_mock(email: str, otp: str) -> None`: Log ra console (DEV)

---

## **4) File crud.py - Đã hoàn thiện**

**Mục tiêu**: Tách logic khỏi routers, dễ test.

### **Hàm đã implement**:

#### **Read operations**:
- `get_user_by_username(db, username)`
- `get_student_by_student_id(db, student_id)`
- `get_transaction(db, transaction_id)`

#### **Create operations**:
- `create_transaction(db, payer_id, student_id, amount)` -> Transaction với status=pending
- `create_otp(db, transaction_id, code, email, expires_at)`

#### **Update operations (Concurrency-safe)**:
- `mark_otp_used(db, otp_id)`
- `set_tx_status(db, tx_id, status, completed_at=None)`
- `deduct_balance_if_enough(db, user_id, amount)` -> bool
  - UPDATE users SET available_balance = available_balance - :amount WHERE id=:user_id AND available_balance >= :amount
  - Kiểm tra rowcount == 1 (chống race condition)
- `mark_student_paid_if_not(db, student_id)` -> bool
  - UPDATE students SET is_paid=1 WHERE id=:id AND is_paid=0
  - Kiểm tra rowcount == 1 (chống double-pay)

---

## **5) File routers/auth.py - Đã hoàn thiện**

**Mục tiêu**: Login mock, trả "token" đơn giản.

### **Route đã implement**:
- `POST /auth/login` nhận `schemas.LoginRequest`
- Logic: Tìm user theo username, so sánh password (plaintext cho mock)
- Tạo token giả lập: f"mock-{user.id}-{int(time.time())}"
- Trả `schemas.LoginResponse`

---

## **6) File routers/payments.py - Đã hoàn thiện**

**Mục tiêu**: Luồng nộp học phí + OTP theo đúng yêu cầu.

### **Routes đã implement**:

#### **POST /payments/init** (body: schemas.TransactionCreate)
- Tìm payer theo username; tìm student theo student_id
- Nếu student.is_paid đã True → 409
- amount: nếu không truyền → lấy student.tuition_amount
- Tạo Transaction status=pending → trả schemas.TransactionOut

#### **POST /payments/send-otp** (body: schemas.OTPRequest)
- Lấy TX; nếu status != "pending" → 400
- Sinh otp, expires_at=5'
- Lưu OTP(transaction_id, otp_code, email=payer.email, is_used=False, expires_at=...)
- Gửi OTP đến email của payer (người đăng nhập) thay vì student
- Gọi utils.otp.send_otp_email(payer.email, otp)
- Trả thông tin: message và expires_at

#### **POST /payments/verify-otp** (body: schemas.OTPVerify)
- Tìm OTP theo transaction_id, kiểm tra:
  - Chưa dùng (is_used=False)
  - Chưa hết hạn
  - otp_code khớp
- **OTP Retry Logic**: Tăng retry_count nếu sai, cho phép 3 lần thử
- Nếu sai 3 lần: Đánh dấu transaction "failed"
- Nếu đúng: Đánh dấu is_used=True, set TX status="otp_verified" → trả TransactionOut

#### **POST /payments/confirm** (body: schemas.OTPRequest)
- Lấy TX; yêu cầu status=="otp_verified", nếu không → 400
- Thực hiện tuần tự:
  - `deduct_balance_if_enough(user_id, amount)` → nếu False: set TX failed, 409 "insufficient funds"
  - `mark_student_paid_if_not(student_id)` → nếu False: set TX failed, 409 "already paid"
  - Nếu cả hai bước OK → set TX success, completed_at=now
- Gửi email thông báo:
  - Payer: xác nhận thanh toán với thông tin giao dịch và số dư mới
  - Student: thông báo học phí đã được thanh toán với thông tin người thanh toán
- Trả PaymentResult: status="success" và new_balance

---

## **7) File routers/students.py - MỚI THÊM (CRUD đầy đủ)**

**Mục tiêu**: API quản lý sinh viên với CRUD operations đầy đủ.

### **Routes đã implement**:

#### **GET /api/students**
- Pagination: skip, limit (default 100, max 1000)
- Filtering: search (theo student_id hoặc full_name), is_paid
- Trả list[StudentOut]

#### **GET /api/students/{student_id}**
- Trả StudentOut cụ thể
- 404 nếu không tìm thấy

#### **POST /api/students**
- Tạo student mới với StudentCreate
- Validation: student_id unique, tuition_amount > 0
- Trả StudentOut

#### **PUT /api/students/{student_id}**
- Update student với StudentUpdate (partial update)
- Validation: student_id unique nếu thay đổi
- Trả StudentOut

#### **DELETE /api/students/{student_id}**
- Xóa student
- Kiểm tra: không được xóa nếu có transactions
- Trả message thành công

---

## **8) File routers/transactions.py - MỚI THÊM (Lịch sử giao dịch nâng cao)**

**Mục tiêu**: API lịch sử giao dịch với filtering và pagination.

### **Routes đã implement**:

#### **GET /api/transactions/{user_id}**
- Lịch sử giao dịch của user cụ thể
- Pagination: skip, limit (default 50, max 500)
- Filtering: status, start_date, end_date, student_id
- Trả list[TransactionDetailOut] với thông tin payer và student

#### **GET /api/transactions/all**
- Lịch sử tất cả giao dịch (admin view)
- Thêm filter: payer_username
- Trả list[TransactionDetailOut]

#### **GET /api/transactions/stats/summary**
- Thống kê giao dịch
- Filtering: start_date, end_date
- Trả: total_transactions, successful_transactions, pending_transactions, failed_transactions, success_rate, total_amount

---

## **9) Tích hợp vào main.py - Đã hoàn thiện**

### **Import và include routers**:
```python
from routers import auth, payments, students, transactions
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(payments.router, prefix="/payments", tags=["payments"])
app.include_router(students.router, prefix="/api", tags=["students"])
app.include_router(transactions.router, prefix="/api", tags=["transactions"])
```

### **Startup**:
- `create_tables()`
- Tạo session và gọi `seeds.run(db)` lần đầu
- Health-check `/health`

---

## **10) Testing - MỚI THÊM**

### **Edge Cases Testing** (`tests/test_edge_cases.py`):
- Student validation edge cases (negative amounts, duplicates, etc.)
- Transaction edge cases (insufficient balance, non-existent entities)
- Pagination edge cases (negative skip, invalid limits)
- Date filtering edge cases (invalid formats, future dates)
- OTP edge cases (invalid codes, expired OTP)
- Concurrent operations testing

### **Concurrency Testing** (`tests/test_concurrency.py`):
- Concurrent student reads
- Race conditions in student creation
- Concurrent transaction creation
- Concurrent balance updates
- Concurrent student updates
- High load operations
- Database connection pool stress
- Transaction isolation testing

### **Performance Testing** (`tests/test_performance.py`):
- Response times for various endpoints
- Pagination performance
- Concurrent request performance
- Database query performance
- Memory usage stress testing
- API throughput testing
- Error handling performance

### **Test Runner** (`run_tests.py`):
- Script tự động chạy tất cả test suites
- Install dependencies tự động
- Summary report với pass/fail status

---

## **11) Frontend UI/UX - ĐÃ CẢI THIỆN**

### **Modern Responsive Design**:
- Bootstrap 5 framework
- Font Awesome icons
- Gradient backgrounds và modern styling
- Responsive design cho mobile/tablet
- Card-based layout với shadows và animations

### **Enhanced UX Features**:
- Multi-tab navigation (Login, Payment, Student Management, Transaction History)
- Real-time form validation
- Loading states và progress indicators
- Toast notifications
- Modal dialogs cho student management
- Advanced filtering và search
- Pagination với page size options

### **Student Management Interface**:
- CRUD operations cho students
- Search và filter functionality
- Bulk operations support
- Data table với sorting
- Modal forms cho add/edit

### **Transaction History Interface**:
- Advanced filtering (status, date range, student, payer)
- Detailed transaction view với payer/student info
- Statistics dashboard
- Export functionality (có thể mở rộng)

---

## **12) API Documentation - MỚI THÊM**

### **Comprehensive Documentation** (`API_DOCUMENTATION.md`):
- Complete endpoint documentation với examples
- Request/response schemas
- Error handling documentation
- Usage examples với curl commands
- Data models documentation
- Security considerations
- Testing guidelines

---

## **Trình tự thực nghiệm luồng trên Swagger**

1) **POST /auth/login** → lấy token (mock, chỉ để hiển thị)
2) **POST /payments/init** → nhận transaction_id
3) **POST /payments/send-otp** → OTP gửi "giả" (console/response DEV)
4) **POST /payments/verify-otp** → status otp_verified
5) **POST /payments/confirm** → nếu đủ tiền và chưa ai trả → success, trừ tiền, student.is_paid=True

## **Kiểm thử nhanh (manual)**

- Case đủ tiền → success và balance giảm đúng
- Case thiếu tiền → failed: insufficient funds
- Case cùng MSSV confirm đồng thời: một yêu cầu sẽ success, yêu cầu còn lại bị chặn ở bước mark_student_paid_if_not (409)
- Case OTP sai/expired → 400

## **Chạy Tests**

```bash
python run_tests.py
```

Hoặc chạy từng test suite riêng:
```bash
python -m pytest tests/test_edge_cases.py -v
python -m pytest tests/test_concurrency.py -v  
python -m pytest tests/test_performance.py -v
```

## **Chạy ứng dụng**

```bash
uvicorn main:app --reload
```

Truy cập:
- UI: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
