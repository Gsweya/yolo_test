import cv2
from ultralytics import YOLO
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"




INPUT_VIDEO = r"SOURCES/Inside_Video.mp4"
OUTPUT_VIDEO = "OUTPUTS/inside_video_output_cpu.mp4"

model = YOLO("yolov8x.pt")

cap = cv2.VideoCapture(INPUT_VIDEO)

if not cap.isOpened():
    raise RuntimeError(f"Could not open {INPUT_VIDEO}")

fps = cap.get(cv2.CAP_PROP_FPS)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

print(f"Input dimensions: {width}x{height}")
print(f"FPS: {fps}")

# The phone records at 1080x1920 -- warn if the source looks different.
if width != 1080 or height != 1920:
    print(f"WARNING: expected 1080x1920, got {width}x{height}")

fourcc = cv2.VideoWriter_fourcc(*"mp4v")

out = cv2.VideoWriter(
    OUTPUT_VIDEO,
    fourcc,
    fps,
    (width, height)
)

if not out.isOpened():
    raise RuntimeError("Could not create output video")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    # NO ROTATION.
    # NO RESIZE.
    # Process the phone frame exactly as recorded.

    results = model.track(
        frame,
        persist=True,
        tracker="botsort.yaml",
        imgsz=960,
        conf=0.30,
        iou=0.50,
        verbose=False
    )

    annotated = results[0].plot(
        conf=True,
        labels=True,
        boxes=True
    )

    out.write(annotated)

    cv2.imshow("YOLO Detection", annotated)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
out.release()
cv2.destroyAllWindows()

print(f"Saved: {OUTPUT_VIDEO}")