"""Simple in-memory sliding-window rate limiter."""

import time
from collections import deque


class RateLimiter:
    """Per-client sliding-window rate limiter (requests per 60 seconds)."""

    def __init__(self, limit_per_min: int = 20) -> None:
        self._limit = limit_per_min
        self._buckets: dict[str, deque[float]] = {}

    def check(self, key: str) -> tuple[bool, int]:
        """Return (allowed, retry_after_seconds)."""
        if self._limit <= 0:
            return True, 0
        now = time.monotonic()
        window_start = now - 60.0
        bucket = self._buckets.setdefault(key, deque())
        while bucket and bucket[0] < window_start:
            bucket.popleft()
        if len(bucket) >= self._limit:
            retry_after = max(1, int(60.0 - (now - bucket[0])) + 1)
            return False, retry_after
        bucket.append(now)
        return True, 0
