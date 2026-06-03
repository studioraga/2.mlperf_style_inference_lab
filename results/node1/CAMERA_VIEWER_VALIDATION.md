# Camera Viewer Validation

Node1 visual preview of Node2 C922 camera stream is working.

## Receiver

- OpenCV: 4.6.0
- GStreamer: YES (1.24.1)
- Pipeline: RTP/JPEG UDP port 5000
- Decoded frame shape: 480x640x3 BGR
- Effective display FPS: ~15 FPS

## Notes

The OpenCV warning "Cannot query video position" is expected for a live UDP/RTP stream and is harmless.

The visual preview FPS matches the headless camera-stream benchmark throughput of approximately 15 FPS.
