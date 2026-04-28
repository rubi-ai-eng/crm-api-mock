import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

os.environ.setdefault("MOCK_API_KEY", "test-key")
os.environ.setdefault("ADMIN_TOKEN", "admin-test")
os.environ.setdefault("RATE_LIMIT_PROBABILITY", "0")
os.environ.setdefault("ERROR_5XX_PROBABILITY", "0")

from mock_crm.config import Settings  # noqa: E402
from mock_crm.db import make_session_factory  # noqa: E402
from mock_crm.main import build_app  # noqa: E402
from mock_crm.models import Base  # noqa: E402  # side-effect: registers all models


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        mock_api_key="test-key",
        admin_token="admin-test",
        database_url=f"sqlite:///{tmp_path}/test.db",
        rate_limit_probability=0,
        error_5xx_probability=0,
    )  # type: ignore[call-arg]


@pytest.fixture
def app(settings):
    engine = create_engine(
        settings.database_url, future=True, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    session_factory = make_session_factory(engine)
    return build_app(settings=settings, session_factory=session_factory)


@pytest.fixture
def client(app) -> Iterator[TestClient]:
    # Don't enter lifespan context — keep DB empty for tests; admin tests opt-in via /admin/reset
    yield TestClient(app)


@pytest.fixture
def auth_headers() -> dict[str, str]:
    return {"Authorization": "Bearer test-key"}


@pytest.fixture
def admin_headers() -> dict[str, str]:
    return {"Authorization": "Bearer admin-test"}
