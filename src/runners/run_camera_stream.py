#!/usr/bin/env python3

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

from src.common.metrics import summarize_latencies, now

def preprocess_yolo_bgr(frame, size=640):
    img = cv2.resize(frame, (size, size))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img.astype(np.float32) / 255.0
    img = np.transpose(img, (2, 0, 1))
    img = np.expand_dims(img, axis=0)
    return img

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--provider", default="cuda", choices=["cpu", "cuda"])
    ap.add_argument("--frames", type=int, default=300)
    ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=5000)
    args = ap.parse_args()

    pipeline = (
        f'udpsrc port={args.port} buffer-size=4194304 '
        'caps="application/x-rtp,media=video,clock-rate=90000,encoding-name=JPEG,payload=26" ! '
        'rtpjitterbuffer latency=200 drop-on-latency=false ! '
        'rtpjpegdepay ! '
        'jpegdec ! '
        'videoconvert ! '
        'video/x-raw,format=BGR ! '
        'appsink drop=true sync=false max-buffers=1'
    )

    print("[INFO] Opening camera stream")
    print(pipeline)

    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        raise RuntimeError("Failed to open Node2 camera stream")

    providers = ["CPUExecutionProvider"]
    if args.provider == "cuda":
        providers = ["CUDAExecutionProvider", "CPUExecutionProvider"]

    print("[INFO] Loading model:", args.model)
    print("[INFO] Providers:", providers)

    session = ort.InferenceSession(args.model, providers=providers)
    input_name = session.get_inputs()[0].name

    pre_ms = []
    infer_ms = []
    total_ms = []

    frames = 0
    t_start = now()

    while frames < args.frames:
        t0 = now()
        ok, frame = cap.read()
        if not ok:
            continue

        t1 = now()
        x = preprocess_yolo_bgr(frame)
        t2 = now()
        session.run(None, {input_name: x})
        t3 = now()

        pre_ms.append((t2 - t1) * 1000.0)
        infer_ms.append((t3 - t2) * 1000.0)
        total_ms.append((t3 - t0) * 1000.0)

        frames += 1

        if frames % 50 == 0:
            print(f"[INFO] processed frames={frames}")

    t_end = now()
    cap.release()

    result = {
        "scenario": "camera_stream",
        "model": args.model,
        "provider": args.provider,
        "frames": frames,
        "stream_plus_preprocess_plus_inference": summarize_latencies(total_ms, t_end - t_start).__dict__,
        "preprocess": summarize_latencies(pre_ms, sum(pre_ms) / 1000.0).__dict__,
        "inference": summarize_latencies(infer_ms, sum(infer_ms) / 1000.0).__dict__,
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w") as f:
        json.dump(result, f, indent=2)

    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
