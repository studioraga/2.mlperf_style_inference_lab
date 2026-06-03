# MLPerf-Style AI Inference Benchmark Lab

This repository is a local, reproducible **MLPerf-style AI inference benchmark lab** for a LAN-based heterogeneous AI infrastructure. The current implementation covers:

- **Node1**: RTX-class x86 workstation used as the AI orchestration and inference-control node.
- **Node2**: NVIDIA Jetson edge node with Logitech C922 USB camera, used as the camera/edge source and future TensorRT inference target.
- **Node3**: NXP i.MX93 NPU/CPU fallback node, intentionally deferred until LAN bring-up is complete.

The lab is not an official MLPerf submission. It borrows the engineering ideas behind MLPerf-style benchmarking: fixed models, fixed inputs/shapes, repeatable warmup/measurement loops, SingleStream-style latency, camera-stream end-to-end latency, backend comparison, telemetry capture, and artifact-based reporting.

## Why this experiment matters

Modern AI products are not designed by looking only at TOPS, GPU model names, or nominal camera FPS. Product design needs proof of:

- **Model latency**: how long the model itself takes.
- **Tail latency**: p90/p95/p99 behavior, not only average latency.
- **Pipeline latency**: camera receive + decode + preprocess + inference.
- **Backend suitability**: CPU fallback, ONNX Runtime, CUDA, TensorRT, and later NPU.
- **Node placement**: which node should capture, infer, orchestrate, and store evidence.
- **Repeatability**: whether benchmark results are stable across runs.
- **Operational constraints**: thermal, power, memory, camera cadence, LAN transport, and software compatibility.

This is the kind of evidence used in product architecture decisions for AI cameras, smart surveillance, robotics, industrial inspection, edge gateways, retail analytics, traffic monitoring, safety systems, and embedded/mobile AI platforms.

## Current architecture validated

```text
Node2 Jetson + Logitech C922
  -> C922 MJPEG 640x480@30 requested
  -> RTP/JPEG UDP payload 26
  -> LAN to Node1 UDP port 5000
  -> Node1 OpenCV + GStreamer receiver
  -> BGR frame conversion
  -> YOLOv8n ONNX Runtime CPU inference
  -> benchmark JSON + optional visual preview
```

## Key achievements so far

### 1. Repo layout created

The repo structure was created with configs, model directories, runners, scripts, docs, and results folders.

### 2. YOLOv8n exported to ONNX

```text
Model file: models/onnx/yolov8n.onnx
Size: about 13 MB
Input: images
Output: output0
Input shape used in benchmark: 1x3x640x640
```

### 3. Node1 ONNX Runtime CPU SingleStream benchmark completed

```text
Model: YOLOv8n ONNX
Backend: ONNX Runtime CPUExecutionProvider
Scenario: SingleStream-style synthetic inference
Warmup: 20
Runs: 200
```

| Metric | Value |
|---|---:|
| Mean latency | 10.41 ms |
| P50 latency | 10.39 ms |
| P90 latency | 10.51 ms |
| P95 latency | 10.52 ms |
| P99 latency | 10.66 ms |
| Min latency | 10.30 ms |
| Max latency | 10.88 ms |
| Throughput | 96.02 qps |

Interpretation: Node1 CPU fallback is already strong for YOLOv8n inference. The model-only p99 is about **10.66 ms**, much lower than the current camera frame interval of about 66 ms.

### 4. Node2 camera sender validated

Node2 negotiates the C922 camera at:

```text
image/jpeg, width=640, height=480, framerate=30/1
RTP media=video, clock-rate=90000, encoding-name=JPEG, payload=26
```

Effective Node1 receive/display cadence is around **15 FPS**, which is consistent across pure GStreamer, OpenCV preview, and headless benchmark.

### 5. Node1 camera-stream CPU benchmark completed twice

Two successful 300-frame runs were completed.

| Metric | Run 1 | Run 2 |
|---|---:|---:|
| Total mean latency | 66.40 ms | 66.38 ms |
| Total P50 latency | 67.79 ms | 67.76 ms |
| Total P95 latency | 68.44 ms | 68.37 ms |
| Total P99 latency | 68.96 ms | 68.71 ms |
| Total throughput | 15.06 FPS | 15.07 FPS |
| Preprocess mean | 0.97 ms | 0.99 ms |
| Inference mean | 11.23 ms | 11.25 ms |
| Inference P99 | 12.04 ms | 11.84 ms |

