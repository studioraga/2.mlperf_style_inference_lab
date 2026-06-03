# Architecture

## Logical flow

```text
Node2 Jetson + Logitech C922
  -> v4l2src /dev/video0
  -> MJPEG 640x480@30 requested
  -> rtpjpegpay payload 26
  -> UDP to Node1:5000

Node1 RTX workstation
  -> udpsrc port 5000
  -> rtpjitterbuffer
  -> rtpjpegdepay
  -> jpegdec
  -> videoconvert to BGR
  -> OpenCV appsink
  -> YOLOv8n preprocessing
  -> ONNX Runtime inference
  -> JSON result artifacts
```

## Separation of responsibilities

| Component | Responsibility |
|---|---|
| Node2 camera sender | Edge capture and stream transport |
| Node1 receiver | Decode and prepare frames |
| ONNX Runtime runner | Model execution |
| Benchmark JSON | Repeatable evidence |
| Preview runner | Human visual validation |
| TensorRT runner | Future accelerated benchmarking |

## Why headless benchmark and preview are separate

Benchmarking should avoid GUI display because display windows can change timing. Therefore `run_camera_stream.py` is headless and `view_camera_stream.py` opens a display window.
