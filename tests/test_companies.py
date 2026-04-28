def test_create_company_201(client, auth_headers):
    r = client.post(
        "/v1/companies", headers=auth_headers, json={"name": "Acme", "domain": "acme.com"}
    )
    assert r.status_code == 201
    body = r.json()
    assert body["name"] == "Acme"
    assert body["domain"] == "acme.com"
    assert body["id"]
    assert body["deleted_at"] is None


def test_create_company_validation(client, auth_headers):
    r = client.post("/v1/companies", headers=auth_headers, json={"name": ""})
    assert r.status_code == 422


def test_get_company(client, auth_headers):
    cid = client.post("/v1/companies", headers=auth_headers, json={"name": "Acme"}).json()["id"]
    r = client.get(f"/v1/companies/{cid}", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["id"] == cid


def test_get_company_404(client, auth_headers):
    r = client.get("/v1/companies/does-not-exist", headers=auth_headers)
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "not_found"


def test_patch_company_partial(client, auth_headers):
    cid = client.post("/v1/companies", headers=auth_headers, json={"name": "A"}).json()["id"]
    r = client.patch(f"/v1/companies/{cid}", headers=auth_headers, json={"domain": "a.com"})
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "A"
    assert body["domain"] == "a.com"


def test_delete_company_soft(client, auth_headers):
    cid = client.post("/v1/companies", headers=auth_headers, json={"name": "A"}).json()["id"]
    r = client.delete(f"/v1/companies/{cid}", headers=auth_headers)
    assert r.status_code == 204
    assert client.get(f"/v1/companies/{cid}", headers=auth_headers).status_code == 404
    r2 = client.get(
        f"/v1/companies/{cid}",
        params={"include_deleted": "true"},
        headers=auth_headers,
    )
    assert r2.status_code == 200
    assert r2.json()["deleted_at"] is not None


def test_list_paginates(client, auth_headers):
    for i in range(3):
        client.post("/v1/companies", headers=auth_headers, json={"name": f"C{i}"})
    r1 = client.get("/v1/companies", headers=auth_headers, params={"limit": 2})
    body1 = r1.json()
    assert len(body1["data"]) == 2
    assert body1["has_more"] is True
    r2 = client.get(
        "/v1/companies",
        headers=auth_headers,
        params={"limit": 2, "cursor": body1["next_cursor"]},
    )
    body2 = r2.json()
    assert len(body2["data"]) == 1
    assert body2["has_more"] is False
    assert body2["next_cursor"] is None


def test_list_excludes_deleted_by_default(client, auth_headers):
    cid = client.post("/v1/companies", headers=auth_headers, json={"name": "X"}).json()["id"]
    client.delete(f"/v1/companies/{cid}", headers=auth_headers)
    body = client.get("/v1/companies", headers=auth_headers).json()
    assert all(c["id"] != cid for c in body["data"])
    body2 = client.get(
        "/v1/companies", headers=auth_headers, params={"include_deleted": "true"}
    ).json()
    assert any(c["id"] == cid for c in body2["data"])


def test_list_requires_auth(client):
    r = client.get("/v1/companies")
    assert r.status_code == 401
