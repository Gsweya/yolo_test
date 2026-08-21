import sys
import cv2

path = sys.argv[1] if len(sys.argv) > 1 else 'SOURCES/Inside_Video.mp4'
cap = cv2.VideoCapture(path)
print(int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
print(cap.get(cv2.CAP_PROP_FPS))