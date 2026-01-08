# migrate_face_db.py
import sqlite3

DB = "attendance.db"

conn = sqlite3.connect(DB)
c = conn.cursor()
try:
    c.execute("ALTER TABLE students ADD COLUMN face_label INTEGER")
    print("Added column face_label")
except Exception as e:
    print("Column may already exist or error:", e)
conn.commit()
conn.close()
