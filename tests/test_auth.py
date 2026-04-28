from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from mock_crm.middleware.auth import bearer_dependency


def _build_app(token: str) -> FastAPI:
    app = FastAPI()
    dep = bearer_dependency(token)

    @app.get("/protected")
    def protected(_: None = Depends(dep)):
        return {"ok": True}

    return app


def test_no_header_returns_401():
    client = TestClient(_build_app("secret"))
    r = client.get("/protected")
    assert r.status_code == 401
    assert r.json()["detail"]["error"]["code"] == "unauthorized"


def test_wrong_token_returns_401():
    client = TestClient(_build_app("secret"))
    r = client.get("/protected", headers={"Authorization": "Bearer nope"})
    assert r.status_code == 401
    assert r.json()["detail"]["error"]["code"] == "unauthorized"


def test_correct_token_passes():
    client = TestClient(_build_app("secret"))
    r = client.get("/protected", headers={"Authorization": "Bearer secret"})
    assert r.status_code == 200
    assert r.json() == {"ok": True}


def test_non_bearer_scheme_rejected():
    client = TestClient(_build_app("secret"))
    r = client.get("/protected", headers={"Authorization": "Basic xyz"})
    assert r.status_code == 401
