"""
token_bucket.py
---------------
Token Bucket rate limiting algorithm.

Tokens refill at a fixed rate. Each request consumes one token.
If no tokens are available, the request is rejected.

Thread-safe using threading.Lock for concurrent environments.
"""

import time
import threading
from dataclasses import dataclass, field


@dataclass
class TokenBucketLimiter:
    """
    Token Bucket Rate Limiter.

    Args:
        capacity:     Maximum number of tokens in the bucket.
        refill_rate:  Tokens added per second.
    """
    capacity: float
    refill_rate: float
    _tokens: float = field(init=False)
    _last_refill: float = field(init=False)
    _lock: threading.Lock = field(init=False)

    def __post_init__(self):
        self._tokens = self.capacity
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()

    def _refill(self):
        """Add tokens based on elapsed time since last refill."""
        now = time.monotonic()
        elapsed = now - self._last_refill
        new_tokens = elapsed * self.refill_rate
        self._tokens = min(self.capacity, self._tokens + new_tokens)
        self._last_refill = now

    def allow_request(self) -> bool:
        """
        Check if a request is allowed.
        Returns True if allowed, False if rate limited.
        """
        with self._lock:
            self._refill()
            if self._tokens >= 1.0:
                self._tokens -= 1.0
                return True
            return False

    def available_tokens(self) -> float:
        """Return current available tokens (for monitoring)."""
        with self._lock:
            self._refill()
            return round(self._tokens, 3)

    def __repr__(self):
        return (f"TokenBucketLimiter(capacity={self.capacity}, "
                f"refill_rate={self.refill_rate}/s, "
                f"tokens={self.available_tokens()})")
