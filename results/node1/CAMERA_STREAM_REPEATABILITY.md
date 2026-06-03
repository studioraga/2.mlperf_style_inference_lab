# Camera Stream Benchmark Repeatability

## Pipeline

Node2 C922 camera streams MJPEG/RTP over UDP to Node1.

Node1 receives frames using OpenCV + GStreamer and runs YOLOv8n ONNX inference using ONNX Runtime CPUExecutionProvider.

## Run Comparison

| Metric | Run 1 | Run 2 |
|---|---:|---:|
| Total mean latency | 66.40 ms | 66.38 ms |
| Total P99 latency | 68.96 ms | 68.71 ms |
| Total throughput | 15.06 FPS | 15.07 FPS |
| Preprocess mean | 0.97 ms | 0.99 ms |
| Inference mean | 11.23 ms | 11.25 ms |
| Inference P99 | 12.04 ms | 11.84 ms |

## Conclusion

The camera-stream benchmark is repeatable. End-to-end throughput is stable around 15 FPS. The pipeline is camera/stream-cadence limited, not inference-limited. YOLOv8n CPU inference consumes about 11 ms per frame, leaving significant headroom within the current 66 ms frame interval.
