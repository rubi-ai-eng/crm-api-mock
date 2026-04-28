def _make_company(client, auth):
    return client.post("/v1/companies", headers=auth, json={"name": "Acme"}).json()["id"]


def test_create_address(client, auth_headers):
    cid = _make_company(client, auth_headers)
    r = client.post(
        "/v1/addresses",
        headers=auth_headers,
        json={"company_id": cid, "line1": "1 Main", "city": "NYC", "country": "US"},
    )
    assert r.status_code == 201
    assert r.json()["country"] == "US"


def test_two_addresses_same_company_409(client, auth_headers):
    cid = _make_company(client, auth_headers)
    payload = {"company_id": cid, "line1": "1", "city": "NYC", "country": "US"}
    assert client.post("/v1/addresses", headers=auth_headers, json=payload).status_code == 201
    r2 = client.post("/v1/addresses", headers=auth_headers, json=payload)
    assert r2.status_code == 409
    assert r2.json()["error"]["code"] == "conflict"


def test_address_unknown_company_404(client, auth_headers):
    r = client.post(
        "/v1/addresses",
        headers=auth_headers,
        json={"company_id": "nope", "line1": "1", "city": "NYC", "country": "US"},
    )
    assert r.status_code == 404


def test_address_full_crud(client, auth_headers):
    cid = _make_company(client, auth_headers)
    aid = client.post(
        "/v1/addresses",
        headers=auth_headers,
        json={"company_id": cid, "line1": "1", "city": "NYC", "country": "US"},
    ).json()["id"]
    assert client.get(f"/v1/addresses/{aid}", headers=auth_headers).status_code == 200
    r = client.patch(f"/v1/addresses/{aid}", headers=auth_headers, json={"city": "Brooklyn"})
    assert r.status_code == 200 and r.json()["city"] == "Brooklyn"
    assert client.delete(f"/v1/addresses/{aid}", headers=auth_headers).status_code == 204
    assert client.get(f"/v1/addresses/{aid}", headers=auth_headers).status_code == 404
