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
        dict(student_id="SV002", full_name="Max Noah", email="maxnoah901@gmail.com", tuition_amount=3_500_000.0),
        dict(student_id="SV003", full_name="Hoang Son", email="hoangsondz1910@gmail.com", tuition_amount=1_800_000.0),
        dict(student_id="SV004", full_name="Dang Thi Ngoc Yen", email="ngocyendang2003@gmail.com", tuition_amount=2_200_000.0),
        dict(student_id="SV005", full_name="Ngoc Yen TDTU", email="02100292@student.tdtu.edu.vn", tuition_amount=2_750_000.0),
        dict(student_id="SV006", full_name="Le Van C", email="sv006@example.com", tuition_amount=1_500_000.0),
        dict(student_id="SV007", full_name="Pham Thi D", email="sv007@example.com", tuition_amount=3_000_000.0),
        dict(student_id="SV008", full_name="Do Van E", email="sv008@example.com", tuition_amount=4_200_000.0),
        dict(student_id="SV009", full_name="Bui Thi F", email="sv009@example.com", tuition_amount=2_400_000.0),
        dict(student_id="SV010", full_name="Vu Van G", email="sv010@example.com", tuition_amount=3_100_000.0),
    ]
    for it in items:
        existed = db.query(Student).filter(Student.student_id == it["student_id"]).first()
        if existed is None:
            db.add(Student(**it))
    db.commit()

def run(db: Session) -> None:
    upsert_demo_user(db)
    upsert_demo_students(db)