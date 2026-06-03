# Node2 Jetson Notes

Node2 is currently used as the camera source and future TensorRT inference node.

## Current camera sender

Validated sender command:

```bash
taskset -c 0-3 gst-launch-1.0 -v -e   v4l2src device=/dev/video0 io-mode=2 do-timestamp=true !   image/jpeg,width=640,height=480,framerate=30/1 !   rtpjpegpay pt=26 !   udpsink host=192.168.29.20 port=5000 sync=false async=false
```

Observed negotiated caps:

```text
image/jpeg, width=640, height=480, framerate=30/1
application/x-rtp, media=video, clock-rate=90000, encoding-name=JPEG, payload=26
```

## Effective pipeline result

Although Node2 requests 640x480@30, Node1 receives/displays a stable effective cadence around 15 FPS. This same 15 FPS appears in pure GStreamer, OpenCV display viewer, and headless camera-stream benchmark.

## Tegrastats status

The uploaded Node2 repo contains `results/node2/yolov8n_trt_tegrastats.log`. The log mostly shows idle-like telemetry: RAM about 930/7620 MB, SWAP 0, CPU mostly 0% at 1344 MHz, GR3D_FREQ 0%, VDD_IN around 6.5 W, and temperature around mid-50 C.

No completed TensorRT JSON result was present in the uploaded Node2 archive.

## Recommended next work for Node2

1. Complete TensorRT `trtexec` benchmark and save JSON.
2. Keep camera sender as stable baseline.
3. Investigate why effective receive cadence is 15 FPS despite 30 FPS requested.
4. Test C922 exposure controls; webcams may reduce effective FPS under low light.
5. Add Node2 CPU fallback benchmark if ONNX Runtime is installed for Jetson.
