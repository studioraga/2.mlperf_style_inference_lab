# Troubleshooting Guide

## CUDAExecutionProvider unavailable

Use CPU provider until ONNX Runtime reports `CUDAExecutionProvider`.

```bash
python - << 'PY'
import onnxruntime as ort
print(ort.get_available_providers())
PY
```

## OpenCV GStreamer: NO

Cause: pip `opencv-python` overrides Ubuntu's GStreamer-enabled OpenCV.

```bash
python -m pip uninstall -y opencv-python opencv-contrib-python opencv-python-headless
python -m pip install --force-reinstall "numpy==1.26.4"
```

## NumPy 2.x breaks Ubuntu OpenCV

Observed error:

```text
A module that was compiled using NumPy 1.x cannot be run in NumPy 2.4.6
ImportError: numpy.core.multiarray failed to import
```

Fix:

```bash
python -m pip install --force-reinstall "numpy==1.26.4"
```

## OpenCV warning: Cannot query video position

This is harmless for live RTP/UDP streams. Live streams do not have file position or duration.

## No camera window in benchmark runner

`run_camera_stream.py` is intentionally headless. Use `view_camera_stream.py` for display.

## Effective FPS is 15 even though sender requests 30

Current observation: stable 15 FPS across GStreamer, OpenCV preview, and benchmark. Possible causes include webcam exposure/lighting behavior, UVC driver behavior, RTP/JPEG stream cadence, and receiver timing behavior.
