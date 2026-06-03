# Node1 RTX Workstation Notes

Node1 is the current AI orchestration and inference node.

## Role

- Receive Node2 camera stream over LAN.
- Decode RTP/JPEG through GStreamer/OpenCV.
- Preprocess frames for YOLOv8n.
- Run ONNX Runtime inference.
- Record benchmark JSON artifacts.
- Provide visual preview when needed.

## Current runtime state

```text
NumPy: 1.26.4
OpenCV: 4.6.0
GStreamer: YES (1.24.1)
ONNX Runtime: 1.26.0
Providers observed: AzureExecutionProvider, CPUExecutionProvider
```

## Important fix: OpenCV and NumPy

Installing `ultralytics` pulled in pip `opencv-python` and NumPy 2.4.6. The pip OpenCV wheel did not include GStreamer support. After uninstalling pip OpenCV and forcing NumPy back to 1.26.4, Python used Ubuntu OpenCV 4.6.0 with GStreamer enabled.

```bash
source .venv/bin/activate
python -m pip uninstall -y opencv-python opencv-contrib-python opencv-python-headless
python -m pip install --force-reinstall "numpy==1.26.4"
```

## Synthetic CPU benchmark result

| Metric | Value |
|---|---:|
| Mean latency | 10.41 ms |
| P50 latency | 10.39 ms |
| P95 latency | 10.52 ms |
| P99 latency | 10.66 ms |
| Throughput | 96.02 qps |

## Camera-stream benchmark result

| Stage | Mean | P99 | Throughput |
|---|---:|---:|---:|
| Total Run 1 | 66.40 ms | 68.96 ms | 15.06 FPS |
| Total Run 2 | 66.38 ms | 68.71 ms | 15.07 FPS |
| Inference Run 1 | 11.23 ms | 12.04 ms | 89.01 qps |
| Inference Run 2 | 11.25 ms | 11.84 ms | 88.93 qps |

## CUDA status

ONNX Runtime CUDA is not active yet. Do not use `--provider cuda` until `CUDAExecutionProvider` appears in ONNX Runtime providers.
