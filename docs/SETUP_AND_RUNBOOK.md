# Setup and Runbook

## Node1 setup

```bash
cd ~/dev/12.mlperf_style_inference_lab
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Install Ubuntu OpenCV and GStreamer plugins:

```bash
sudo apt install -y python3-opencv gstreamer1.0-tools   gstreamer1.0-plugins-base gstreamer1.0-plugins-good   gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly gstreamer1.0-libav
```

## Validate runtime

```bash
source .venv/bin/activate
python - << 'PY'
import numpy, cv2, onnxruntime as ort
print('NumPy:', numpy.__version__)
print('OpenCV:', cv2.__version__)
for line in cv2.getBuildInformation().splitlines():
    if 'GStreamer' in line:
        print(line)
print('ORT providers:', ort.get_available_providers())
PY
```

## Run synthetic benchmark

```bash
PYTHONPATH=. python src/runners/run_onnxruntime.py   --model models/onnx/yolov8n.onnx   --input-name images   --shape 1,3,640,640   --provider cpu   --warmup 20   --runs 200   --scenario singlestream   --out results/node1/yolov8n_onnxruntime_cpu_singlestream.json
```

## Start Node2 camera sender

```bash
cd ~/dev/ai-system/11.node2_cam
./node2_sender_mjpeg_480p30.sh
```

## Run visual preview

```bash
PYTHONPATH=. python src/runners/view_camera_stream.py
```

## Run camera benchmark

```bash
PYTHONPATH=. python src/runners/run_camera_stream.py   --model models/onnx/yolov8n.onnx   --provider cpu   --frames 300   --out results/node1/yolov8n_camera_stream_cpu_run3.json
```
