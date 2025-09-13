from sqlalchemy.orm import Session
from app.models import User, Record, Permission, AuditLog
from app.schemas import UserCreate
from app.auth import get_password_hash

def create_user(db: Session, user: UserCreate):
    db_user = User(username=user.username, password_hash=get_password_hash(user.password), role=user.role)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_records(db: Session, patient_id: int):
    return db.query(Record).filter(Record.patient_id == patient_id).all()

def update_status(db: Session, patient_id: int, status: str):
    record = db.query(Record).filter(Record.patient_id == patient_id).first()
    if record:
        record.data = status
        db.commit()
    return record

def prescribe_medication(db: Session, patient_id: int, medication: str, dosage: str):
    record = db.query(Record).filter(Record.patient_id == patient_id).first()
    if record:
        record.data += f"; Prescribed: {medication} {dosage}"
        db.commit()
    return record

def log_action(db: Session, user_id: int, action: str):
    log = AuditLog(user_id=user_id, action=action)
    db.add(log)
    db.commit()
