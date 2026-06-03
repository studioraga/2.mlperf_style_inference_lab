#!/usr/bin/env bash
set -euo pipefail

echo "[INFO] Installing Node2 Jetson benchmark dependencies"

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
  pillow \
  tqdm

echo "[INFO] Checking Jetson"
uname -a
cat /etc/nv_tegra_release 2>/dev/null || true
tegrastats --help >/dev/null 2>&1 || true
nvpmodel -q || true

echo "[INFO] Checking TensorRT/trtexec"
which trtexec || true
find /usr -name trtexec 2>/dev/null | head || true

echo "[INFO] Node2 install complete"
