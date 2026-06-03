#!/usr/bin/env bash
set -euo pipefail

source .venv/bin/activate

echo "[INFO] Installing Ultralytics only for model export..."
python -m pip install ultralytics

python - << 'PY'
from ultralytics import YOLO

model = YOLO("yolov8n.pt")
model.export(format="onnx", imgsz=640, opset=12, simplify=True)
PY

mkdir -p models/onnx
mv -f yolov8n.onnx models/onnx/yolov8n.onnx

echo "[INFO] Cleaning runtime OpenCV/NumPy compatibility..."
python -m pip uninstall -y opencv-python opencv-contrib-python opencv-python-headless || true
python -m pip install --force-reinstall "numpy==1.26.4"

echo "[INFO] YOLOv8n ONNX saved to models/onnx/yolov8n.onnx"

python - << 'PY'
import numpy
import cv2
print("NumPy:", numpy.__version__)
print("OpenCV:", cv2.__version__)
for line in cv2.getBuildInformation().splitlines():
    if "GStreamer" in line:
        print(line)
PY
