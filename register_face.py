import cv2
import os
import pickle
import pandas as pd

# === Paths ===
STUDENTS_FILE = "students.csv"
FACE_DIR = "faces"
MODEL_FILE = "face_model.yml"
LABELS_FILE = "face_labels.pkl"

# === Load student list ===
students = pd.read_csv(STUDENTS_FILE)
student_id = input("Enter student ID (same as QR code): ")

# ✅ Check if student exists in CSV
if int(student_id) not in students['student_id'].values:
    print("❌ This student ID does not exist in students.csv!")
    exit()

# === Create folder for this student ===
folder = os.path.join(FACE_DIR, str(student_id))
os.makedirs(folder, exist_ok=True)

# === Load model (if available) ===
recognizer = None
if os.path.exists(MODEL_FILE) and os.path.exists(LABELS_FILE):
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(MODEL_FILE)
    with open(LABELS_FILE, "rb") as f:
        label_map = pickle.load(f)
    reverse_label_map = {v: k for k, v in label_map.items()}
else:
    print("⚠️ No trained model found. Skipping duplicate face detection.")

# === Face detection ===
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
cam = cv2.VideoCapture(0)

print("📸 Capturing faces... Press 'q' to stop.")
count = 0

while True:
    ret, frame = cam.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face_gray = gray[y:y+h, x:x+w]
        face_resized = cv2.resize(face_gray, (200, 200))  # match training size

        # === Duplicate face detection ===
        if recognizer is not None:
            label_id, confidence = recognizer.predict(face_resized)
            if confidence < 60:  # high confidence = face already known
                known_id = reverse_label_map[label_id]
                print(f"⚠️ This face already looks like student {known_id}. Registration stopped.")
                cam.release()
                cv2.destroyAllWindows()
                exit()

        count += 1
        cv2.imwrite(f"{folder}/{count}.jpg", face_resized)
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

    cv2.imshow("Register Face", frame)
    if cv2.waitKey(1) & 0xFF == ord('q') or count >= 20:
        break

cam.release()
cv2.destroyAllWindows()

print(f"✅ Saved {count} face images for student {student_id}")
