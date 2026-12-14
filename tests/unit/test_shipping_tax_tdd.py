"""TDD Feature 2: Tiered Shipping & Regional Tax Calculator tests (TC-018 to TC-020)."""

import pytest

from app.services.pricing import (
    PricingError,
    calculate_order_totals,
    calculate_shipping,
    calculate_tax,
)


@pytest.mark.unit
def test_tiered_shipping_threshold():
    assert calculate_shipping(0.0) == 0.0
    assert calculate_shipping(49.99) == 5.99
    assert calculate_shipping(50.00) == 0.0
    assert calculate_shipping(120.00) == 0.0


@pytest.mark.unit
def test_regional_tax_rates_and_rounding():
    assert calculate_tax(100.00, "EU") == 20.00
    assert calculate_tax(100.00, "uk") == 20.00
    assert calculate_tax(100.00, "US") == 8.00
    assert calculate_tax(33.33, "US") == 2.67


@pytest.mark.unit
def test_unsupported_region_raises_pricing_error():
    with pytest.raises(PricingError, match="Unsupported region"):
        calculate_tax(50.00, "JP")


@pytest.mark.unit
def test_calculate_order_totals_combines_promo_shipping_and_tax(db_conn):
    # Subtotal 50.00 - SAVE10 (5.00) = 45.00 -> below 50 threshold so shipping = 5.99
    # Tax (EU 20% of 45.00) = 9.00 -> Total = 45.00 + 5.99 + 9.00 = 59.99
    totals = calculate_order_totals(db_conn, subtotal=50.00, promo_code="SAVE10", region="EU")
    assert totals == {
        "subtotal": 50.00,
        "discount": 5.00,
        "shipping": 5.99,
        "tax": 9.00,
        "total": 59.99,
        "promo_code": "SAVE10",
    }
