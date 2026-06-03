#!/usr/bin/env python3

import cv2
import time
import sys

pipeline = (
    'udpsrc port=5000 buffer-size=4194304 '
    'caps="application/x-rtp,media=video,clock-rate=90000,encoding-name=JPEG,payload=26" ! '
    'rtpjitterbuffer latency=200 drop-on-latency=false ! '
    'rtpjpegdepay ! '
    'jpegdec ! '
    'videoconvert ! '
    'video/x-raw,format=BGR ! '
    'appsink drop=true sync=false max-buffers=1'
)

print("[INFO] OpenCV:", cv2.__version__)
for line in cv2.getBuildInformation().splitlines():
    if "GStreamer" in line:
        print("[INFO]", line)

cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)

if not cap.isOpened():
    print("[ERROR] Failed to open Node2 camera stream")
    sys.exit(1)

print("[INFO] Stream opened. Press ESC to exit.")

frames = 0
t0 = time.time()

while True:
    ok, frame = cap.read()

    if not ok:
        print("[WARN] no frame")
        time.sleep(0.05)
        continue

    frames += 1

    if frames % 100 == 0:
        dt = time.time() - t0
        print(f"[INFO] FPS={frames / dt:.2f}, frame={frame.shape}")

    cv2.imshow("Node2 C922 Stream on Node1", frame)

    if (cv2.waitKey(1) & 0xFF) == 27:
        break

cap.release()
cv2.destroyAllWindows()
