from ultralytics import YOLO
model = YOLO('yolov8n.pt')  # auto-downloads pretrained weights
results = model('./bus.jpg')
results[0].show()
