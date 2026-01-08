import cv2
import sqlite3
import pickle
from datetime import datetime
from cryptography.fernet import Fernet

# === File paths ===
MODEL_FILE = "face_model.yml"
LABELS_FILE = "face_labels.pkl"
DB = "attendance.db"
SECRET_KEY_FILE = "secret.key"

# === Initialize recognizer ===
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(MODEL_FILE)

# === Load label map ===
with open(LABELS_FILE, "rb") as f:
    label_map = pickle.load(f)
reverse_label_map = {v: k for k, v in label_map.items()}

# === Load secret key for QR decryption ===
with open(SECRET_KEY_FILE, "rb") as f:
    key = f.read()
fernet = Fernet(key)

# === Connect to database ===
def mark_attendance(student_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    # Check if already marked today
    c.execute("SELECT * FROM attendance WHERE student_id=? AND date=?", (student_id, date))
    existing = c.fetchone()

    if existing:
        print(f"⚠️ Attendance already marked today for {student_id}")
    else:
        c.execute("INSERT INTO attendance (student_id, date, time) VALUES (?, ?, ?)", (student_id, date, time))
        conn.commit()
        print(f"✅ Attendance marked for {student_id} at {time}")

    conn.close()

# === Initialize camera and detectors ===
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
qr_detector = cv2.QRCodeDetector()
cap = cv2.VideoCapture(0)

print("🎥 Starting camera... Show QR code to the camera first, then your face.")

qr_verified_student_id = None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Step 1: Detect QR code
    data, bbox, _ = qr_detector.detectAndDecode(frame)
    if data:
        try:
            student_id = fernet.decrypt(data.encode()).decode()
            qr_verified_student_id = student_id
            cv2.putText(frame, f"QR Detected: {student_id}", (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        except:
            cv2.putText(frame, "Invalid QR!", (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    # Step 2: If QR verified, detect face
    if qr_verified_student_id:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in faces:
            roi = gray[y:y+h, x:x+w]
            id_, conf = recognizer.predict(roi)
            name = reverse_label_map.get(id_)

            if conf < 70 and name == qr_verified_student_id:
                cv2.putText(frame, f"{name} Verified", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                mark_attendance(name)
                qr_verified_student_id = None
            else:
                cv2.putText(frame, "Face not matching!", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

    cv2.imshow("QR + Face Attendance", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