Interpretation: The end-to-end camera stream is stable and repeatable around **15 FPS**. The dominant limit is the camera/stream cadence, not YOLO inference. YOLOv8n CPU inference is around **11.2 ms mean**, while the full frame interval is around **66.4 ms**.

### 6. Visual preview validated

The visual preview script opens the camera window on Node1 and reports:

```text
OpenCV: 4.6.0
GStreamer: YES (1.24.1)
FPS: about 15.00
Frame shape: (480, 640, 3)
```

The OpenCV warning `Cannot query video position` is expected for live RTP/UDP streams and is harmless.

## Important current limitation

ONNX Runtime CUDA is not active on Node1 yet. The available providers observed were:

```text
AzureExecutionProvider
CPUExecutionProvider
```

Therefore, `--provider cuda` fails until `CUDAExecutionProvider` is available. Node1 RTX acceleration is a future step. Current benchmark results are valid CPU fallback results.

## Why this is useful in industry product design

This benchmark helps answer product questions such as:

- Can the CPU fallback keep up if GPU inference is unavailable?
- Is the bottleneck the model, preprocessing, camera transport, decode, or scheduling?
- Should inference run on the edge node or the control node?
- How many camera streams can one node support?
- Is a larger model feasible within the latency budget?
- Should product teams invest effort in TensorRT, CUDA, NPU delegates, or camera pipeline optimization?
- Is a claimed FPS or TOPS number relevant for the actual application pipeline?

For the current lab, the answer is clear: **Node1 CPU can handle YOLOv8n inference for the present 640x480 effective 15 FPS camera stream.** The next bottleneck to optimize is camera transport/cadence and later GPU/TensorRT acceleration for larger workloads.

## Quick start: Node1

```bash
cd ~/dev/12.mlperf_style_inference_lab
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

Expected runtime state:

```text
NumPy: 1.26.4
OpenCV: 4.6.0
GStreamer: YES
ONNX Runtime: CPUExecutionProvider available
```

## Run Node1 synthetic YOLO CPU benchmark

```bash
PYTHONPATH=. python src/runners/run_onnxruntime.py   --model models/onnx/yolov8n.onnx   --input-name images   --shape 1,3,640,640   --provider cpu   --warmup 20   --runs 200   --scenario singlestream   --out results/node1/yolov8n_onnxruntime_cpu_singlestream.json
```

## Run Node2 camera sender

On Node2:

```bash
cd ~/dev/ai-system/11.node2_cam
./node2_sender_mjpeg_480p30.sh
```

Expected Node2 sender caps:

```text
image/jpeg,width=640,height=480,framerate=30/1
application/x-rtp,media=video,clock-rate=90000,encoding-name=JPEG,payload=26
```

## Run Node1 headless camera benchmark

On Node1:

```bash
PYTHONPATH=. python src/runners/run_camera_stream.py   --model models/onnx/yolov8n.onnx   --provider cpu   --frames 300   --out results/node1/yolov8n_camera_stream_cpu_run3.json
```

## Run Node1 visual preview

```bash
PYTHONPATH=. python src/runners/view_camera_stream.py
```

Press **ESC** to exit the display window.

## Repository notes from inspection

The uploaded Node1 archive contains the implemented model, runtime code, successful benchmark JSON files, and camera validation markdown. Several documentation files in `docs/` were placeholders or empty and are replaced by this documentation pack. The uploaded Node2 archive contains the same base repo plus `results/node2/yolov8n_trt_tegrastats.log`, but no completed TensorRT JSON result yet.

## Recommended next steps

1. Commit the current CPU and camera-stream baseline.
2. Add `run_camera_stream.py --display` only as optional mode, not default.
3. Fix ONNX Runtime CUDA provider on Node1.
4. Run TensorRT `trtexec` on Node2 and save JSON result.
5. Add TensorRT engine files to `models/trt/` only if small enough, or document them as generated artifacts.
6. Add MobileNetV2 classification baseline.
7. Bring up Node3 i.MX93 later with CPU fallback first, then NPU delegate path.

## References

- MLCommons MLPerf Inference Datacenter and Edge describe inference benchmarks that measure how fast systems process inputs and produce model results.
- NVIDIA TensorRT `trtexec` is used to build TensorRT plan files from ONNX models and benchmark inference performance.
- ONNX Runtime Execution Providers select hardware-specific execution backends such as CPU and CUDA.
