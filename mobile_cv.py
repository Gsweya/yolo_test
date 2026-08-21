import cv2
from ultralytics import YOLO

model = YOLO('yolov8x.pt')
url = 'http://192.168.1.200:8080/video'  # phone's IP Webcam stream

cap = cv2.VideoCapture(url)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    results = model(frame)
    annotated = results[0].plot()
    cv2.imshow('Fingerprint Detection', annotated)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()