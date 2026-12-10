# hand_control.py - Ungli se PC control
import cv2
import mediapipe as mp
import pyautogui

def start_hand_control():
    print("Hand Control ON - Ungli se chalao")
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands()
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret: break
        cv2.imshow("JARVIS Hand Control", frame)
        if cv2.waitKey(1) == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()
