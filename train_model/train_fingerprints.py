from ultralytics import YOLO

model = YOLO('yolov8n.pt')  # pretrained
model.train(data='fingerprint_data/data.yaml', epochs=50, imgsz=640)

"""

model = YOLO('runs/detect/train/weights/best.pt')
results = model('test_fingerprint.jpg')
results[0].show()

"""