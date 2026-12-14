"""TDD Feature 1: Promo / Discount Code Engine tests (TC-014 to TC-017)."""

import pytest

from app.services.pricing import PricingError, apply_promo_code


@pytest.mark.unit
def test_apply_percentage_promo_code(db_conn):
    discount, normalized = apply_promo_code(db_conn, subtotal=100.00, promo_code="save10 ")
    assert normalized == "SAVE10"
    assert discount == 10.00


@pytest.mark.unit
def test_apply_fixed_promo_code(db_conn):
    discount, normalized = apply_promo_code(db_conn, subtotal=80.00, promo_code="FLAT15")
    assert normalized == "FLAT15"
    assert discount == 15.00


@pytest.mark.unit
def test_apply_promo_caps_discount_at_subtotal(db_conn):
    db_conn.execute(
        "INSERT INTO promo_codes (code, discount_type, value, min_subtotal, expires_at, active) "
        "VALUES ('BIG50', 'fixed', 50.0, 0.0, '2028-12-31', 1)"
    )
    discount, _ = apply_promo_code(db_conn, subtotal=30.00, promo_code="BIG50")
    assert discount == 30.00


@pytest.mark.unit
def test_apply_promo_rejects_expired_disabled_unknown_and_below_min(db_conn):
    with pytest.raises(PricingError, match="expired"):
        apply_promo_code(db_conn, subtotal=50.00, promo_code="EXPIRED20")

    with pytest.raises(PricingError, match="inactive"):
        apply_promo_code(db_conn, subtotal=50.00, promo_code="DISABLED5")

    with pytest.raises(PricingError, match="Unknown promo code"):
        apply_promo_code(db_conn, subtotal=50.00, promo_code="NOPE99")

    with pytest.raises(PricingError, match="minimum subtotal"):
        apply_promo_code(db_conn, subtotal=40.00, promo_code="FLAT15")
