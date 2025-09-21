from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from schemas import StudentCreate, StudentOut, StudentUpdate
from models import Student
import crud
import re

router = APIRouter()

def validate_student_id(student_id: str) -> None:
    """Validate student ID format: exactly 8 characters, alphanumeric only"""
    if not student_id:
        raise HTTPException(status_code=400, detail="Student ID is required")
    
    if len(student_id) != 8:
        raise HTTPException(status_code=400, detail="Student ID must be exactly 8 characters")
    
    if not re.match(r'^[A-Za-z0-9]+$', student_id):
        raise HTTPException(status_code=400, detail="Student ID must contain only letters and numbers (no special characters or Vietnamese accents)")

@router.get("/students", response_model=list[StudentOut])
def get_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: str = Query(None),
    is_paid: bool = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Student)
    
    if search:
        query = query.filter(
            Student.student_id.contains(search) | 
            Student.full_name.contains(search)
        )
    
    if is_paid is not None:
        query = query.filter(Student.is_paid == is_paid)
    
    return query.offset(skip).limit(limit).all()

@router.get("/students/{student_id}", response_model=StudentOut)
def get_student(student_id: str, db: Session = Depends(get_db)):
    # Validate student ID format
    validate_student_id(student_id)
    
    student = crud.get_student_by_student_id(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@router.post("/students", response_model=StudentOut)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    # Validate student ID format
    validate_student_id(student.student_id)
    
    existing = crud.get_student_by_student_id(db, student.student_id)
    if existing:
        raise HTTPException(status_code=400, detail="Student ID already exists")
    
    db_student = Student(**student.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

@router.put("/students/{student_id}", response_model=StudentOut)
def update_student(student_id: str, student_update: StudentUpdate, db: Session = Depends(get_db)):
    # Validate current student ID format
    validate_student_id(student_id)
    
    student = crud.get_student_by_student_id(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    if student_update.student_id and student_update.student_id != student_id:
        # Validate new student ID format
        validate_student_id(student_update.student_id)
        existing = crud.get_student_by_student_id(db, student_update.student_id)
        if existing:
            raise HTTPException(status_code=400, detail="Student ID already exists")
    
    for field, value in student_update.model_dump(exclude_unset=True).items():
        setattr(student, field, value)
    
    db.commit()
    db.refresh(student)
    return student

@router.delete("/students/{student_id}")
def delete_student(student_id: str, db: Session = Depends(get_db)):
    # Validate student ID format
    validate_student_id(student_id)
    
    student = crud.get_student_by_student_id(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    has_transactions = db.query(Student).join(Student.transactions).filter(Student.id == student.id).first()
    if has_transactions:
        raise HTTPException(status_code=400, detail="Cannot delete student with existing transactions")
    
    db.delete(student)
    db.commit()
    return {"message": "Student deleted successfully"}