"""BDD step definitions implementing shopping_cart.feature via pytest-bdd."""

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from app.services.cart import CartError, add_to_cart
from app.services.catalog import get_product
from app.services.orders import checkout_cart
from app.services.pricing import PricingError

pytestmark = pytest.mark.bdd

scenarios("../features/shopping_cart.feature")


@pytest.fixture()
def bdd_ctx() -> dict:
    return {"user_id": 1, "order": None, "error": None}


@given("a signed-in ShopCart customer")
def signed_in_customer(db_conn, bdd_ctx):
    bdd_ctx["conn"] = db_conn
    bdd_ctx["user_id"] = 1


@when(parsers.parse("the customer adds {qty:d} unit of product {product_id:d} to the cart"))
def add_product_to_cart(bdd_ctx, qty: int, product_id: int):
    add_to_cart(bdd_ctx["conn"], bdd_ctx["user_id"], product_id, qty)


@when(parsers.parse("the customer tries to add {qty:d} unit of out-of-stock product {product_id:d}"))
def try_add_out_of_stock(bdd_ctx, qty: int, product_id: int):
    try:
        add_to_cart(bdd_ctx["conn"], bdd_ctx["user_id"], product_id, qty)
    except CartError as exc:
        bdd_ctx["error"] = str(exc)


@when(parsers.parse('the customer checks out with promo code "{code}" in region "{region}"'))
def checkout_with_promo(bdd_ctx, code: str, region: str):
    bdd_ctx["order"] = checkout_cart(
        bdd_ctx["conn"], bdd_ctx["user_id"], promo_code=code, region=region
    )


@when(parsers.parse('the customer checks out without a promo code in region "{region}"'))
def checkout_without_promo(bdd_ctx, region: str):
    bdd_ctx["order"] = checkout_cart(
        bdd_ctx["conn"], bdd_ctx["user_id"], promo_code=None, region=region
    )


@when(parsers.parse('the customer tries to checkout with promo code "{code}" in region "{region}"'))
def try_checkout_invalid_promo(bdd_ctx, code: str, region: str):
    try:
        bdd_ctx["order"] = checkout_cart(
            bdd_ctx["conn"], bdd_ctx["user_id"], promo_code=code, region=region
        )
    except PricingError as exc:
        bdd_ctx["error"] = str(exc)


@then(parsers.parse("the order is confirmed with subtotal {subtotal:f} and discount {discount:f}"))
def verify_order_subtotal_discount(bdd_ctx, subtotal: float, discount: float):
    order = bdd_ctx["order"]
    assert order is not None
    assert order["status"] == "confirmed"
    assert order["subtotal"] == pytest.approx(subtotal)
    assert order["discount"] == pytest.approx(discount)


@then(parsers.parse("the order shipping is {shipping:f} and total is {total:f}"))
def verify_shipping_and_total(bdd_ctx, shipping: float, total: float):
    order = bdd_ctx["order"]
    assert order["shipping"] == pytest.approx(shipping)
    assert order["total"] == pytest.approx(total)


@then(parsers.parse("the order shipping is {shipping:f} and tax is {tax:f}"))
def verify_shipping_and_tax(bdd_ctx, shipping: float, tax: float):
    order = bdd_ctx["order"]
    assert order["shipping"] == pytest.approx(shipping)
    assert order["tax"] == pytest.approx(tax)


@then(parsers.parse("product {product_id:d} stock decreases to {expected_stock:d}"))
def verify_stock_decreased(bdd_ctx, product_id: int, expected_stock: int):
    product = get_product(bdd_ctx["conn"], product_id)
    assert product is not None
    assert product["stock"] == expected_stock


@then(parsers.parse('the cart operation fails with "{snippet}"'))
@then(parsers.parse('the checkout fails with "{snippet}"'))
def verify_error_snippet(bdd_ctx, snippet: str):
    assert bdd_ctx["error"] is not None
    assert snippet.lower() in bdd_ctx["error"].lower()
