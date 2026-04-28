def _company(client, auth):
    return client.post("/v1/companies", headers=auth, json={"name": "Acme"}).json()["id"]


def _contact(client, auth, cid):
    return client.post("/v1/contacts", headers=auth, json={
        "company_id": cid, "first_name": "A", "last_name": "B"
    }).json()["id"]


def _deal(client, auth, name="D", stage="prospect"):
    return client.post(
        "/v1/deals", headers=auth, json={"name": name, "stage": stage}
    ).json()["id"]


def test_create_deal(client, auth_headers):
    r = client.post("/v1/deals", headers=auth_headers, json={
        "name": "Big Deal", "stage": "prospect", "amount": "1000.00", "currency": "USD",
    })
    assert r.status_code == 201
    body = r.json()
    assert body["stage"] == "prospect"
    assert body["contact_ids"] == []


def test_deal_invalid_stage(client, auth_headers):
    r = client.post("/v1/deals", headers=auth_headers, json={"name": "X", "stage": "foo"})
    assert r.status_code == 422


def test_deal_associate_and_disassociate_contact(client, auth_headers):
    cid = _company(client, auth_headers)
    c1 = _contact(client, auth_headers, cid)
    c2 = _contact(client, auth_headers, cid)
    did = _deal(client, auth_headers)

    assert client.post(f"/v1/deals/{did}/contacts/{c1}", headers=auth_headers).status_code == 204
    assert client.post(f"/v1/deals/{did}/contacts/{c2}", headers=auth_headers).status_code == 204

    body = client.get(f"/v1/deals/{did}", headers=auth_headers).json()
    assert set(body["contact_ids"]) == {c1, c2}

    assert client.delete(f"/v1/deals/{did}/contacts/{c1}", headers=auth_headers).status_code == 204
    body = client.get(f"/v1/deals/{did}", headers=auth_headers).json()
    assert body["contact_ids"] == [c2]


def test_deal_associate_unknown_404(client, auth_headers):
    did = _deal(client, auth_headers)
    r = client.post(f"/v1/deals/{did}/contacts/nope", headers=auth_headers)
    assert r.status_code == 404


def test_deal_associate_idempotent(client, auth_headers):
    cid = _company(client, auth_headers)
    contact_id = _contact(client, auth_headers, cid)
    did = _deal(client, auth_headers)
    r1 = client.post(f"/v1/deals/{did}/contacts/{contact_id}", headers=auth_headers)
    r2 = client.post(f"/v1/deals/{did}/contacts/{contact_id}", headers=auth_headers)
    assert r1.status_code == 204
    assert r2.status_code == 204


def test_deal_full_crud(client, auth_headers):
    did = _deal(client, auth_headers)
    r = client.patch(f"/v1/deals/{did}", headers=auth_headers, json={"stage": "qualified"})
    assert r.status_code == 200 and r.json()["stage"] == "qualified"
    assert client.delete(f"/v1/deals/{did}", headers=auth_headers).status_code == 204
    assert client.get(f"/v1/deals/{did}", headers=auth_headers).status_code == 404
