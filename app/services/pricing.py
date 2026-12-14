"""Pricing service (base implementation before TDD promo & shipping/tax features)."""

from __future__ import annotations

import sqlite3


class PricingError(ValueError):
    """Raised when promo code validation fails."""


def calculate_order_totals(
    conn: sqlite3.Connection,
    subtotal: float,
    promo_code: str | None = None,
    region: str = "EU",
) -> dict:
    """Base pricing calculation returning subtotal and total."""
    clean_subtotal = round(float(subtotal), 2)
    return {
        "subtotal": clean_subtotal,
        "discount": 0.0,
        "shipping": 0.0,
        "tax": 0.0,
        "total": clean_subtotal,
        "promo_code": None,
    }
