from fastapi import APIRouter, HTTPException, Depends, Body
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.database import SessionLocal  
from app.models import User
from app.schemas import UserCreate  # or define a UserLogin schema
from pydantic import BaseModel
from app.database import get_db
import jwt, datetime
import os

from dotenv import load_dotenv
load_dotenv()

# Load SECRET_KEY from environment variable for production, fallback to default for development
SECRET_KEY = os.environ.get("SECRET_KEY")
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
router = APIRouter()

# Utility to verify password

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

class UserLogin(BaseModel):
    username: str
    password: str

# Login endpoint
@router.post("/auth/login")
def login(data: UserLogin = Body(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "permissions": ["view_records", "update_status", "prescribe_medication", "manage_users"] if user.role == "Administrator" else [],
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "expires_in": 3600}
