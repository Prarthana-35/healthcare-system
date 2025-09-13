from pydantic import BaseModel
from typing import List, Optional

class UserCreate(BaseModel):
    username: str
    password: str
    role: str

class UserOut(BaseModel):
    id: int
    username: str
    role: str
    class Config:
        from_attributes = True

class RecordOut(BaseModel):
    patient_id: int
    records: list

class StatusUpdate(BaseModel):
    status: str

class PrescriptionCreate(BaseModel):
    medication: str
    dosage: str

class TokenOut(BaseModel):
    access_token: str
    expires_in: int
