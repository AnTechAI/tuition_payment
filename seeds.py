from sqlalchemy.orm import Session
from models import User, Student

def upsert_demo_user(db: Session) -> None:
    user = db.query(User).filter(User.username == "demo").first()
    if user is None:
        user = User(
            username="demo",
            password="demo123",
            full_name="Demo User",
            phone_number="0900000000",
            email="hoangsondz1910@gmail.com",
            available_balance=5_000_000.0,
        )
        db.add(user)
        db.commit()

def upsert_demo_students(db: Session) -> None:
    items = [
        dict(student_id="SV001", full_name="Pham Hoang Son", email="hsondz1910@gmail.com", tuition_amount=2_000_000.0),
        dict(student_id="SV002", full_name="MaxNoah", email="maxnoah901@gmail.com", tuition_amount=3_500_000.0),
        dict(student_id="SV003", full_name="Hoang Son", email="hoangsondz1910@gmail.com", tuition_amount=1_800_000.0),
    ]
    for it in items:
        existed = db.query(Student).filter(Student.student_id == it["student_id"]).first()
        if existed is None:
            db.add(Student(**it))
    db.commit()

def run(db: Session) -> None:
    upsert_demo_user(db)
    upsert_demo_students(db)