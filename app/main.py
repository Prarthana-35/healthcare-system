from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app import auth, rbac, crud, audit
from app.database import SessionLocal
from app.database import get_db
from app.schemas import UserCreate, UserOut, RecordOut, StatusUpdate, PrescriptionCreate

app = FastAPI()

# CORS setup (for demo, allow all origins)
app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

# Auth router
app.include_router(auth.router)

# Dependency to get DB session
def get_db():
	db = SessionLocal()
	try:
		yield db
	finally:
		db.close()

# 1. View Medical Records
@app.get("/records/{patient_id}", response_model=RecordOut)
async def view_records(patient_id: int, user=Depends(rbac.get_current_user), db: Session = Depends(get_db)):
	# RBAC: Patients can only view their own records
	if user["role"] == "Patient" and int(user["sub"]) != patient_id:
		raise HTTPException(status_code=403, detail="Access denied")
	if user["role"] not in ["Patient", "Nurse", "Doctor"]:
		raise HTTPException(status_code=403, detail="Permission denied")
	records = crud.get_records(db, patient_id)
	audit.audit_log(db, int(user["sub"]), f"viewed records for patient {patient_id}")
	return {"patient_id": patient_id, "records": [r.data for r in records]}

# 2. Update Patient Status
@app.patch("/records/{patient_id}/status", status_code=204)
async def update_status(patient_id: int, status: StatusUpdate, user=Depends(rbac.get_current_user), db: Session = Depends(get_db)):
	if user["role"] not in ["Nurse", "Doctor"]:
		raise HTTPException(status_code=403, detail="Permission denied")
	crud.update_status(db, patient_id, status.status)
	audit.audit_log(db, int(user["sub"]), f"updated status for patient {patient_id}")
	return

# 3. Prescribe Medication
@app.post("/records/{patient_id}/prescriptions", status_code=201)
async def prescribe_medication(patient_id: int, prescription: PrescriptionCreate, user=Depends(rbac.get_current_user), db: Session = Depends(get_db)):
	if user["role"] != "Doctor":
		raise HTTPException(status_code=403, detail="Only doctors can prescribe medication")
	crud.prescribe_medication(db, patient_id, prescription.medication, prescription.dosage)
	audit.audit_log(db, int(user["sub"]), f"prescribed {prescription.medication} to patient {patient_id}")
	return {"message": "Prescription added"}

# 4. Manage User Accounts
@app.post("/users", response_model=UserOut, status_code=201)
async def create_user(user: UserCreate, user_jwt=Depends(rbac.get_current_user), db: Session = Depends(get_db)):
	if user_jwt["role"] != "Administrator":
		raise HTTPException(status_code=403, detail="Only administrators can create users")
	new_user = crud.create_user(db, user)
	audit.audit_log(db, int(user_jwt["sub"]), f"created user {user.username} with role {user.role}")
	return new_user

# 5. Emergency Access (role escalation)
@app.post("/emergency/escalate", status_code=200)
async def emergency_escalate(user=Depends(rbac.get_current_user), db: Session = Depends(get_db)):
	if user["role"] != "Doctor":
		raise HTTPException(status_code=403, detail="Only doctors can escalate")
	audit.audit_log(db, int(user["sub"]), "emergency role escalation requested")
	return {"message": "Emergency access granted and logged"}
