"""
sliding_window.py
-----------------
Sliding Window rate limiting algorithm.

Tracks request timestamps within a rolling time window.
More accurate than fixed window — prevents burst abuse at window edges.

Thread-safe using threading.Lock.
"""

import time
import threading
from collections import deque
from dataclasses import dataclass, field


@dataclass
class SlidingWindowLimiter:
    """
    Sliding Window Rate Limiter.

    Args:
        max_requests:   Maximum requests allowed per window.
        window_seconds: Duration of the sliding window in seconds.
    """
    max_requests: int
    window_seconds: float
    _requests: deque = field(init=False)
    _lock: threading.Lock = field(init=False)

    def __post_init__(self):
        self._requests = deque()
        self._lock = threading.Lock()

    def _evict_expired(self, now: float):
        """Remove timestamps outside the current window."""
        cutoff = now - self.window_seconds
        while self._requests and self._requests[0] <= cutoff:
            self._requests.popleft()

    def allow_request(self) -> bool:
        """
        Check if a request is allowed.
        Returns True if allowed, False if rate limited.
        """
        with self._lock:
            now = time.monotonic()
            self._evict_expired(now)
            if len(self._requests) < self.max_requests:
                self._requests.append(now)
                return True
            return False

    def current_count(self) -> int:
        """Return number of requests in current window (for monitoring)."""
        with self._lock:
            self._evict_expired(time.monotonic())
            return len(self._requests)

    def remaining(self) -> int:
        """Return remaining allowed requests in current window."""
        return max(0, self.max_requests - self.current_count())

    def __repr__(self):
        return (f"SlidingWindowLimiter(max={self.max_requests}, "
                f"window={self.window_seconds}s, "
                f"current={self.current_count()})")
