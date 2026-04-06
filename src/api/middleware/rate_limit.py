import time
from collections import defaultdict

from fastapi import HTTPException

from src.config.settings import get_settings


class RateLimiter:
    def __init__(self):
        settings = get_settings()
        self.max_requests = settings.rate_limit_max_requests
        self.window = settings.rate_limit_window_seconds
        self.requests: dict[str, list[float]] = defaultdict(list)

    def check(self, client_id: str) -> bool:
        now = time.time()
        self.requests[client_id] = [
            t for t in self.requests[client_id]
            if now - t < self.window
        ]
        if len(self.requests[client_id]) >= self.max_requests:
            return False
        self.requests[client_id].append(now)
        return True


rate_limiter = RateLimiter()


def enforce_rate_limit(client_id: str):
    if not rate_limiter.check(client_id):
        raise HTTPException(429, "Rate limit exceeded")
