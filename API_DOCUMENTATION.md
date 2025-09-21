# 📚 Tuition iBanking API Documentation

> **Tài liệu API đầy đủ cho hệ thống thanh toán học phí**

## 📋 **Tổng quan**

API Tuition iBanking cung cấp các endpoint để quản lý sinh viên, xử lý thanh toán học phí và theo dõi lịch sử giao dịch. Tất cả API đều sử dụng JSON format và trả về HTTP status codes chuẩn.

## 🌐 **Base URL**

```
http://localhost:8000
```

## 🔐 **Authentication**

Hệ thống sử dụng mock authentication. Sau khi đăng nhập thành công, client sẽ nhận được thông tin user và có thể sử dụng các API khác.

---

## 📖 **API Endpoints**

### **1. Authentication**

#### **POST /auth/login**
Đăng nhập người dùng vào hệ thống.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response (200 OK):**
```json
{
  "user_id": 1,
  "username": "demo",
  "full_name": "Demo User",
  "email": "demo@example.com",
  "available_balance": 5000000.0,
  "token": "mock-1-1703123456"
}
```

**Error Responses:**
- `401 Unauthorized` - Thông tin đăng nhập không hợp lệ

**Example:**
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "demo", "password": "demo123"}'
```

---

### **2. Student Management**

#### **GET /api/students**
Lấy danh sách sinh viên với pagination và filtering.

**Query Parameters:**
- `skip` (int, optional): Số bản ghi bỏ qua (default: 0)
- `limit` (int, optional): Số bản ghi tối đa (default: 100, max: 1000)
- `search` (string, optional): Tìm kiếm theo student_id hoặc full_name
- `is_paid` (boolean, optional): Lọc theo trạng thái thanh toán

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "student_id": "SV001",
    "full_name": "Nguyen Van A",
    "tuition_amount": 2000000.0,
    "is_paid": false,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": null
  }
]
```

**Example:**
```bash
curl "http://localhost:8000/api/students?skip=0&limit=10&search=SV001&is_paid=false"
```

#### **GET /api/students/{student_id}**
Lấy thông tin chi tiết của một sinh viên.

**Path Parameters:**
- `student_id` (string): Mã số sinh viên (phải có đúng 8 ký tự, chỉ chữ cái và số)

**Response (200 OK):**
```json
{
  "id": 1,
  "student_id": "SV001",
  "full_name": "Nguyen Van A",
  "tuition_amount": 2000000.0,
  "is_paid": false,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": null
}
```

**Error Responses:**
- `404 Not Found` - Không tìm thấy sinh viên

#### **POST /api/students**
Tạo sinh viên mới.

**Request Body:**
```json
{
  "student_id": "SV004",
  "full_name": "Tran Thi D",
  "tuition_amount": 2500000.0
}
```

**Response (200 OK):**
```json
{
  "id": 4,
  "student_id": "SV004",
  "full_name": "Tran Thi D",
  "tuition_amount": 2500000.0,
  "is_paid": false,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": null
}
```

**Error Responses:**
- `400 Bad Request` - Student ID đã tồn tại

#### **PUT /api/students/{student_id}**
Cập nhật thông tin sinh viên.

**Path Parameters:**
- `student_id` (string): Mã số sinh viên (phải có đúng 8 ký tự, chỉ chữ cái và số)

**Request Body:**
```json
{
  "full_name": "Nguyen Van A Updated",
  "tuition_amount": 2200000.0
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "student_id": "SV001",
  "full_name": "Nguyen Van A Updated",
  "tuition_amount": 2200000.0,
  "is_paid": false,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### **DELETE /api/students/{student_id}**
Xóa sinh viên.

**Path Parameters:**
- `student_id` (string): Mã số sinh viên (phải có đúng 8 ký tự, chỉ chữ cái và số)

**Response (200 OK):**
```json
{
  "message": "Student deleted successfully"
}
```

**Error Responses:**
- `404 Not Found` - Không tìm thấy sinh viên
- `400 Bad Request` - Không thể xóa sinh viên có giao dịch

---

### **3. Payment Processing**

#### **POST /payments/init**
Khởi tạo giao dịch thanh toán.

**Request Body:**
```json
{
  "payer_username": "demo",
  "student_id": "SV001",
  "amount": 2000000.0
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "payer_id": 1,
  "student_id": 1,
  "amount": 2000000.0,
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z",
  "completed_at": null
}
```

**Error Responses:**
- `404 Not Found` - Không tìm thấy payer hoặc student
- `409 Conflict` - Học phí đã được thanh toán

#### **POST /payments/send-otp**
Gửi mã OTP để xác thực giao dịch. OTP được gửi đến email của người đăng nhập (payer).

**Request Body:**
```json
{
  "transaction_id": 1
}
```

**Response (200 OK):**
```json
{
  "message": "OTP sent",
  "expires_at": "2024-01-01T00:05:00Z"
}
```

**Error Responses:**
- `404 Not Found` - Không tìm thấy giao dịch
- `400 Bad Request` - Trạng thái giao dịch không hợp lệ hoặc payer email chưa được cấu hình
- `500 Internal Server Error` - Không thể gửi email OTP

#### **POST /payments/verify-otp**
Xác thực mã OTP.

**Request Body:**
```json
{
  "transaction_id": 1,
  "otp_code": "123456"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "payer_id": 1,
  "student_id": 1,
  "amount": 2000000.0,
  "status": "otp_verified",
  "created_at": "2024-01-01T00:00:00Z",
  "completed_at": null
}
```

**Error Responses:**
- `400 Bad Request` - OTP không hợp lệ hoặc đã hết hạn
- `400 Bad Request` - OTP verification failed 3 times. Transaction has been cancelled. Please create a new transaction.
- `400 Bad Request` - Invalid OTP. You have X attempts remaining.

#### **POST /payments/confirm**
Xác nhận và hoàn tất thanh toán. Gửi email thông báo đến cả payer và student.

**Request Body:**
```json
{
  "transaction_id": 1
}
```

**Response (200 OK):**
```json
{
  "transaction_id": 1,
  "status": "success",
  "new_balance": 3000000.0
}
```

**Error Responses:**
- `404 Not Found` - Không tìm thấy giao dịch
- `400 Bad Request` - OTP chưa được xác thực
- `409 Conflict` - Số dư không đủ hoặc đã thanh toán

**Email Notifications:**
- Payer nhận email xác nhận thanh toán với thông tin giao dịch và số dư mới
- Student nhận email thông báo học phí đã được thanh toán với thông tin người thanh toán

---

### **4. Transaction History**

#### **GET /api/transactions/{user_id}**
Lấy lịch sử giao dịch của một user.

**Path Parameters:**
- `user_id` (int): ID của user

**Query Parameters:**
- `skip` (int, optional): Số bản ghi bỏ qua (default: 0)
- `limit` (int, optional): Số bản ghi tối đa (default: 50, max: 500)
- `status` (string, optional): Lọc theo trạng thái
- `start_date` (datetime, optional): Ngày bắt đầu
- `end_date` (datetime, optional): Ngày kết thúc
- `student_id` (string, optional): Lọc theo mã sinh viên

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "payer_id": 1,
    "student_id": 1,
    "amount": 2000000.0,
    "status": "success",
    "created_at": "2024-01-01T00:00:00Z",
    "completed_at": "2024-01-01T00:05:00Z",
    "payer": {
      "id": 1,
      "username": "demo",
      "full_name": "Demo User"
    },
    "student": {
      "id": 1,
      "student_id": "SV001",
      "full_name": "Nguyen Van A"
    }
  }
]
```

