"""Unit tests for cart operations and stock validation (TC-006 to TC-011)."""

import pytest

from app.services.cart import (
    CartError,
    add_to_cart,
    compute_cart_totals,
    get_cart,
    remove_from_cart,
    update_cart_item,
)


@pytest.mark.unit
def test_compute_cart_totals():
    items = [
        {"unit_price": 19.99, "quantity": 2},
        {"unit_price": 34.50, "quantity": 1},
    ]
    count, subtotal = compute_cart_totals(items)
    assert count == 3
    assert subtotal == 74.48


@pytest.mark.unit
def test_add_to_cart_and_increment(db_conn):
    cart = add_to_cart(db_conn, user_id=1, product_id=1, quantity=2)
    assert cart["item_count"] == 2
    assert cart["subtotal"] == 179.98

    cart = add_to_cart(db_conn, user_id=1, product_id=1, quantity=1)
    assert cart["item_count"] == 3
    assert cart["items"][0]["quantity"] == 3


@pytest.mark.unit
def test_add_to_cart_rejects_out_of_stock_or_excess_quantity(db_conn):
    # Product 7 (Webcam 1080p) has stock=0
    with pytest.raises(CartError, match="out of stock"):
        add_to_cart(db_conn, user_id=1, product_id=7, quantity=1)

    # Product 3 (USB-C Hub) has stock=2
    with pytest.raises(CartError, match="exceeds available stock"):
        add_to_cart(db_conn, user_id=1, product_id=3, quantity=3)


@pytest.mark.unit
def test_add_to_cart_rejects_invalid_quantity_or_missing_product(db_conn):
    with pytest.raises(CartError, match="greater than zero"):
        add_to_cart(db_conn, user_id=1, product_id=1, quantity=0)

    with pytest.raises(CartError, match="Product not found"):
        add_to_cart(db_conn, user_id=1, product_id=999, quantity=1)


@pytest.mark.unit
def test_update_cart_item_quantity_and_zero_removes(db_conn):
    add_to_cart(db_conn, user_id=1, product_id=2, quantity=2)
    cart = update_cart_item(db_conn, user_id=1, product_id=2, quantity=4)
    assert cart["items"][0]["quantity"] == 4
    assert cart["subtotal"] == 138.00

    cart = update_cart_item(db_conn, user_id=1, product_id=2, quantity=0)
    assert cart["items"] == []
    assert cart["item_count"] == 0


@pytest.mark.unit
def test_update_cart_item_rejects_negative_or_missing(db_conn):
    with pytest.raises(CartError, match="cannot be negative"):
        update_cart_item(db_conn, user_id=1, product_id=1, quantity=-1)

    with pytest.raises(CartError, match="not found in cart"):
        update_cart_item(db_conn, user_id=1, product_id=1, quantity=2)


@pytest.mark.unit
def test_remove_from_cart(db_conn):
    add_to_cart(db_conn, user_id=1, product_id=1, quantity=1)
    cart = remove_from_cart(db_conn, user_id=1, product_id=1)
    assert cart["items"] == []
    assert get_cart(db_conn, user_id=1)["item_count"] == 0

    with pytest.raises(CartError, match="not found in cart"):
        remove_from_cart(db_conn, user_id=1, product_id=1)
