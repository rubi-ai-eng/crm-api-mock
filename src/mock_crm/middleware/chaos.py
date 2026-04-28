import json
import random
from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class ChaosMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        *,
        rate_limit_probability: float,
        error_5xx_probability: float,
        random_seed: int,
        exempt_paths: list[str],
        valid_tokens: set[str] | None = None,
    ) -> None:
        super().__init__(app)
        self.p_429 = rate_limit_probability
        self.p_5xx = error_5xx_probability
        self.exempt_paths = tuple(exempt_paths)
        self.valid_tokens = valid_tokens or set()
        self._counter = 0
        self._seed = random_seed

    def _is_exempt(self, path: str) -> bool:
        return any(path.startswith(prefix) for prefix in self.exempt_paths)

    def _has_valid_token(self, request: Request) -> bool:
        # Spec §6: auth runs before chaos. If auth would fail, skip chaos so the
        # route handler's bearer Depends produces 401 instead of us returning 429/5xx.
        auth = request.headers.get("authorization", "")
        if not auth.startswith("Bearer "):
            return False
        token = auth.removeprefix("Bearer ").strip()
        return token in self.valid_tokens

    def _next_random(self) -> random.Random:
        self._counter += 1
        return random.Random(self._seed + self._counter)

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if self._is_exempt(request.url.path):
            return await call_next(request)

        if not self._has_valid_token(request):
            return await call_next(request)

        rng = self._next_random()
        roll_429 = rng.random()
        roll_5xx = rng.random()

        if roll_429 < self.p_429:
            retry_after = rng.randint(1, 5)
            body = json.dumps({"error": {"code": "rate_limited", "message": "Slow down"}})
            return Response(
                content=body,
                status_code=429,
                headers={"Retry-After": str(retry_after), "Content-Type": "application/json"},
            )

        if roll_5xx < self.p_5xx:
            status_code = rng.choice([502, 503, 504])
            body = json.dumps(
                {"error": {"code": "upstream_error", "message": f"Synthetic {status_code}"}}
            )
            return Response(
                content=body,
                status_code=status_code,
                headers={"Content-Type": "application/json"},
            )

        return await call_next(request)
