#!/usr/bin/env bash
set -euo pipefail

echo "[INFO] Installing Node1 RTX benchmark dependencies"

sudo apt update
sudo apt install -y \
  git \
  wget \
  curl \
  jq \
  build-essential \
  gstreamer1.0-tools \
  gstreamer1.0-plugins-base \
  gstreamer1.0-plugins-good \
  gstreamer1.0-plugins-bad \
  gstreamer1.0-plugins-ugly \
  gstreamer1.0-libav

if [ ! -d ".venv" ]; then
    python3 -m venv --system-site-packages .venv
fi

source .venv/bin/activate

python -m pip install --upgrade pip

python -m pip install \
  numpy \
  pandas \
  matplotlib \
  tabulate \
  pyyaml \
  psutil \
  onnx \
  onnxruntime \
  onnxruntime-gpu \
  pillow \
  tqdm

echo "[INFO] Checking Python packages"
python - << 'PY'
import cv2, numpy, pandas, onnxruntime
print("OpenCV:", cv2.__version__)
print("ONNX Runtime:", onnxruntime.__version__)
print("Available providers:", onnxruntime.get_available_providers())
PY

echo "[INFO] Checking NVIDIA GPU"
nvidia-smi || true

echo "[INFO] Node1 install complete"
