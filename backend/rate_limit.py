"""A minimal per-IP fixed-window rate limiter.

This protects two things: our own server from being hammered, and the
upstream museum APIs from a client using us as an amplifier (a single
/api/search call fans out to ~14 external APIs). It's intentionally simple
— in-memory, fixed-window, no external dependency — which is the right
tradeoff for a single-process MVP. Behind a real load balancer with
multiple workers, this would need to move to a shared store (Redis) so
limits are enforced across processes, not per-worker.
"""
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limit: int = 60, window_seconds: float = 60, paths: tuple[str, ...] = ("/api/",)):
        super().__init__(app)
        self.limit = limit
        self.window = window_seconds
        self.paths = paths
        self._hits: dict[str, list[float]] = {}

    async def dispatch(self, request: Request, call_next):
        if not any(request.url.path.startswith(p) for p in self.paths):
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        window_start = now - self.window

        hits = self._hits.setdefault(client_ip, [])
        # Drop hits outside the current window.
        while hits and hits[0] < window_start:
            hits.pop(0)

        if len(hits) >= self.limit:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests — please slow down and try again shortly."},
            )

        hits.append(now)
        return await call_next(request)
