import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from mock_crm.config import Settings
from mock_crm.db import make_session_factory
from mock_crm.main import build_app
from mock_crm.models.base import Base


def _build(settings: Settings) -> TestClient:
    engine = create_engine(
        settings.database_url, future=True, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    sf = make_session_factory(engine)
    app = build_app(settings=settings, session_factory=sf)
    return TestClient(app)


@pytest.fixture
def chaos_settings(tmp_path) -> Settings:
    return Settings(
        mock_api_key="k", admin_token="a",
        database_url=f"sqlite:///{tmp_path}/c.db",
        rate_limit_probability=1.0,
        error_5xx_probability=0.0,
        random_seed=1,
    )  # type: ignore[call-arg]


def test_rate_limit_forced(chaos_settings):
    client = _build(chaos_settings)
    r = client.get("/v1/companies", headers={"Authorization": "Bearer k"})
    assert r.status_code == 429
    assert "Retry-After" in r.headers
    assert int(r.headers["Retry-After"]) >= 1
    assert r.json()["error"]["code"] == "rate_limited"


def test_5xx_forced(tmp_path):
    s = Settings(
        mock_api_key="k", admin_token="a",
        database_url=f"sqlite:///{tmp_path}/c.db",
        rate_limit_probability=0.0,
        error_5xx_probability=1.0,
        random_seed=1,
    )  # type: ignore[call-arg]
    client = _build(s)
    r = client.get("/v1/companies", headers={"Authorization": "Bearer k"})
    assert r.status_code in (502, 503, 504)
    assert r.json()["error"]["code"] == "upstream_error"


def test_chaos_skips_admin_paths(chaos_settings):
    client = _build(chaos_settings)
    r = client.get("/admin/health")
    assert r.status_code == 200


def test_unauthenticated_returns_401_not_429(chaos_settings):
    """Spec §6: auth runs before chaos. With chaos forced on but no token,
    we should see 401 (auth) — NOT 429 (chaos)."""
    client = _build(chaos_settings)
    r = client.get("/v1/companies")
    assert r.status_code == 401
    r2 = client.get("/v1/companies", headers={"Authorization": "Bearer wrong"})
    assert r2.status_code == 401


def test_chaos_skips_docs(chaos_settings):
    client = _build(chaos_settings)
    r = client.get("/docs")
    assert r.status_code == 200


def test_chaos_zero_disabled(tmp_path):
    s = Settings(
        mock_api_key="k", admin_token="a",
        database_url=f"sqlite:///{tmp_path}/c.db",
        rate_limit_probability=0.0,
        error_5xx_probability=0.0,
    )  # type: ignore[call-arg]
    client = _build(s)
    for _ in range(5):
        r = client.get("/v1/companies", headers={"Authorization": "Bearer k"})
        assert r.status_code == 200
