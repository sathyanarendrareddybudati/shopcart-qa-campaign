"""API tests covering Auth, Catalog, Cart, and Order endpoints."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.api
def test_health_and_root_html(client: TestClient):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "service": "shopcart"}

    home = client.get("/")
    assert home.status_code == 200
    assert "ShopCart" in home.text


@pytest.mark.api
def test_register_duplicate_and_login_flow(client: TestClient):
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "student@isep.fr",
            "full_name": "Alice Student",
            "password": "Password123!",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]

    dup = client.post(
        "/api/auth/register",
        json={
            "email": "student@isep.fr",
            "full_name": "Alice Student",
            "password": "Password123!",
        },
    )
    assert dup.status_code == 409

    bad_email = client.post(
        "/api/auth/register",
        json={"email": "notanemail", "full_name": "Bob", "password": "Password123!"},
    )
    assert bad_email.status_code == 422

    bad_login = client.post(
        "/api/auth/login",
        json={"email": "student@isep.fr", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "student@isep.fr"


@pytest.mark.api
def test_protected_endpoints_require_valid_bearer_token(client: TestClient):
    assert client.get("/api/cart").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer bad.token"}).status_code == 401


@pytest.mark.api
def test_products_filtering_and_detail_endpoints(client: TestClient):
    all_items = client.get("/api/products")
    assert all_items.status_code == 200
    assert len(all_items.json()) == 8

    filtered = client.get("/api/products", params={"category": "Audio", "max_price": 100})
    assert filtered.status_code == 200
    assert [p["name"] for p in filtered.json()] == ["Studio Microphone"]

    detail = client.get("/api/products/3")
    assert detail.status_code == 200
    assert detail.json()["low_stock"] is True

    missing = client.get("/api/products/9999")
    assert missing.status_code == 404


@pytest.mark.api
def test_cart_crud_and_checkout_api_flow(client: TestClient, auth_headers: dict[str, str]):
    # Add item
    res = client.post(
        "/api/cart/items",
        json={"product_id": 2, "quantity": 2},
        headers=auth_headers,
    )
    assert res.status_code == 200
    assert res.json()["item_count"] == 2
    assert res.json()["subtotal"] == 69.0

    # Update quantity
    upd = client.put(
        "/api/cart/items/2",
        json={"quantity": 1},
        headers=auth_headers,
    )
    assert upd.status_code == 200
    assert upd.json()["subtotal"] == 34.5

    # Invalid promo fails with 400
    bad_checkout = client.post(
        "/api/orders/checkout",
        json={"promo_code": "EXPIRED20", "region": "EU"},
        headers=auth_headers,
    )
    assert bad_checkout.status_code == 400

    # Valid checkout succeeds
    ok_checkout = client.post(
        "/api/orders/checkout",
        json={"promo_code": "SAVE10", "region": "US"},
        headers=auth_headers,
    )
    assert ok_checkout.status_code == 201
    order = ok_checkout.json()
    assert order["promo_code"] == "SAVE10"
    assert order["discount"] == 3.45
    assert order["shipping"] == 5.99
    assert order["tax"] == 2.48
    assert order["total"] == 39.52

    # Order list & detail
    orders = client.get("/api/orders", headers=auth_headers)
    assert orders.status_code == 200
    assert len(orders.json()) == 1

    order_detail = client.get(f"/api/orders/{order['id']}", headers=auth_headers)
    assert order_detail.status_code == 200
    assert client.get("/api/orders/9999", headers=auth_headers).status_code == 404
