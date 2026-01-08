# add_student.py
import sqlite3, os, qrcode
USE_ENCRYPTION = False   # set True if you want encrypted QR and secret.key exists
SECRET_KEY_FILE = "secret.key"
DB = "attendance.db"
QRCODE_DIR = "qrcodes"

fernet = None
if USE_ENCRYPTION:
    from cryptography.fernet import Fernet
    if not os.path.exists(SECRET_KEY_FILE):
        raise SystemExit("secret.key not found. Set USE_ENCRYPTION=False or create the key.")
    key = open(SECRET_KEY_FILE, "rb").read()
    fernet = Fernet(key)

os.makedirs(QRCODE_DIR, exist_ok=True)

def add_student(student_id, name):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO students(student_id,name) VALUES (?, ?)", (student_id, name))
    conn.commit()
    conn.close()
    payload = student_id
    if USE_ENCRYPTION:
        payload = fernet.encrypt(student_id.encode()).decode()
    img = qrcode.make(payload)
    path = os.path.join(QRCODE_DIR, f"{student_id}.png")
    img.save(path)
    print("Added student and saved QR:", path)

if __name__ == "__main__":
    sid = input("Enter student id (e.g. 1001): ").strip()
    name = input("Enter student name: ").strip()
    add_student(sid, name)
