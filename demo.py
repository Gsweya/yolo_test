import cv2
from ultralytics import YOLO


model = YOLO('yolov8n.pt')  # or yolov8n.pt to test first
cap = cv2.VideoCapture(1)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    results = model(frame)
    cv2.imshow('Detection', results[0].plot())
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()