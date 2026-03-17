"""
api.py
------
FastAPI application exposing the rate limiter service.

Endpoints:
  POST /check/{client_id}     — check if a request is allowed
  GET  /status/{client_id}    — get current limiter status for a client
  POST /register/{client_id}  — register a client with custom limits
  GET  /health                — health check
"""

import time
from typing import Dict, Literal, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.token_bucket import TokenBucketLimiter
from src.sliding_window import SlidingWindowLimiter

app = FastAPI(
    title="Rate Limiter Service",
    description="Distributed rate limiting using Token Bucket and Sliding Window algorithms.",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# In-memory store: client_id -> limiter instance
# ---------------------------------------------------------------------------
_limiters: Dict[str, object] = {}

# Default limits applied to unregistered clients
DEFAULT_ALGORITHM = "sliding_window"
DEFAULT_MAX_REQUESTS = 10
DEFAULT_WINDOW_SECONDS = 60.0
DEFAULT_CAPACITY = 10
DEFAULT_REFILL_RATE = 0.5  # tokens per second


def _get_or_create(client_id: str) -> object:
    if client_id not in _limiters:
        _limiters[client_id] = SlidingWindowLimiter(
            max_requests=DEFAULT_MAX_REQUESTS,
            window_seconds=DEFAULT_WINDOW_SECONDS,
        )
    return _limiters[client_id]


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class RegisterRequest(BaseModel):
    algorithm: Literal["token_bucket", "sliding_window"] = "sliding_window"
    # Sliding window params
    max_requests: int = DEFAULT_MAX_REQUESTS
    window_seconds: float = DEFAULT_WINDOW_SECONDS
    # Token bucket params
    capacity: float = DEFAULT_CAPACITY
    refill_rate: float = DEFAULT_REFILL_RATE

class CheckResponse(BaseModel):
    client_id: str
    allowed: bool
    algorithm: str
    message: str

class StatusResponse(BaseModel):
    client_id: str
    algorithm: str
    details: dict


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    return {"status": "ok", "registered_clients": len(_limiters)}


@app.post("/register/{client_id}")
def register(client_id: str, req: RegisterRequest):
    if req.algorithm == "token_bucket":
        _limiters[client_id] = TokenBucketLimiter(
            capacity=req.capacity,
            refill_rate=req.refill_rate,
        )
    else:
        _limiters[client_id] = SlidingWindowLimiter(
            max_requests=req.max_requests,
            window_seconds=req.window_seconds,
        )
    return {"message": f"Client '{client_id}' registered with {req.algorithm}"}


@app.post("/check/{client_id}", response_model=CheckResponse)
def check(client_id: str):
    limiter = _get_or_create(client_id)
    allowed = limiter.allow_request()
    algo = "token_bucket" if isinstance(limiter, TokenBucketLimiter) else "sliding_window"
    return CheckResponse(
        client_id=client_id,
        allowed=allowed,
        algorithm=algo,
        message="Request allowed." if allowed else "Rate limit exceeded. Try again later.",
    )


@app.get("/status/{client_id}", response_model=StatusResponse)
def status(client_id: str):
    limiter = _get_or_create(client_id)
    if isinstance(limiter, TokenBucketLimiter):
        details = {
            "capacity": limiter.capacity,
            "refill_rate_per_sec": limiter.refill_rate,
            "available_tokens": limiter.available_tokens(),
        }
        algo = "token_bucket"
    else:
        details = {
            "max_requests": limiter.max_requests,
            "window_seconds": limiter.window_seconds,
            "current_count": limiter.current_count(),
            "remaining": limiter.remaining(),
        }
        algo = "sliding_window"
    return StatusResponse(client_id=client_id, algorithm=algo, details=details)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8001, reload=True)
