#!/usr/bin/env python3

import argparse
import json
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort

from src.common.metrics import summarize_latencies, now

def make_input(shape, dtype=np.float32):
    return np.random.rand(*shape).astype(dtype)

def select_provider(provider_name):
    providers = ort.get_available_providers()

    if provider_name == "cpu":
        return ["CPUExecutionProvider"]

    if provider_name == "cuda":
        if "CUDAExecutionProvider" not in providers:
            raise RuntimeError(f"CUDAExecutionProvider unavailable. Available: {providers}")
        return ["CUDAExecutionProvider", "CPUExecutionProvider"]

    raise ValueError(f"Unknown provider: {provider_name}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--input-name", required=True)
    ap.add_argument("--shape", required=True, help="Example: 1,3,224,224")
    ap.add_argument("--provider", default="cpu", choices=["cpu", "cuda"])
    ap.add_argument("--warmup", type=int, default=20)
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scenario", default="singlestream", choices=["singlestream", "offline"])
    args = ap.parse_args()

    shape = tuple(int(x) for x in args.shape.split(","))
    x = make_input(shape)

    providers = select_provider(args.provider)

    sess_options = ort.SessionOptions()
    sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

    print(f"[INFO] Loading model: {args.model}")
    print(f"[INFO] Providers: {providers}")

    session = ort.InferenceSession(args.model, sess_options=sess_options, providers=providers)

    input_feed = {args.input_name: x}

    print("[INFO] Warmup")
    for _ in range(args.warmup):
        session.run(None, input_feed)

    latencies = []

    print("[INFO] Measuring")
    t_start = now()

    if args.scenario == "singlestream":
        for _ in range(args.runs):
            t0 = now()
            session.run(None, input_feed)
            t1 = now()
            latencies.append((t1 - t0) * 1000.0)

    elif args.scenario == "offline":
        # Simple first-pass offline: repeated single-batch calls as fast as possible.
        for _ in range(args.runs):
            t0 = now()
            session.run(None, input_feed)
            t1 = now()
            latencies.append((t1 - t0) * 1000.0)

    t_end = now()

    stats = summarize_latencies(latencies, t_end - t_start)

    result = {
        "model": str(args.model),
        "provider": args.provider,
        "providers_available": ort.get_available_providers(),
        "scenario": args.scenario,
        "input_name": args.input_name,
        "shape": shape,
        "warmup": args.warmup,
        "runs": args.runs,
        "stats": stats.__dict__,
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with out.open("w") as f:
        json.dump(result, f, indent=2)

    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
