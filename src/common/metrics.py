import numpy as np
import time
from dataclasses import dataclass, asdict

@dataclass
class LatencyStats:
    count: int
    mean_ms: float
    p50_ms: float
    p90_ms: float
    p95_ms: float
    p99_ms: float
    min_ms: float
    max_ms: float
    throughput_qps: float

def summarize_latencies(latencies_ms, total_time_s):
    arr = np.array(latencies_ms, dtype=np.float64)
    return LatencyStats(
        count=len(arr),
        mean_ms=float(np.mean(arr)),
        p50_ms=float(np.percentile(arr, 50)),
        p90_ms=float(np.percentile(arr, 90)),
        p95_ms=float(np.percentile(arr, 95)),
        p99_ms=float(np.percentile(arr, 99)),
        min_ms=float(np.min(arr)),
        max_ms=float(np.max(arr)),
        throughput_qps=float(len(arr) / total_time_s) if total_time_s > 0 else 0.0,
    )

def now():
    return time.perf_counter()
