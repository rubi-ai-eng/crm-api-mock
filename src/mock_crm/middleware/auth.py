from collections.abc import Callable

from fastapi import Header, HTTPException, status


def bearer_dependency(expected_token: str) -> Callable[[str | None], None]:
    def dep(authorization: str | None = Header(default=None)) -> None:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": {"code": "unauthorized", "message": "Missing or invalid token"}},
            )
        token = authorization.removeprefix("Bearer ").strip()
        if token != expected_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": {"code": "unauthorized", "message": "Missing or invalid token"}},
            )

    return dep
