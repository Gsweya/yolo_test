import cv2
from ultralytics import YOLO



INPUT_VIDEO = 'SOURCES/Outside_Video.mp4'
OUTPUT_VIDEO = 'OUTPUTS/outside_video_output_gpu.mp4'

# 1. Load the model and explicitly move it to NVIDIA GPU (device=0)
model = YOLO('yolo11x.pt').to('cuda:0')

cap = cv2.VideoCapture(INPUT_VIDEO)

fps = cap.get(cv2.CAP_PROP_FPS)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# 2. Use 'avc1' (H.264) for better performance and universal compatibility
fourcc = cv2.VideoWriter_fourcc(*'avc1')
out = cv2.VideoWriter(OUTPUT_VIDEO, fourcc, fps, (width, height))

# 3. Use streaming generator mode (stream=True) to process video frames efficiently
# This prevents RAM memory overflow and optimizes the CUDA pipeline
results_generator = model.predict(source=INPUT_VIDEO, imgsz=640, device=0, stream=True)

for result in results_generator:
    # Extract the pre-annotated frame directly from the GPU results pipeline
    annotated = result.plot()

    out.write(annotated)
    cv2.imshow('YOLO Detection', annotated)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
out.release()
cv2.destroyAllWindows()
