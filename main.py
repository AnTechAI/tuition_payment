from fastapi import FastAPI
import os
import sys
from pathlib import Path

# Kiểm tra file .env trước khi chạy
def check_env_file():
    """Kiểm tra file .env có tồn tại không"""
    env_file = Path(".env")
    if not env_file.exists():
        print("Lỗi: Không tìm thấy file .env!")
        print("Vui lòng tạo file .env với các biến môi trường cần thiết.")
        print("Tham khảo file .env.example để biết cấu trúc.")
        sys.exit(1)
    print("File .env đã được tìm thấy!")

# Kiểm tra .env trước khi import các module khác
check_env_file()

try:
    from dotenv import load_dotenv, find_dotenv
    load_dotenv(find_dotenv())
    print("Đã load biến môi trường từ file .env")
except Exception as e:
    print(f"Cảnh báo: Không thể load file .env: {e}")
    sys.exit(1)
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from database import create_tables, SessionLocal
import models
from routers import auth, payments
import seeds
from routers import auth, payments, students, transactions
from routers import system

app = FastAPI(title="Tuition iBanking", version="0.1.0")

# Serve static files (absolute path so it works from any CWD)
BASE_DIR = Path(__file__).parent.resolve()
STATIC_DIR = str((BASE_DIR / "static").resolve())
INDEX_HTML = str((BASE_DIR / "static" / "index.html").resolve())
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.on_event("startup")
def on_startup():
    # Optional: reset local SQLite DB when env flag is set
    try:
        if os.getenv("RESET_DB_ON_STARTUP", "").lower() in ("1", "true", "yes"):
            db_path = "tuition_ibanking.db"
            if os.path.exists(db_path):
                os.remove(db_path)
    except Exception:
        pass
    create_tables()
    db = SessionLocal()
    try:
        seeds.run(db)
    finally:
        db.close()

@app.get("/")
async def read_index():
    return FileResponse(INDEX_HTML)

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(payments.router, prefix="/payments", tags=["payments"])
app.include_router(students.router, prefix="/api", tags=["students"])
app.include_router(transactions.router, prefix="/api", tags=["transactions"])
app.include_router(system.router, prefix="/system", tags=["system"])