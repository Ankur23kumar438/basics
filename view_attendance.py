import sqlite3

conn = sqlite3.connect("attendance.db")
c = conn.cursor()

# Fetch all attendance records
c.execute("SELECT * FROM attendance")
rows = c.fetchall()

print("📋 Attendance Records:")
for row in rows:
    print(row)

conn.close()
