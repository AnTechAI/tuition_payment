from fastapi import FastAPI
from database import create_tables

app = FastAPI(title="Tuition iBanking", version="0.1.0")

@app.on_event("startup")
def on_startup():
    create_tables()

@app.get("/health")
def health():
    return {"status": "ok"}