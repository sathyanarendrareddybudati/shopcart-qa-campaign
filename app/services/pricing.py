"""Pricing service with promo code validation, shipping, and regional tax."""

from __future__ import annotations

import sqlite3
from datetime import date


class PricingError(ValueError):
    """Raised when promo code or region validation fails."""


def _fetch_valid_promo(
    conn: sqlite3.Connection,
    promo_code: str,
    subtotal: float,
    today: date | None = None,
) -> sqlite3.Row:
    """Lookup and validate a promo code row against active status, expiry, and minimum spend."""
    code = promo_code.strip().upper()
    if not code:
        raise PricingError("Promo code cannot be blank.")

    row = conn.execute(
        "SELECT code, discount_type, value, min_subtotal, expires_at, active FROM promo_codes WHERE code = ?",
        (code,),
    ).fetchone()
    if row is None:
        raise PricingError(f"Unknown promo code: {code}")
    if int(row["active"]) != 1:
        raise PricingError(f"Promo code {code} is inactive.")

    expiry = date.fromisoformat(row["expires_at"])
    if expiry < (today or date.today()):
        raise PricingError(f"Promo code {code} has expired.")

    min_sub = float(row["min_subtotal"])
    if subtotal < min_sub:
        raise PricingError(f"Promo code {code} requires a minimum subtotal of €{min_sub:.2f}.")
    return row


def apply_promo_code(
    conn: sqlite3.Connection,
    subtotal: float,
    promo_code: str,
    today: date | None = None,
) -> tuple[float, str]:
    """Validate promo_code and return (discount_amount, normalized_code)."""
    row = _fetch_valid_promo(conn, promo_code, subtotal, today=today)
    value = float(row["value"])
    raw_discount = subtotal * (value / 100.0) if row["discount_type"] == "percent" else value
    discount = round(min(raw_discount, subtotal), 2)
    return discount, str(row["code"])


def calculate_shipping(taxable_amount: float) -> float:
    """Return 0.00 when empty or >= 50.00, else 5.99 flat shipping."""
    if taxable_amount <= 0:
        return 0.0
    if taxable_amount >= 50.0:
        return 0.0
    return 5.99


def calculate_tax(taxable_amount: float, region: str = "EU") -> float:
    """Compute regional tax on the discounted subtotal."""
    reg = region.strip().upper()
    if reg == "EU" or reg == "UK":
        rate = 0.20
    elif reg == "US":
        rate = 0.08
    else:
        raise PricingError(f"Unsupported region: {region}")
    return round(max(taxable_amount, 0.0) * rate, 2)


def calculate_order_totals(
    conn: sqlite3.Connection,
    subtotal: float,
    promo_code: str | None = None,
    region: str = "EU",
) -> dict:
    """Calculate order totals including promo discount, shipping, and regional tax."""
    clean_subtotal = round(float(subtotal), 2)
    discount = 0.0
    applied_code = None
    if promo_code and promo_code.strip():
        discount, applied_code = apply_promo_code(conn, clean_subtotal, promo_code)

    discounted_subtotal = round(max(clean_subtotal - discount, 0.0), 2)
    shipping = calculate_shipping(discounted_subtotal)
    tax = calculate_tax(discounted_subtotal, region)
    total = round(discounted_subtotal + shipping + tax, 2)
    return {
        "subtotal": clean_subtotal,
        "discount": discount,
        "shipping": shipping,
        "tax": tax,
        "total": total,
        "promo_code": applied_code,
    }
