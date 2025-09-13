# Healthcare System API (FastAPI)

## Features
- Role-based authentication (JWT, OAuth2)
- Endpoints for medical records, status updates, prescriptions, user management
- HIPAA compliance: audit logging, password hashing, TLS-ready
- Emergency access logic

## How to Run
1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Start server:
   ```
   uvicorn app.main:app --reload
   ```
3. Test endpoints in Postman (see below for details)

## Folder Structure
- `app/` - Source code
- `requirements.txt` - Dependencies
- `README.md` - Project info

## API Endpoints
- POST /auth/login
- GET /records/{patient_id}
- PATCH /records/{patient_id}/status
- POST /records/{patient_id}/prescriptions
- POST /users

## Security
- All endpoints require JWT
- Audit logs for sensitive actions
- Emergency access for doctors
