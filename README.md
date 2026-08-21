# 🫆 Fingerprint Detection Model — YOLO

Object-detection project that finds **fingerprints in videos** using [Ultralytics YOLO](https://docs.ultralytics.com/) (YOLOv8 / YOLO11), with separate pipelines for **CPU** and **GPU (CUDA)** machines.

---

## 📂 Project Structure

```
yolo/
├── 📁 SOURCES/                  # 🎥 Input videos (not tracked by git)
│   ├── Inside_Video.mp4
│   └── Outside_Video.mp4
├── 📁 OUTPUTS/                  # 📤 Annotated result videos (not tracked by git)
├── 📁 scripts/
│   ├── 📁 cpu/                  # 🖥️ Runs fine on CPU
│   │   ├── main.py              #    Quick single-image test (yolov8n + bus.jpg)
│   │   ├── demo.py              #    Live webcam detection (yolov8x)
│   │   ├── mobile_cv.py         #    Phone IP-camera stream detection (yolov8x)
│   │   └── yolo_video_detect.py #    Video tracking w/ BoT-SORT (yolov8x)
│   ├── 📁 gpu/                  # ⚡ Requires NVIDIA GPU (CUDA)
│   │   ├── yolo_video_detect-gpu.py  # Inside video → YOLO11x, streaming pipeline
│   │   └── yolo_eleven_test.py       # Outside video → YOLO11x, streaming pipeline
│   └── 📁 setup/                # 🛠️ Helpers
│       └── checker.py           #    Print a video's resolution & FPS
├── 📁 train_model/              # 🏋️ Training
│   └── train_fingerprints.py    #    Fine-tune yolov8n on the fingerprint dataset
├── 🖼️ bus.jpg                   # Test image for main.py
├── 📄 requirements.txt
└── 📄 README.md
```

> ℹ️ Model weights (`*.pt`) and videos (`*.mp4`) are **git-ignored** — Ultralytics auto-downloads weights on first run.

---

## 🧠 Models Used

| Model | File | Size | Speed | Notes |
|-------|------|------|-------|-------|
| 🪶 YOLOv8-nano | `yolov8n.pt` | ~6 MB | ⚡ Fast | CPU-friendly, used for tests & training |
| 🦾 YOLOv8-xlarge | `yolov8x.pt` | ~130 MB | 🐢 Slow | Most accurate v8, used in CPU video/webcam scripts |
| 🚀 YOLO11-xlarge | `yolo11x.pt` | ~110 MB | 🔥 GPU-only | Best accuracy, used in all GPU scripts |

---

## ⚙️ Setup

### 1️⃣ Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

### 2️⃣ Install PyTorch (pick ONE)

```powershell
# 🖥️ CPU only
pip install torch torchvision

# ⚡ NVIDIA GPU (CUDA 12.1)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### 3️⃣ Install the rest

```powershell
pip install -r requirements.txt
```

### 4️⃣ Verify CUDA is visible (GPU users)

```powershell
python -c "import torch; print(torch.cuda.is_available())"
```

---

## ▶️ Usage

> ⚠️ **Run all commands from the project root** (`yolo/`) — scripts use relative paths like `SOURCES/...` and `OUTPUTS/...`.
> Press **`q`** in any preview window to quit.

### 🖥️ CPU Scripts

| Script | What it does | Command |
|--------|--------------|---------|
| 🧪 Single-image test | Runs yolov8n on `bus.jpg`, shows result window | `python scripts/cpu/main.py` |
| 📹 Webcam live demo | Real-time detection from webcam (index `1`) | `python scripts/cpu/demo.py` |
| 📱 Phone camera stream | Detects on phone's IP Webcam stream | `python scripts/cpu/mobile_cv.py` |
| 🎬 Video tracking (inside) | Tracks objects in `SOURCES/Inside_Video.mp4` with BoT-SORT → saves to `OUTPUTS/inside_video_output_cpu.mp4` | `python scripts/cpu/yolo_video_detect.py` |

### ⚡ GPU Scripts (NVIDIA CUDA required)

| Script | What it does | Command |
|--------|--------------|---------|
| 🎬 Inside video detection | YOLO11x streaming pipeline → `OUTPUTS/inside_video_output_gpu.mp4` | `python scripts/gpu/yolo_video_detect-gpu.py` |
| 🎬 Outside video detection | YOLO11x streaming pipeline → `OUTPUTS/outside_video_output_gpu.mp4` | `python scripts/gpu/yolo_eleven_test.py` |

Both GPU scripts:
- Force `device=0` (`cuda:0`) 🔒
- Use `stream=True` generator mode to avoid RAM overflow 💧
- Encode output with H.264 (`avc1`) for universal compatibility 🎞️

### 🛠️ Setup / Utility Scripts

| Script | What it does | Command |
|--------|--------------|---------|
| 🔍 Video checker | Prints resolution & FPS of a video | `python scripts/setup/checker.py SOURCES/Outside_Video.mp4` |
| 🏋️ Train fingerprints | Fine-tunes yolov8n on `fingerprint_data/data.yaml` (50 epochs) | `python train_model/train_fingerprints.py` |

---

## 🎥 Adding Your Own Videos

1. Drop the input video into **`SOURCES/`** 📥
2. Open the script you want and change the two lines at the top:

```python
INPUT_VIDEO = 'SOURCES/Your_Video.mp4'
OUTPUT_VIDEO = 'OUTPUTS/your_result.mp4'
```

3. Run it ✅ — annotated output lands in **`OUTPUTS/`** 📤

---

## 🏋️ Training Notes

`train_model/train_fingerprints.py` expects a dataset at `fingerprint_data/data.yaml` (YOLO format). After training, weights are saved under `runs/detect/train/weights/best.pt` (git-ignored). To test the trained model:

```python
from ultralytics import YOLO
model = YOLO('runs/detect/train/weights/best.pt')
results = model('test_fingerprint.jpg')
results[0].show()
```

---

## 📌 Quick Reference

| Task | Command |
|------|---------|
| Activate venv | `.\.venv\Scripts\activate` |
| Install deps | `pip install -r requirements.txt` |
| Check CUDA | `python -c "import torch; print(torch.cuda.is_available())"` |
| Run CPU video job | `python scripts/cpu/yolo_video_detect.py` |
| Run GPU video job | `python scripts/gpu/yolo_eleven_test.py` |
| Inspect a video | `python scripts/setup/checker.py <video>` |
