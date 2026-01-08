# generate_qr.py
import csv
import os
import sqlite3
import qrcode
from cryptography.fernet import Fernet

DB = "attendance.db"
QRCODE_DIR = "qrcodes"
CSV_FILE = "students.csv"
USE_ENCRYPTION = True   # Set False to embed plain student_id
SECRET_KEY_FILE = "secret.key"

def load_or_create_key():
    if not os.path.exists(SECRET_KEY_FILE):
        key = Fernet.generate_key()
        with open(SECRET_KEY_FILE, "wb") as f:
            f.write(key)
        print("Generated new key ->", SECRET_KEY_FILE)
    else:
        key = open(SECRET_KEY_FILE, "rb").read()
    return key

def ensure_qrcode_dir():
    os.makedirs(QRCODE_DIR, exist_ok=True)

def add_student_to_db(student_id, name):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO students(student_id, name) VALUES (?, ?)", (student_id, name))
    conn.commit()
    conn.close()

def create_qr_for_data(data, out_path):
    qr = qrcode.QRCode(version=2, box_size=8, border=4)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(out_path)

def main():
    ensure_qrcode_dir()
    fernet = None
    if USE_ENCRYPTION:
        key = load_or_create_key()
        fernet = Fernet(key)

    with open(CSV_FILE, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            student_id = row['student_id'].strip()
            name = row['name'].strip()
            if USE_ENCRYPTION:
                token = fernet.encrypt(student_id.encode()).decode()
                qr_payload = token
            else:
                qr_payload = student_id

            filename = f"{student_id}.png"
            out_path = os.path.join(QRCODE_DIR, filename)
            create_qr_for_data(qr_payload, out_path)
            add_student_to_db(student_id, name)
            print(f"✅ Created QR for {student_id} -> {out_path}")

    print("\n🎉 All QR codes generated successfully!")

if __name__ == "__main__":
    main()
