def test_reset_requires_admin_token(client):
    r = client.post("/admin/reset")
    assert r.status_code == 401


def test_reset_with_wrong_token(client):
    r = client.post("/admin/reset", headers={"Authorization": "Bearer wrong"})
    assert r.status_code == 401


def test_reset_seeds_db(client, admin_headers, auth_headers):
    body = client.get("/v1/companies", headers=auth_headers).json()
    assert body["data"] == []

    r = client.post("/admin/reset", headers=admin_headers)
    assert r.status_code == 204

    body = client.get("/v1/companies", headers=auth_headers, params={"limit": 200}).json()
    names = {c["name"] for c in body["data"]}
    assert "ACME Corporation, Inc." in names
    assert "Pied Piper" in names


def test_reset_is_idempotent(client, admin_headers, auth_headers):
    client.post("/admin/reset", headers=admin_headers)
    resp1 = client.get("/v1/companies", headers=auth_headers, params={"limit": 200}).json()
    n1 = len(resp1["data"])
    client.post("/admin/reset", headers=admin_headers)
    resp2 = client.get("/v1/companies", headers=auth_headers, params={"limit": 200}).json()
    n2 = len(resp2["data"])
    assert n1 == n2


def test_health_reflects_seed_loaded(client, admin_headers):
    body0 = client.get("/admin/health").json()
    assert body0["seed_loaded"] is False
    client.post("/admin/reset", headers=admin_headers)
    body1 = client.get("/admin/health").json()
    assert body1["seed_loaded"] is True
