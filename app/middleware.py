from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from collections import defaultdict
import time

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int = 20, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: dict = defaultdict(list)

    async def dispatch(self, request: Request, call_next):
        # Only rate limit the chat endpoint
        if not request.url.path.startswith("/api/chat"):
            return await call_next(request)

        client_ip = request.client.host
        now = time.time()

        # Clean old requests outside window
        self.requests[client_ip] = [
            t for t in self.requests[client_ip]
            if now - t < self.window_seconds
        ]

        if len(self.requests[client_ip]) >= self.max_requests:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Too many requests. Please wait before sending more messages.",
                    "retry_after": self.window_seconds
                }
            )

        self.requests[client_ip].append(now)
        return await call_next(request)
