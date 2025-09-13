from app.crud import log_action
from sqlalchemy.orm import Session

def audit_log(db: Session, user_id: int, action: str):
    log_action(db, user_id, action)
