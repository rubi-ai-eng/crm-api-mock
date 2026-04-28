def _company(client, auth):
    return client.post("/v1/companies", headers=auth, json={"name": "Acme"}).json()["id"]


def test_contact_full_crud(client, auth_headers):
    cid = _company(client, auth_headers)
    r = client.post("/v1/contacts", headers=auth_headers, json={
        "company_id": cid, "first_name": "Jane", "last_name": "Doe", "email": "jane@acme.com",
    })
    assert r.status_code == 201
    contact_id = r.json()["id"]

    assert client.get(f"/v1/contacts/{contact_id}", headers=auth_headers).status_code == 200
    r = client.patch(f"/v1/contacts/{contact_id}", headers=auth_headers, json={"title": "CTO"})
    assert r.status_code == 200 and r.json()["title"] == "CTO"
    assert client.delete(f"/v1/contacts/{contact_id}", headers=auth_headers).status_code == 204


def test_contact_invalid_email(client, auth_headers):
    cid = _company(client, auth_headers)
    r = client.post("/v1/contacts", headers=auth_headers, json={
        "company_id": cid, "first_name": "X", "last_name": "Y", "email": "not-an-email",
    })
    assert r.status_code == 422


def test_contact_unknown_company_404(client, auth_headers):
    r = client.post("/v1/contacts", headers=auth_headers, json={
        "company_id": "nope", "first_name": "X", "last_name": "Y",
    })
    assert r.status_code == 404


def test_contact_list_paginated(client, auth_headers):
    cid = _company(client, auth_headers)
    for i in range(3):
        client.post("/v1/contacts", headers=auth_headers, json={
            "company_id": cid, "first_name": f"F{i}", "last_name": "L",
        })
    r1 = client.get("/v1/contacts", headers=auth_headers, params={"limit": 2})
    body = r1.json()
    assert len(body["data"]) == 2 and body["has_more"] is True
