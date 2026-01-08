# train_face.py
import cv2
import os
import numpy as np
import pickle

FACES_DIR = "faces"
MODEL_FILE = "face_model.yml"
LABELS_FILE = "face_labels.pkl"

def train_faces():
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    faces = []
    labels = []
    label_map = {}  # student_id -> label number
    current_label = 0

    for student_id in os.listdir(FACES_DIR):
        student_path = os.path.join(FACES_DIR, student_id)
        if not os.path.isdir(student_path):
            continue

        print(f"Processing {student_id}...")
        if student_id not in label_map:
            label_map[student_id] = current_label
            current_label += 1

        for file in os.listdir(student_path):
            img_path = os.path.join(student_path, file)
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue
            faces.append(img)
            labels.append(label_map[student_id])

    recognizer.train(faces, np.array(labels))
    recognizer.save(MODEL_FILE)

    with open(LABELS_FILE, "wb") as f:
        pickle.dump(label_map, f)

    print("Training complete. Model saved to", MODEL_FILE)
    print("Labels saved to", LABELS_FILE)

if __name__ == "__main__":
    train_faces()
