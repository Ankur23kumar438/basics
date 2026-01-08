# db_init.py
import sqlite3

DB = "attendance.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS students (
        student_id TEXT PRIMARY KEY,
        name TEXT NOT NULL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        FOREIGN KEY(student_id) REFERENCES students(student_id),
        UNIQUE(student_id, date)
    )
    """)

    conn.commit()
    conn.close()
    print("Database initialized:", DB)

if __name__ == "__main__":
    init_db()
