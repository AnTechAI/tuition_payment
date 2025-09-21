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
        dict(student_id="SV001234", full_name="Pham Hoang Son", email="hsondz1910@gmail.com", tuition_amount=2_000_000.0),
        dict(student_id="SV002345", full_name="Max Noah", email="maxnoah901@gmail.com", tuition_amount=3_500_000.0),
        dict(student_id="SV003456", full_name="Hoang Son", email="hoangsondz1910@gmail.com", tuition_amount=1_800_000.0),
        dict(student_id="SV004567", full_name="Dang Thi Ngoc Yen", email="ngocyendang2003@gmail.com", tuition_amount=2_200_000.0),
        dict(student_id="SV005678", full_name="Ngoc Yen TDTU", email="02100292@student.tdtu.edu.vn", tuition_amount=2_750_000.0),
        dict(student_id="SV006789", full_name="Le Van Cuong", email="sv006789@example.com", tuition_amount=1_500_000.0),
        dict(student_id="SV007890", full_name="Pham Thi Dung", email="sv007890@example.com", tuition_amount=3_000_000.0),
        dict(student_id="SV008901", full_name="Do Van Em", email="sv008901@example.com", tuition_amount=4_200_000.0),
        dict(student_id="SV009012", full_name="Bui Thi Phuong", email="sv009012@example.com", tuition_amount=2_400_000.0),
        dict(student_id="SV010123", full_name="Vu Van Giang", email="sv010123@example.com", tuition_amount=3_100_000.0),
        dict(student_id="SV011234", full_name="Tran Thi Hoa", email="sv011234@example.com", tuition_amount=2_800_000.0),
        dict(student_id="SV012345", full_name="Nguyen Van Hung", email="sv012345@example.com", tuition_amount=1_900_000.0),
        dict(student_id="SV013456", full_name="Le Thi Lan", email="sv013456@example.com", tuition_amount=3_300_000.0),
        dict(student_id="SV014567", full_name="Pham Van Minh", email="sv014567@example.com", tuition_amount=2_600_000.0),
        dict(student_id="SV015678", full_name="Hoang Thi Nga", email="sv015678@example.com", tuition_amount=4_000_000.0),
        dict(student_id="SV016789", full_name="Do Van Oanh", email="sv016789@example.com", tuition_amount=1_700_000.0),
        dict(student_id="SV017890", full_name="Bui Thi Phuong", email="sv017890@example.com", tuition_amount=2_900_000.0),
        dict(student_id="SV018901", full_name="Vu Van Quang", email="sv018901@example.com", tuition_amount=3_600_000.0),
        dict(student_id="SV019012", full_name="Tran Thi Rong", email="sv019012@example.com", tuition_amount=2_100_000.0),
        dict(student_id="SV020123", full_name="Nguyen Van Son", email="sv020123@example.com", tuition_amount=3_800_000.0),
        dict(student_id="SV021234", full_name="Le Thi Thao", email="sv021234@example.com", tuition_amount=1_600_000.0),
        dict(student_id="SV022345", full_name="Pham Van Uyen", email="sv022345@example.com", tuition_amount=2_500_000.0),
        dict(student_id="SV023456", full_name="Hoang Thi Van", email="sv023456@example.com", tuition_amount=3_200_000.0),
        dict(student_id="SV024567", full_name="Do Van Xuan", email="sv024567@example.com", tuition_amount=4_100_000.0),
        dict(student_id="SV025678", full_name="Bui Thi Yen", email="sv025678@example.com", tuition_amount=1_800_000.0),
        dict(student_id="SV026789", full_name="Vu Van Anh", email="sv026789@example.com", tuition_amount=2_700_000.0),
        dict(student_id="SV027890", full_name="Tran Thi Binh", email="sv027890@example.com", tuition_amount=3_400_000.0),
        dict(student_id="SV028901", full_name="Nguyen Van Cuong", email="sv028901@example.com", tuition_amount=2_300_000.0),
        dict(student_id="SV029012", full_name="Le Thi Dung", email="sv029012@example.com", tuition_amount=1_400_000.0),
        dict(student_id="SV030123", full_name="Pham Van Em", email="sv030123@example.com", tuition_amount=3_700_000.0),
        dict(student_id="SV031234", full_name="Hoang Thi Phuong", email="sv031234@example.com", tuition_amount=2_800_000.0),
        dict(student_id="SV032345", full_name="Do Van Giang", email="sv032345@example.com", tuition_amount=4_300_000.0),
        dict(student_id="SV033456", full_name="Bui Thi Hoa", email="sv033456@example.com", tuition_amount=1_900_000.0),
        dict(student_id="SV034567", full_name="Vu Van Hung", email="sv034567@example.com", tuition_amount=2_600_000.0),
        dict(student_id="SV035678", full_name="Tran Thi Lan", email="sv035678@example.com", tuition_amount=3_100_000.0),
        dict(student_id="SV036789", full_name="Nguyen Van Minh", email="sv036789@example.com", tuition_amount=2_400_000.0),
        dict(student_id="SV037890", full_name="Le Thi Nga", email="sv037890@example.com", tuition_amount=1_700_000.0),
        dict(student_id="SV038901", full_name="Pham Van Oanh", email="sv038901@example.com", tuition_amount=3_500_000.0),
        dict(student_id="SV039012", full_name="Hoang Thi Phuong", email="sv039012@example.com", tuition_amount=2_200_000.0),
        dict(student_id="SV040123", full_name="Do Van Quang", email="sv040123@example.com", tuition_amount=4_000_000.0),
        dict(student_id="SV041234", full_name="Bui Thi Rong", email="sv041234@example.com", tuition_amount=1_500_000.0),
        dict(student_id="SV042345", full_name="Vu Van Son", email="sv042345@example.com", tuition_amount=2_900_000.0),
        dict(student_id="SV043456", full_name="Tran Thi Thao", email="sv043456@example.com", tuition_amount=3_600_000.0),
        dict(student_id="SV044567", full_name="Nguyen Van Uyen", email="sv044567@example.com", tuition_amount=2_100_000.0),
        dict(student_id="SV045678", full_name="Le Thi Van", email="sv045678@example.com", tuition_amount=1_800_000.0),
        dict(student_id="SV046789", full_name="Pham Van Xuan", email="sv046789@example.com", tuition_amount=3_300_000.0),
        dict(student_id="SV047890", full_name="Hoang Thi Yen", email="sv047890@example.com", tuition_amount=2_700_000.0),
        dict(student_id="SV048901", full_name="Do Van Anh", email="sv048901@example.com", tuition_amount=4_200_000.0),
        dict(student_id="SV049012", full_name="Bui Thi Binh", email="sv049012@example.com", tuition_amount=1_600_000.0),
        dict(student_id="SV050123", full_name="Vu Van Cuong", email="sv050123@example.com", tuition_amount=2_500_000.0),
    ]
    for it in items:
        existed = db.query(Student).filter(Student.student_id == it["student_id"]).first()
        if existed is None:
            db.add(Student(**it))
    db.commit()

def run(db: Session) -> None:
    upsert_demo_user(db)
    upsert_demo_students(db)