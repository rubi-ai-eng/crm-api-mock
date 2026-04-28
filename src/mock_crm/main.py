from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from mock_crm.config import Settings
from mock_crm.config import get_settings as default_get_settings
from mock_crm.db import get_session_dep, make_engine, make_session_factory
from mock_crm.middleware.auth import bearer_dependency
from mock_crm.middleware.chaos import ChaosMiddleware
from mock_crm.routers.admin import make_admin_router
from mock_crm.routers.companies import make_companies_router
from mock_crm.seed.loader import load_seed


def build_app(
    *,
    settings: Settings | None = None,
    engine: Engine | None = None,
    session_factory: sessionmaker[Session] | None = None,
) -> FastAPI:
    settings = settings or default_get_settings()
    if session_factory is None:
        engine = engine or make_engine(settings)
        session_factory = make_session_factory(engine)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        with session_factory() as s:
            from mock_crm.models.company import Company

            if s.query(Company).count() == 0:
                load_seed(s)
                s.commit()
        yield

    app = FastAPI(title="Mock CRM API", version="0.1.0", lifespan=lifespan)

    @app.exception_handler(HTTPException)
    async def http_exception_handler(_: Request, exc: HTTPException):
        if isinstance(exc.detail, dict) and "error" in exc.detail:
            return JSONResponse(status_code=exc.status_code, content=exc.detail)
        code = _default_error_code(exc.status_code)
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": code, "message": str(exc.detail)}},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(_: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content={"error": {"code": "validation_error", "message": str(exc.errors())}},
        )

    get_session = get_session_dep(session_factory)
    admin_dep = bearer_dependency(settings.admin_token)

    app.include_router(make_admin_router(get_session, lambda: settings, admin_dep))

    api_dep = bearer_dependency(settings.mock_api_key)
    app.include_router(make_companies_router(get_session, api_dep))

    from mock_crm.routers.addresses import make_addresses_router
    app.include_router(make_addresses_router(get_session, api_dep))

    from mock_crm.routers.contacts import make_contacts_router
    app.include_router(make_contacts_router(get_session, api_dep))

    from mock_crm.routers.deals import make_deals_router
    app.include_router(make_deals_router(get_session, api_dep))

    app.add_middleware(
        ChaosMiddleware,
        rate_limit_probability=settings.rate_limit_probability,
        error_5xx_probability=settings.error_5xx_probability,
        random_seed=settings.random_seed,
        exempt_paths=settings.chaos_exempt_paths,
        valid_tokens={settings.mock_api_key, settings.admin_token},
    )

    return app


def _default_error_code(status_code: int) -> str:
    mapping = {
        400: "validation_error",
        401: "unauthorized",
        404: "not_found",
        409: "conflict",
        429: "rate_limited",
        502: "upstream_error",
        503: "upstream_error",
        504: "upstream_error",
    }
    return mapping.get(status_code, "error")


def run() -> None:
    import uvicorn

    settings = default_get_settings()
    uvicorn.run("mock_crm.main:build_app", factory=True, host="0.0.0.0", port=settings.port)
