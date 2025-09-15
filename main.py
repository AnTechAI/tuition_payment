from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import create_tables, SessionLocal
import models
from routers import auth, payments
import seeds
from routers import auth, payments, students, transactions

app = FastAPI(title="Tuition iBanking", version="0.1.0")

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.on_event("startup")
def on_startup():
    create_tables()
    db = SessionLocal()
    try:
        seeds.run(db)
    finally:
        db.close()

@app.get("/")
async def read_index():
    return FileResponse('templates/index.html')

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(payments.router, prefix="/payments", tags=["payments"])

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(payments.router, prefix="/payments", tags=["payments"])
app.include_router(students.router, prefix="/api", tags=["students"])
app.include_router(transactions.router, prefix="/api", tags=["transactions"])