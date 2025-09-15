from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas import StudentCreate, StudentOut
import crud

router = APIRouter()

@router.get("/students", response_model=list[StudentOut])
def get_students(db: Session = Depends(get_db)):
    return db.query(crud.Student).all()

@router.post("/students", response_model=StudentOut)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    existing = crud.get_student_by_student_id(db, student.student_id)
    if existing:
        raise HTTPException(status_code=400, detail="Student already exists")
    
    db_student = crud.Student(**student.dict())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student