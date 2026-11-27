from ultralytics import YOLO
import cv2
import time
import os
import requests

MODEL_PATH = "yolov8s.pt"
DETECTION_INTERVAL = 1.0
SPEAK_COOLDOWN = 3

API_STATUS = "http://localhost:5050/control?action=status"
RESET_ANNOUNCE = "http://localhost:5050/control?action=reset_announce"

def speak(text):
    print("🔊", text)
    os.system(f'say "{text}"')

model = YOLO(MODEL_PATH)

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Cannot open camera")
    exit()

print("🎥 Detection Started")

last_detection_time = 0
last_speak_time = 0
previous_objects = set()

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        height, width, _ = frame.shape
        current_time = time.time()

        # Get silent/query status
        try:
            status = requests.get(API_STATUS).json()
            silent_mode = status.get("silent", False)
            announce_once = status.get("announce", False)
        except:
            silent_mode = False
            announce_once = False

        if current_time - last_detection_time >= DETECTION_INTERVAL:
            last_detection_time = current_time

            results = model(frame, verbose=False)
            detected = set()

            for r in results:
                if hasattr(r, 'boxes') and len(r.boxes) > 0:
                    for box in r.boxes:
                        cls_id = int(box.cls[0])
                        obj_name = model.names[cls_id]

                        x1, y1, x2, y2 = box.xyxy[0].tolist()

                        # Distance estimation
                        box_area = (x2 - x1) * (y2 - y1)
                        frame_area = height * width
                        ratio = box_area / frame_area

                        if ratio > 0.25:
                            distance = "very close"
                        elif ratio > 0.10:
                            distance = "near"
                        else:
                            distance = "far"

                        # Left / Right
                        center_x = (x1 + x2) / 2
                        if center_x < width / 3:
                            horizontal = "on your left"
                        elif center_x > 2 * width / 3:
                            horizontal = "on your right"
                        else:
                            horizontal = "in front"

                        # Up / Down
                        center_y = (y1 + y2) / 2
                        if center_y < height / 3:
                            vertical = "above"
                        elif center_y > 2 * height / 3:
                            vertical = "below"
                        else:
                            vertical = "at eye level"

                        description = f"{obj_name} {distance} {horizontal} {vertical}"
                        detected.add(description)

            # ---------------- SPEAK LOGIC ----------------

            # QUERY MODE (Silent + What is in front)
            if announce_once:
                if detected:
                    for obj in detected:
                        speak(obj)
                else:
                    speak("Nothing detected in front")

                # Clear memory to avoid old objects repeating
                previous_objects = set()

                # Reset announce flag
                requests.get(RESET_ANNOUNCE)

            # NORMAL NAVIGATION MODE
            elif not silent_mode:
                if detected != previous_objects:
                    if time.time() - last_speak_time > SPEAK_COOLDOWN:
                        for obj in detected:
                            speak(obj)
                        last_speak_time = time.time()

            previous_objects = detected

            # Show detection window
            if len(results) > 0:
                cv2.imshow("Detection", results[0].plot())
            else:
                cv2.imshow("Detection", frame)

        else:
            cv2.imshow("Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
    print("🛑 Camera closed safely.")