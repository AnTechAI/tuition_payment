# 🚀 Tuition iBanking - Quick Start Guide

> **Hướng dẫn nhanh để chạy hệ thống thanh toán học phí**

## ⚡ **Quick Setup (5 phút)**

### **1. Prerequisites**
- Python 3.11+ đã cài đặt
- Git (optional, để clone repository)

### **2. Installation**

```bash
# Clone repository (nếu có)
git clone <repository-url>
cd tuition_ibanking

# Tạo virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.\.venv\Scripts\Activate.ps1
# Linux/Mac:
source .venv/bin/activate

# Cài đặt dependencies
pip install -r requirements.txt
```

### **3. Run Application**

```bash
# Chạy server
uvicorn main:app --reload
```

### **4. Access Application**

- **🌐 Web Interface:** http://127.0.0.1:8000
- **📚 API Docs:** http://127.0.0.1:8000/docs
- **📖 ReDoc:** http://127.0.0.1:8000/redoc

---

## 🎯 **Demo Flow**

### **Step 1: Login**
- **Username:** `demo`
- **Password:** `demo123`

### **Step 2: Payment Process**
1. Nhập **MSSV:** `SV001`, `SV002`, hoặc `SV003`
2. Kiểm tra thông tin sinh viên và số tiền
3. Đồng ý điều khoản
4. Nhấn **"Xác nhận giao dịch"**

### **Step 3: OTP Verification**
1. Nhập mã OTP (hiển thị trong console)
2. Nhấn **"Xác thực OTP"**

### **Step 4: Payment Confirmation**
1. Nhấn **"Xác nhận thanh toán"**
2. Xem kết quả và số dư mới

---

## 🧪 **Testing APIs**

### **Authentication**
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "demo", "password": "demo123"}'
```

### **Student Management**
```bash
# Lấy danh sách sinh viên
curl "http://localhost:8000/api/students"

# Lấy thông tin sinh viên cụ thể
curl "http://localhost:8000/api/students/SV001"

# Tạo sinh viên mới
curl -X POST "http://localhost:8000/api/students" \
  -H "Content-Type: application/json" \
  -d '{"student_id": "SV004", "full_name": "Tran Thi D", "tuition_amount": 2500000}'
```

### **Payment Flow**
```bash
# 1. Initialize payment
curl -X POST "http://localhost:8000/payments/init" \
  -H "Content-Type: application/json" \
  -d '{"payer_username": "demo", "student_id": "SV001", "amount": 2000000}'

# 2. Send OTP (check console for OTP code)
curl -X POST "http://localhost:8000/payments/send-otp" \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1}'

# 3. Verify OTP
curl -X POST "http://localhost:8000/payments/verify-otp" \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1, "otp_code": "123456"}'

# 4. Confirm payment
curl -X POST "http://localhost:8000/payments/confirm" \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1}'
```

### **Transaction History**
```bash
# Lịch sử giao dịch của user
curl "http://localhost:8000/api/transactions/1"

# Tất cả giao dịch
curl "http://localhost:8000/api/transactions/all"

# Thống kê giao dịch
curl "http://localhost:8000/api/transactions/stats/summary"
```

---

## 🔧 **Development Commands**

### **Run Tests**
```bash
# Chạy tất cả tests
python run_tests.py

# Chạy test cụ thể
python -m pytest tests/test_edge_cases.py -v
python -m pytest tests/test_concurrency.py -v
python -m pytest tests/test_performance.py -v
```

### **Database Operations**
```bash
# Reset database (xóa và tạo lại)
rm tuition_ibanking.db
uvicorn main:app --reload

# Xem database schema
sqlite3 tuition_ibanking.db ".schema"
```

### **Code Quality**
```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .
```

---

## 📊 **Demo Data**

Hệ thống tự động tạo demo data khi khởi động:

### **Users**
| Username | Password | Full Name | Balance |
|----------|----------|-----------|---------|
| demo | demo123 | Demo User | 5,000,000 VND |

### **Students**
| Student ID | Full Name | Tuition Amount | Status |
|------------|-----------|----------------|--------|
| SV001 | Nguyen Van A | 2,000,000 VND | Unpaid |
| SV002 | Tran Thi B | 3,500,000 VND | Unpaid |
| SV003 | Le Van C | 1,800,000 VND | Unpaid |

---

## 🐛 **Troubleshooting**

### **Common Issues**

#### **1. ModuleNotFoundError**
```bash
# Đảm bảo virtual environment đã được activate
.\.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate     # Linux/Mac

# Cài đặt lại dependencies
pip install -r requirements.txt
```

#### **2. Port Already in Use**
```bash
# Sử dụng port khác
uvicorn main:app --reload --port 8001
```

#### **3. Database Locked**
```bash
# Xóa database và restart
rm tuition_ibanking.db
uvicorn main:app --reload
```

#### **4. Import Errors**
```bash
# Kiểm tra Python path
python -c "import sys; print(sys.path)"

# Cài đặt missing packages
pip install fastapi uvicorn sqlalchemy python-multipart email-validator
```

### **Debug Mode**
```bash
# Chạy với debug logging
uvicorn main:app --reload --log-level debug
```

---

## 📱 **Mobile Testing**

### **Local Network Access**
```bash
# Tìm IP address
ipconfig  # Windows
ifconfig  # Linux/Mac

# Chạy server với host 0.0.0.0
uvicorn main:app --reload --host 0.0.0.0

# Access từ mobile: http://YOUR_IP:8000
```

---

## 🔒 **Security Notes**

### **Development Only**
- Mock authentication (không dùng cho production)
- OTP hiển thị trong console (không gửi email thật)
- SQLite database (không phù hợp cho production)

### **Production Considerations**
- Sử dụng JWT authentication
- Tích hợp email service thật
- Sử dụng PostgreSQL/MySQL
- HTTPS encryption
- Rate limiting

---

## 📚 **Next Steps**

1. **Explore API Documentation:** http://localhost:8000/docs
2. **Read Full Documentation:** [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
3. **Understand Architecture:** [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md)
4. **Run Test Suite:** `python run_tests.py`
5. **Customize for Your Needs:** Modify schemas, models, và business logic

---

## 🆘 **Support**

### **Documentation**
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [Pydantic Docs](https://pydantic-docs.helpmanual.io/)

### **Issues**
- Kiểm tra console logs
- Xem error messages trong browser
- Chạy tests để verify functionality

---

**🎓 Dự án giữa kỳ môn Kiến trúc hướng dịch vụ - Fall 2025**  
**👨‍💻 Tác giả:** Phạm Hoàng Sơn - 521H0476  
**🏫 Trường:** Đại học Tôn Đức Thắng