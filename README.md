# Rate Limiter Service

> Distributed rate limiting using Token Bucket and Sliding Window algorithms — thread-safe, benchmarked, and API-ready.

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green?logo=fastapi)](https://fastapi.tiangolo.com)

---

## The Problem

APIs under high traffic need protection from abuse, overload, and denial-of-service. Without rate limiting, a single misbehaving client can take down an entire backend service.

## The Solution

Two production-grade rate limiting algorithms with a FastAPI interface:

| Algorithm | Best For | How It Works |
|---|---|---|
| **Token Bucket** | Smooth traffic with burst allowance | Tokens refill at fixed rate; each request costs 1 token |
| **Sliding Window** | Strict per-window limits | Tracks timestamps in a rolling window; evicts expired entries |

---

## Architecture

```
rate-limiter-service/
├── src/
│   ├── token_bucket.py       # Token Bucket implementation
│   └── sliding_window.py     # Sliding Window implementation
├── api.py                    # FastAPI service
├── benchmark.py              # Burst traffic benchmark
├── tests/
│   └── test_limiters.py      # pytest test suite
└── requirements.txt
```

---

## Quick Start

```bash
git clone https://github.com/Shafieulhussain/rate-limiter-service
cd rate-limiter-service
pip install -r requirements.txt

# Start the API
python api.py
# Running at http://localhost:8001
```

---

## API Usage

### Check if a request is allowed

```bash
curl -X POST http://localhost:8001/check/client_123
```

```json
{
  "client_id": "client_123",
  "allowed": true,
  "algorithm": "sliding_window",
  "message": "Request allowed."
}
```

### Register a client with custom limits

```bash
# Token Bucket
curl -X POST http://localhost:8001/register/client_123 \
  -H "Content-Type: application/json" \
  -d '{"algorithm": "token_bucket", "capacity": 20, "refill_rate": 2}'

# Sliding Window
curl -X POST http://localhost:8001/register/client_456 \
  -H "Content-Type: application/json" \
  -d '{"algorithm": "sliding_window", "max_requests": 100, "window_seconds": 60}'
```

### Check client status

```bash
curl http://localhost:8001/status/client_123
```

```json
{
  "client_id": "client_123",
  "algorithm": "token_bucket",
  "details": {
    "capacity": 20,
    "refill_rate_per_sec": 2,
    "available_tokens": 18.4
  }
}
```

---

## Run Benchmark

```bash
python benchmark.py
```

Sample output:
```
==================================================
  Token Bucket  (capacity=100, refill=10/s)
==================================================
  Total requests : 1000
  Allowed        : 100
  Rejected       : 900
  Throughput     : 48,231 req/s
  Avg latency    : 0.87 µs
  p99 latency    : 2.14 µs
```

---

## Run Tests

```bash
pytest tests/test_limiters.py -v
```

---

## Algorithm Comparison

| Feature | Token Bucket | Sliding Window |
|---|---|---|
| Burst handling | ✅ Allows controlled bursts | ❌ Strict per-window |
| Memory usage | O(1) | O(n) — stores timestamps |
| Accuracy | Approximate | Exact |
| Best use case | API gateways | Strict abuse prevention |

---

## Author

**Shafieul Hussain Mohammad**
[LinkedIn](https://www.linkedin.com/in/shafieul) · [Portfolio](https://Shafieulhussain.github.io)
