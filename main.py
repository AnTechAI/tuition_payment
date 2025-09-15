from fastapi import FastAPI
from database import create_tables, SessionLocal
import models
from routers import auth, payments
import seeds

app = FastAPI(title="Tuition iBanking", version="0.1.0")

@app.on_event("startup")
def on_startup():
    create_tables()
    db = SessionLocal()
    try:
        seeds.run(db)
    finally:
        db.close()

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(payments.router, prefix="/payments", tags=["payments"])