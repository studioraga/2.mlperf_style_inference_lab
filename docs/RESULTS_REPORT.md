# Results Report

## Artifacts inspected

Node1 archive includes model, runtime code, benchmark JSON files, camera validation markdown, and camera display runners. Node2 archive includes the ONNX model, TensorRT runner, and `results/node2/yolov8n_trt_tegrastats.log`, but no completed TensorRT JSON result.

## YOLOv8n model

```text
Path: models/onnx/yolov8n.onnx
Input: images
Output: output0
Shape used: 1x3x640x640
```

## Node1 synthetic CPU benchmark

| Metric | Value |
|---|---:|
| Mean | 10.41 ms |
| P50 | 10.39 ms |
| P90 | 10.51 ms |
| P95 | 10.52 ms |
| P99 | 10.66 ms |
| Min | 10.30 ms |
| Max | 10.88 ms |
| Throughput | 96.02 qps |

## Node1 camera-stream benchmark repeatability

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

## Main result

The pipeline is camera/stream-cadence limited, not inference-limited. End-to-end total is about 66.4 ms/frame, preprocess is about 1 ms/frame, and YOLOv8n CPU inference is about 11.2 ms/frame.
