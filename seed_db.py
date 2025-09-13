
import sqlite3
from passlib.context import CryptContext
import datetime

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_pw(pw):
    return pwd_context.hash(pw)

conn = sqlite3.connect('hospital.db')
cursor = conn.cursor()

# Check if users already exist
cursor.execute('SELECT COUNT(*) FROM users')
if cursor.fetchone()[0] == 0:
    # Insert users (one for each role)
    users = [
        (1, 'admin', hash_pw('admin123'), 'Administrator'),
        (2, 'doctor1', hash_pw('doc123'), 'Doctor'),
        (3, 'nurse1', hash_pw('nurse123'), 'Nurse'),
        (4, 'patient1', hash_pw('patient123'), 'Patient'),
    ]
    cursor.executemany('INSERT INTO users (id, username, password_hash, role) VALUES (?, ?, ?, ?)', users)

# Insert records for patient1 if not present
cursor.execute('SELECT COUNT(*) FROM records')
if cursor.fetchone()[0] == 0:
    now = datetime.datetime.now(datetime.UTC)
    records = [
        (1, 4, 'Initial checkup: healthy', now),
        (2, 4, 'Follow-up: mild fever', now),
    ]
    cursor.executemany('INSERT INTO records (id, patient_id, data, created_at) VALUES (?, ?, ?, ?)', records)

# Insert audit logs if not present
cursor.execute('SELECT COUNT(*) FROM audit_logs')
if cursor.fetchone()[0] == 0:
    now = datetime.datetime.now(datetime.UTC)
    logs = [
        (1, 1, 'created user doctor1', now),
        (2, 2, 'viewed records for patient 4', now),
        (3, 3, 'updated status for patient 4', now),
    ]
    cursor.executemany('INSERT INTO audit_logs (id, user_id, action, timestamp) VALUES (?, ?, ?, ?)', logs)

conn.commit()
conn.close()
print('Database seeded with mock data.')
