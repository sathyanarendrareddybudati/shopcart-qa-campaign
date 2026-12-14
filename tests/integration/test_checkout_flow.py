"""Integration tests for checkout transactions, stock decrement, and order history."""

import pytest

from app.services.cart import CartError, add_to_cart, get_cart
from app.services.catalog import get_product
from app.services.orders import checkout_cart, get_order_by_id, list_orders
from app.services.pricing import PricingError


@pytest.mark.integration
def test_checkout_decrements_stock_clears_cart_and_persists_order(db_conn):
    add_to_cart(db_conn, user_id=1, product_id=1, quantity=2)  # 2 * 89.99 = 179.98
    order = checkout_cart(db_conn, user_id=1, promo_code="SAVE10", region="EU")

    assert order["status"] == "confirmed"
    assert order["subtotal"] == 179.98
    assert order["discount"] == 18.00
    assert order["shipping"] == 0.0
    assert order["tax"] == 32.40
    assert order["total"] == 194.38
    assert order["promo_code"] == "SAVE10"
    assert len(order["items"]) == 1

    # Stock decremented from 12 -> 10
    product = get_product(db_conn, 1)
    assert product is not None
    assert product["stock"] == 10

    # Cart cleared
    assert get_cart(db_conn, user_id=1)["items"] == []

    # Order retrievable from order history
    history = list_orders(db_conn, user_id=1)
    assert len(history) == 1
    assert history[0]["id"] == order["id"]
    assert get_order_by_id(db_conn, user_id=1, order_id=order["id"]) is not None


@pytest.mark.integration
def test_checkout_empty_cart_raises(db_conn):
    with pytest.raises(CartError, match="empty cart"):
        checkout_cart(db_conn, user_id=1)


@pytest.mark.integration
def test_checkout_detects_stock_drop_and_invalid_promo(db_conn):
    add_to_cart(db_conn, user_id=1, product_id=3, quantity=2)
    # Simulate external stock reduction before checkout
    db_conn.execute("UPDATE products SET stock = 1 WHERE id = 3")
    with pytest.raises(CartError, match="Insufficient stock"):
        checkout_cart(db_conn, user_id=1)

    # Restore stock and test invalid promo does not clear cart or create order
    db_conn.execute("UPDATE products SET stock = 2 WHERE id = 3")
    with pytest.raises(PricingError, match="expired"):
        checkout_cart(db_conn, user_id=1, promo_code="EXPIRED20")
    assert len(get_cart(db_conn, user_id=1)["items"]) == 1
    assert list_orders(db_conn, user_id=1) == []
