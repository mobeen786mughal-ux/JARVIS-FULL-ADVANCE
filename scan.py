# face_scan.py
import cv2

def scan_face():
    print("Face Scan ho raha hai...")
    cap = cv2.VideoCapture(0)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    ret, frame = cap.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    cap.release()
    if len(faces) > 0:
        return "Sir Detected ✅"
    else:
        return "Unknown Person ⚠️"
