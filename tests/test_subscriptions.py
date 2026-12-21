def test_create_subscription(client, auth_headers):
    response = client.post(
        "/subscriptions/",
        headers=auth_headers,
        json={
            "name": "Netflix Premium",
            "billing_cycle": "monthly",
            "amount": "649.00",
            "currency": "INR",
            "start_date": "2026-12-01",
            "next_billing_date": "2027-01-01",
            "valid_until": None
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Netflix Premium"
    assert response.json()["amount"] == "649.00" or response.json()["amount"] == 649.0
    assert response.json()["status"] == "active"

def test_get_subscriptions(client, auth_headers):
    client.post(
        "/subscriptions/",
        headers=auth_headers,
        json={
            "name": "Netflix Premium",
            "billing_cycle": "monthly",
            "amount": "649.00",
            "currency": "INR",
            "start_date": "2026-12-01",
            "next_billing_date": "2027-01-01"
        }
    )

    response = client.get(
        "/subscriptions/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Netflix Premium"

def test_user_cannot_access_another_users_subscription(client, auth_headers):
    # User 1 creates a subscription
    create_response = client.post(
        "/subscriptions/",
        headers=auth_headers,
        json={
            "name": "Netflix Premium",
            "billing_cycle": "monthly",
            "amount": "649.00",
            "currency": "INR",
            "start_date": "2026-12-01"
        }
    )

    subscription_id = create_response.json()["id"]

    # User 2 registers and logs in
    client.post("/auth/register", json={
        "username": "anotheruser",
        "email": "another@example.com",
        "password": "testpassword123"
    })

    login_response = client.post("/auth/login", json={
        "email": "another@example.com",
        "password": "testpassword123"
    })

    another_token = login_response.json()["access_token"]
    another_headers = {"Authorization": f"Bearer {another_token}"}

    # User 2 tries to access User 1's subscription
    response = client.get(
        f"/subscriptions/{subscription_id}",
        headers=another_headers
    )

    assert response.status_code == 404

def test_update_subscription(client, auth_headers):
    create_response = client.post(
        "/subscriptions/",
        headers=auth_headers,
        json={
            "name": "Netflix Premium",
            "billing_cycle": "monthly",
            "amount": "649.00",
            "currency": "INR",
            "start_date": "2026-12-01"
        }
    )

    subscription_id = create_response.json()["id"]

    response = client.patch(
        f"/subscriptions/{subscription_id}",
        headers=auth_headers,
        json={"amount": "799.00"}
    )

    assert response.status_code == 200
    assert response.json()["amount"] == "799.00" or response.json()["amount"] == 799.0

def test_delete_subscription(client, auth_headers):
    create_response = client.post(
        "/subscriptions/",
        headers=auth_headers,
        json={
            "name": "Netflix Premium",
            "billing_cycle": "monthly",
            "amount": "649.00",
            "currency": "INR",
            "start_date": "2026-12-01"
        }
    )

    subscription_id = create_response.json()["id"]

    response = client.delete(
        f"/subscriptions/{subscription_id}",
        headers=auth_headers
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/subscriptions/{subscription_id}",
        headers=auth_headers
    )

    assert get_response.status_code == 404

def test_spending_summary(client, auth_headers):
    client.post(
        "/subscriptions/",
        headers=auth_headers,
        json={
            "name": "Netflix",
            "billing_cycle": "monthly",
            "amount": "600.00",
            "currency": "INR",
            "start_date": "2026-12-01"
        }
    )

    client.post(
        "/subscriptions/",
        headers=auth_headers,
        json={
            "name": "Amazon Prime",
            "billing_cycle": "yearly",
            "amount": "1200.00",
            "currency": "INR",
            "start_date": "2026-12-01"
        }
    )

    response = client.get(
        "/subscriptions/summary",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["monthly_spending"] == '700.00'
    assert response.json()["yearly_spending"] == '8400.00'