#### **GET /api/transactions/all**
Lấy tất cả giao dịch trong hệ thống.

**Query Parameters:** (Tương tự như trên, thêm)
- `payer_username` (string, optional): Lọc theo username người thanh toán

#### **GET /api/transactions/stats/summary**
Lấy thống kê tổng quan về giao dịch.

**Query Parameters:**
- `start_date` (datetime, optional): Ngày bắt đầu
- `end_date` (datetime, optional): Ngày kết thúc

**Response (200 OK):**
```json
{
  "total_transactions": 100,
  "successful_transactions": 95,
  "pending_transactions": 3,
  "failed_transactions": 2,
  "success_rate": 95.0,
  "total_amount": 190000000.0
}
```

---

### **5. System**

#### **GET /health**
Kiểm tra trạng thái hệ thống.

**Response (200 OK):**
```json
{
  "status": "ok"
}
```

---

## 🔧 **Data Models**

### **User**
```json
{
  "id": 1,
  "username": "string",
  "password": "string",
  "full_name": "string",
  "phone_number": "string",
  "email": "string",
  "available_balance": 0.0,
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### **Student**
```json
{
  "id": 1,
  "student_id": "string",
  "full_name": "string",
  "tuition_amount": 0.0,
  "is_paid": false,
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### **Transaction**
```json
{
  "id": 1,
  "payer_id": 1,
  "student_id": 1,
  "amount": 0.0,
  "status": "pending|otp_verified|success|failed",
  "created_at": "datetime",
  "completed_at": "datetime"
}
```

### **OTP**
```json
{
  "id": 1,
  "transaction_id": 1,
  "otp_code": "string",
  "email": "string",
  "is_used": false,
  "expires_at": "datetime",
  "created_at": "datetime"
}
```

---

## ⚠️ **Error Handling**

### **HTTP Status Codes**
- `200 OK` - Thành công
- `400 Bad Request` - Dữ liệu đầu vào không hợp lệ
- `401 Unauthorized` - Chưa xác thực
- `403 Forbidden` - Không có quyền truy cập
- `404 Not Found` - Không tìm thấy tài nguyên
- `409 Conflict` - Xung đột dữ liệu
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Lỗi server

### **Error Response Format**
```json
{
  "detail": "Error message description"
}
```

---

## 🔒 **Security Considerations**

1. **Input Validation:** Tất cả input đều được validate bằng Pydantic
2. **SQL Injection Prevention:** Sử dụng SQLAlchemy ORM
3. **Concurrency Safety:** Atomic operations với WHERE conditions
4. **Error Information:** Không expose thông tin nhạy cảm trong error messages

---

## 📝 **Usage Examples**

### **Complete Payment Flow**
```bash
# 1. Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "demo", "password": "demo123"}'

# 2. Initialize payment
curl -X POST "http://localhost:8000/payments/init" \
  -H "Content-Type: application/json" \
  -d '{"payer_username": "demo", "student_id": "SV001", "amount": 2000000}'

# 3. Send OTP
curl -X POST "http://localhost:8000/payments/send-otp" \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1}'

# 4. Verify OTP
curl -X POST "http://localhost:8000/payments/verify-otp" \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1, "otp_code": "123456"}'

# 5. Confirm payment
curl -X POST "http://localhost:8000/payments/confirm" \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": 1}'
```

---

## 📚 **Additional Resources**

- **[Project Architecture](PROJECT_ARCHITECTURE.md)** - Kiến trúc hệ thống
- **[Implementation Summary](IMPLEMENTATION_SUMMARY.md)** - Tóm tắt implementation
- **[Quick Start Guide](QUICK_START.md)** - Hướng dẫn nhanh
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

**📅 Cập nhật lần cuối:** 2025-09-16
**👨‍💻 Tác giả:** Phạm Hoàng Sơn - 521H0476