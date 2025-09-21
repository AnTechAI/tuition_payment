# Kiến trúc Dự án - Hệ thống Thanh toán Học phí iBanking

## Tổng quan kiến trúc

Hệ thống thanh toán học phí iBanking được xây dựng theo kiến trúc **3-tier architecture** với **FastAPI** backend, **Vue.js** frontend, và **SQLite** database.

## Kiến trúc tổng thể

```
Frontend (Vue.js) ←→ Backend (FastAPI) ←→ Database (SQLite)
    Port: 5173         Port: 8000         File-based
                              ↓
                         Redis Cache
                         (Lưu trữ OTP)
```

## Kiến trúc Backend

### Cấu trúc Dự án
```
be_tuition_ibanking/
├── main.py                    # Ứng dụng FastAPI
├── database.py                # Kết nối cơ sở dữ liệu
├── models.py                  # Mô hình SQLAlchemy
├── schemas.py                 # Lược đồ Pydantic
├── crud.py                    # Các thao tác CRUD
├── routers/                   # Các tuyến API
│   ├── auth.py               # Xác thực
│   ├── payments.py           # Xử lý thanh toán
│   └── students.py           # Quản lý sinh viên
├── utils/                     # Các hàm tiện ích
│   ├── otp.py                # Gmail API & tiện ích email
│   └── redis_otp.py          # Quản lý OTP dựa trên Redis
└── seeds.py                   # Dữ liệu mẫu
```

### Lược đồ Cơ sở Dữ liệu
```sql
-- Bảng người dùng
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(20),
    email VARCHAR(100),
    available_balance DECIMAL(15,2) DEFAULT 0.0
);

-- Bảng sinh viên
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    tuition_amount DECIMAL(15,2) NOT NULL,
    is_paid BOOLEAN DEFAULT FALSE
);

-- Bảng giao dịch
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

-- Lưu ý: Dữ liệu OTP hiện được lưu trữ trong bộ nhớ đệm Redis thay vì bảng cơ sở dữ liệu
-- Điều này cung cấp hiệu suất tốt hơn và dọn dẹp tự động
```

## Luồng Logic Nghiệp vụ

### Luồng Xử lý Thanh toán
```
1. Đăng nhập Người dùng
2. Tìm kiếm Sinh viên (xác thực MSSV)
3. Kiểm tra Số dư
4. Tạo Giao dịch
5. Gửi OTP đến Email Người thanh toán
6. Xác thực OTP (tối đa 3 lần thử)
7. Xác nhận Thanh toán
8. Trừ Số dư
9. Đánh dấu Sinh viên đã thanh toán
10. Gửi Thông báo Email
```

### Luồng Bảo mật OTP Redis
```
1. Tạo OTP 6 chữ số
2. Lưu trữ trong Redis với TTL 5 phút
3. Gửi đến Email Người thanh toán
4. Xác thực OTP từ Redis
5. Kiểm tra Số lần Thử lại (tối đa 3)
6. Đánh dấu Đã sử dụng hoặc Tăng Số lần Thử
7. Dọn dẹp tự động khi hết hạn
```

## Tính năng Bảo mật

### Xác thực Đầu vào
- **MSSV**: 8 ký tự, chỉ chữ và số
- **OTP**: 6 chữ số
- **Email**: Xác thực định dạng đúng
- **Số tiền**: Số dương

### Xác thực
- Mã hóa mật khẩu
- Xác thực JWT token
- Quản lý phiên
- Ủy quyền người dùng

### Bảo mật Thanh toán
- Xác minh số dư
- Xác thực dựa trên OTP
- Xác thực trạng thái giao dịch
- Ngăn chặn thanh toán trùng lặp

## Các Endpoint API

### Xác thực
- `POST /auth/login` - Đăng nhập người dùng

### Quản lý Sinh viên
- `GET /api/students/{student_id}` - Lấy sinh viên theo MSSV
- `POST /api/students` - Tạo sinh viên
- `PUT /api/students/{student_id}` - Cập nhật sinh viên
- `DELETE /api/students/{student_id}` - Xóa sinh viên

### Xử lý Thanh toán
- `POST /payments/init` - Khởi tạo thanh toán
- `POST /payments/send-otp` - Gửi OTP
- `POST /payments/verify-otp` - Xác thực OTP
- `POST /payments/confirm` - Xác nhận thanh toán

## Tính năng Chính

### Logic Thử lại OTP
- Tối đa 3 lần thử cho mỗi OTP
- Theo dõi số lần thử lại
- Hủy giao dịch sau khi thử tối đa
- Tạo lại OTP khi gửi lại

### Xác thực MSSV
- Xác thực 8 ký tự chữ và số
- Không có ký tự đặc biệt hoặc dấu tiếng Việt
- Xác thực thời gian thực
- Xử lý lỗi

### Kiểm tra Số dư
- Xác minh số dư trước khi thanh toán
- Xử lý số dư không đủ
- Cập nhật số dư thời gian thực
- Hoàn tác giao dịch khi thất bại

### Hệ thống OTP Redis
- Lưu trữ OTP hiệu suất cao trong bộ nhớ
- Quản lý TTL (Thời gian Sống) tự động
- Logic thử lại với tối đa 3 lần thử
- Dọn dẹp tự động khi hết hạn
- Các thao tác an toàn luồng
- Pool kết nối

### Tích hợp Gmail API
- Gửi OTP đến người thanh toán qua Gmail API
- Xác nhận thanh toán đến người thanh toán qua Gmail API
- Thông báo thanh toán đến sinh viên qua Gmail API
- Xác thực OAuth 2.0 với Google Cloud
- Xử lý lỗi cho các lỗi Gmail API

## Phát triển

### Cài đặt
```bash
pip install -r requirements.txt
pip install pydantic[email]
# Cài đặt và thiết lập Redis
python scripts/install_redis.py
# Thiết lập thông tin xác thực Gmail API
python scripts/gmail_authorize.py
python seeds.py
uvicorn main:app --reload
```

### Kiểm thử
```bash
python -m pytest
curl http://localhost:8000/health
```

## Hiệu suất

### Tối ưu hóa
- Pool kết nối cơ sở dữ liệu
- Tối ưu hóa truy vấn
- Bộ nhớ đệm phản hồi
- Các thao tác bất đồng bộ

### Giám sát
- Ghi log yêu cầu/phản hồi
- Chỉ số hiệu suất
- Theo dõi lỗi
- Phân tích truy vấn cơ sở dữ liệu

## Cân nhắc Tương lai

### Nâng cấp Công nghệ
- Di chuyển PostgreSQL
- Bộ nhớ đệm Redis
- Tích hợp hàng đợi tin nhắn
- Giám sát nâng cao

### Cải tiến Tính năng
- Hỗ trợ WebSocket
- Tối ưu hóa API di động
- Phân tích dữ liệu
- Phát hiện gian lận

### Hạ tầng
- Container hóa Docker
- Điều phối Kubernetes
- Triển khai đám mây
- Pipeline CI/CD

---

**Kiến trúc Dự án** - Thiết kế hệ thống có thể mở rộng, an toàn và dễ bảo trì
