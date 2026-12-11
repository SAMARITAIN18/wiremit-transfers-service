def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_transfer_calculates_fee_and_total(client):
    response = client.post("/transfers", json={
        "customerId": 1, "recipientId": 1, "amount": "100.00"
    })
    assert response.status_code == 201
    body = response.json()
    assert body["amount"] == "100.00"
    assert body["fee"] == "3.00"
    assert body["total"] == "103.00"
    assert body["status"] == "PENDING"


def test_create_transfer_rejects_invalid_amount(client):
    response = client.post("/transfers", json={
        "customerId": 1, "recipientId": 1, "amount": "9.99"
    })
    assert response.status_code == 422


def test_create_transfer_rejects_recipient_owned_by_another_customer(client):
    response = client.post("/transfers", json={
        "customerId": 1, "recipientId": 2, "amount": "10.00"
    })
    assert response.status_code == 400


def test_get_missing_transfer_returns_404(client):
    assert client.get("/transfers/999").status_code == 404


def test_cancel_pending_transfer_and_reject_second_cancel(client):
    created = client.post("/transfers", json={
        "customerId": 1, "recipientId": 1, "amount": "50.00"
    })
    transfer_id = created.json()["id"]
    cancelled = client.patch(f"/transfers/{transfer_id}/cancel")
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "CANCELLED"
    assert client.patch(f"/transfers/{transfer_id}/cancel").status_code == 409


def test_list_customer_transfers_with_status_filter(client):
    client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": "10.00"})
    response = client.get("/customers/1/transfers?status=PENDING")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "PENDING"
