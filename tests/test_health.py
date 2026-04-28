def test_health_no_auth_required(client):
    r = client.get("/admin/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "seed_loaded" in body
    assert "db_size_bytes" in body


def test_root_404(client):
    r = client.get("/")
    assert r.status_code == 404
