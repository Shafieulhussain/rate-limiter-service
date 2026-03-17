"""
benchmark.py
------------
Simulates burst traffic against both rate limiting algorithms
and reports accuracy, latency, and throughput metrics.

Run with: python benchmark.py
"""

import time
import threading
import statistics
from src.token_bucket import TokenBucketLimiter
from src.sliding_window import SlidingWindowLimiter


def run_benchmark(limiter, n_requests: int, n_threads: int, label: str):
    results = []
    latencies = []
    lock = threading.Lock()

    def worker():
        for _ in range(n_requests // n_threads):
            start = time.perf_counter()
            allowed = limiter.allow_request()
            elapsed_us = (time.perf_counter() - start) * 1_000_000  # microseconds
            with lock:
                results.append(allowed)
                latencies.append(elapsed_us)

    threads = [threading.Thread(target=worker) for _ in range(n_threads)]
    t0 = time.monotonic()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    total_time = time.monotonic() - t0

    allowed = sum(results)
    rejected = len(results) - allowed
    avg_latency = statistics.mean(latencies)
    p99_latency = sorted(latencies)[int(len(latencies) * 0.99)]

    print(f"\n{'='*50}")
    print(f"  {label}")
    print(f"{'='*50}")
    print(f"  Total requests : {len(results)}")
    print(f"  Allowed        : {allowed}")
    print(f"  Rejected       : {rejected}")
    print(f"  Total time     : {total_time:.3f}s")
    print(f"  Throughput     : {len(results)/total_time:.0f} req/s")
    print(f"  Avg latency    : {avg_latency:.2f} µs")
    print(f"  p99 latency    : {p99_latency:.2f} µs")


if __name__ == "__main__":
    print("Rate Limiter Benchmark — Burst Traffic Simulation")
    print("Threads: 8  |  Requests: 1000\n")

    run_benchmark(
        TokenBucketLimiter(capacity=100, refill_rate=10),
        n_requests=1000,
        n_threads=8,
        label="Token Bucket  (capacity=100, refill=10/s)",
    )

    run_benchmark(
        SlidingWindowLimiter(max_requests=100, window_seconds=10),
        n_requests=1000,
        n_threads=8,
        label="Sliding Window (max=100, window=10s)",
    )
