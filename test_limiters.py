"""
test_limiters.py
----------------
Unit tests for Token Bucket and Sliding Window rate limiters.
Run with: pytest tests/test_limiters.py -v
"""

import time
import threading
import pytest
from src.token_bucket import TokenBucketLimiter
from src.sliding_window import SlidingWindowLimiter


# ---------------------------------------------------------------------------
# Token Bucket Tests
# ---------------------------------------------------------------------------

def test_token_bucket_allows_within_capacity():
    limiter = TokenBucketLimiter(capacity=5, refill_rate=1)
    results = [limiter.allow_request() for _ in range(5)]
    assert all(results), "All requests within capacity should be allowed"


def test_token_bucket_rejects_over_capacity():
    limiter = TokenBucketLimiter(capacity=3, refill_rate=0.1)
    results = [limiter.allow_request() for _ in range(6)]
    assert results[:3] == [True, True, True]
    assert results[3:] == [False, False, False]


def test_token_bucket_refills_over_time():
    limiter = TokenBucketLimiter(capacity=2, refill_rate=10)
    limiter.allow_request()
    limiter.allow_request()
    assert not limiter.allow_request()
    time.sleep(0.15)  # wait for ~1.5 tokens to refill
    assert limiter.allow_request()


def test_token_bucket_thread_safe():
    limiter = TokenBucketLimiter(capacity=50, refill_rate=0.1)
    results = []
    lock = threading.Lock()

    def worker():
        for _ in range(20):
            r = limiter.allow_request()
            with lock:
                results.append(r)

    threads = [threading.Thread(target=worker) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    allowed = sum(results)
    assert allowed == 50, f"Exactly 50 should be allowed, got {allowed}"


def test_token_bucket_available_tokens():
    limiter = TokenBucketLimiter(capacity=10, refill_rate=1)
    assert limiter.available_tokens() == 10.0
    limiter.allow_request()
    assert limiter.available_tokens() == 9.0


# ---------------------------------------------------------------------------
# Sliding Window Tests
# ---------------------------------------------------------------------------

def test_sliding_window_allows_within_limit():
    limiter = SlidingWindowLimiter(max_requests=5, window_seconds=10)
    results = [limiter.allow_request() for _ in range(5)]
    assert all(results)


def test_sliding_window_rejects_over_limit():
    limiter = SlidingWindowLimiter(max_requests=3, window_seconds=10)
    results = [limiter.allow_request() for _ in range(6)]
    assert results[:3] == [True, True, True]
    assert results[3:] == [False, False, False]


def test_sliding_window_resets_after_window():
    limiter = SlidingWindowLimiter(max_requests=2, window_seconds=0.2)
    assert limiter.allow_request()
    assert limiter.allow_request()
    assert not limiter.allow_request()
    time.sleep(0.25)
    assert limiter.allow_request()


def test_sliding_window_remaining():
    limiter = SlidingWindowLimiter(max_requests=5, window_seconds=10)
    assert limiter.remaining() == 5
    limiter.allow_request()
    limiter.allow_request()
    assert limiter.remaining() == 3


def test_sliding_window_thread_safe():
    limiter = SlidingWindowLimiter(max_requests=50, window_seconds=10)
    results = []
    lock = threading.Lock()

    def worker():
        for _ in range(20):
            r = limiter.allow_request()
            with lock:
                results.append(r)

    threads = [threading.Thread(target=worker) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    allowed = sum(results)
    assert allowed == 50, f"Exactly 50 should be allowed, got {allowed}"
