import sqlite3

conn = sqlite3.connect('hospital.db')
cursor = conn.cursor()

for table in ['users', 'records', 'audit_logs']:
    print(f'--- {table} ---')
    try:
        for row in cursor.execute(f'SELECT * FROM {table}'):
            print(row)
    except Exception as e:
        print(f'Error reading {table}:', e)
conn.close()