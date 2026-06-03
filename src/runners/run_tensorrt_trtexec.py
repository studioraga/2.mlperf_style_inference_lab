#!/usr/bin/env python3

import argparse
import json
import re
import subprocess
from pathlib import Path

def run_cmd(cmd):
    print("[CMD]", " ".join(cmd))
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout

def parse_trtexec_output(text):
    result = {}

    patterns = {
        "throughput_qps": r"Throughput:\s+([0-9.]+)\s+qps",
        "mean_latency_ms": r"Latency:\s+min\s+=\s+[0-9.]+\s+ms,\s+max\s+=\s+[0-9.]+\s+ms,\s+mean\s+=\s+([0-9.]+)\s+ms",
        "gpu_compute_mean_ms": r"GPU Compute Time:\s+min\s+=\s+[0-9.]+\s+ms,\s+max\s+=\s+[0-9.]+\s+ms,\s+mean\s+=\s+([0-9.]+)\s+ms",
        "total_host_walltime_s": r"Total Host Walltime:\s+([0-9.]+)\s+s",
    }

    for key, pat in patterns.items():
        m = re.search(pat, text)
        if m:
            result[key] = float(m.group(1))

    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--onnx", required=True)
    ap.add_argument("--shape", required=True, help="Example: input:1x3x224x224")
    ap.add_argument("--engine", required=True)
    ap.add_argument("--fp16", action="store_true")
    ap.add_argument("--duration", type=int, default=30)
    ap.add_argument("--warmup", type=int, default=200)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    trtexec = "trtexec"

    build_cmd = [
        trtexec,
        f"--onnx={args.onnx}",
        f"--saveEngine={args.engine}",
        f"--shapes={args.shape}",
    ]

    if args.fp16:
        build_cmd.append("--fp16")

    rc, build_out = run_cmd(build_cmd)

    infer_cmd = [
        trtexec,
        f"--loadEngine={args.engine}",
        f"--duration={args.duration}",
        f"--warmUp={args.warmup}",
    ]

    rc2, infer_out = run_cmd(infer_cmd)

    parsed = parse_trtexec_output(infer_out)

    result = {
        "onnx": args.onnx,
        "engine": args.engine,
        "shape": args.shape,
        "fp16": args.fp16,
        "build_returncode": rc,
        "infer_returncode": rc2,
        "parsed": parsed,
        "build_log": build_out[-4000:],
        "infer_log": infer_out[-4000:],
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with out.open("w") as f:
        json.dump(result, f, indent=2)

    print(json.dumps(result["parsed"], indent=2))

if __name__ == "__main__":
    main()
