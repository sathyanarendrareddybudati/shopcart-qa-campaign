"""Checkout and order history service."""

from __future__ import annotations

import sqlite3

from app.services.cart import CartError, get_cart
from app.services.pricing import calculate_order_totals


def checkout_cart(
    conn: sqlite3.Connection,
    user_id: int,
    promo_code: str | None = None,
    region: str = "EU",
) -> dict:
    """Validate stock, create order, decrement product stock, and clear cart."""
    cart = get_cart(conn, user_id)
    if not cart["items"]:
        raise CartError("Cannot checkout an empty cart.", status_code=400)

    for item in cart["items"]:
        if item["quantity"] > item["available_stock"]:
            raise CartError(
                f"Insufficient stock for {item['name']} (available: {item['available_stock']}).",
                status_code=400,
            )

    totals = calculate_order_totals(
        conn,
        subtotal=cart["subtotal"],
        promo_code=promo_code,
        region=region,
    )

    cur = conn.execute(
        """
        INSERT INTO orders (user_id, subtotal, discount, shipping, tax, total, promo_code, region, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'confirmed')
        """,
        (
            user_id,
            totals["subtotal"],
            totals["discount"],
            totals["shipping"],
            totals["tax"],
            totals["total"],
            totals["promo_code"],
            region.upper(),
        ),
    )
    order_id = cur.lastrowid

    for item in cart["items"]:
        conn.execute(
            """
            INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity, line_total)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                order_id,
                item["product_id"],
                item["name"],
                item["unit_price"],
                item["quantity"],
                item["line_total"],
            ),
        )
        conn.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ?",
            (item["quantity"], item["product_id"]),
        )

    conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))
    return get_order_by_id(conn, user_id, order_id)


def get_order_by_id(conn: sqlite3.Connection, user_id: int, order_id: int) -> dict | None:
    """Return a single order belonging to user_id."""
    order = conn.execute(
        """
        SELECT id, subtotal, discount, shipping, tax, total, promo_code, region, status, created_at
        FROM orders
        WHERE id = ? AND user_id = ?
        """,
        (order_id, user_id),
    ).fetchone()
    if order is None:
        return None

    item_rows = conn.execute(
        """
        SELECT product_id, product_name, unit_price, quantity, line_total
        FROM order_items
        WHERE order_id = ?
        ORDER BY id ASC
        """,
        (order_id,),
    ).fetchall()

    return {
        "id": int(order["id"]),
        "subtotal": round(float(order["subtotal"]), 2),
        "discount": round(float(order["discount"]), 2),
        "shipping": round(float(order["shipping"]), 2),
        "tax": round(float(order["tax"]), 2),
        "total": round(float(order["total"]), 2),
        "promo_code": order["promo_code"],
        "region": order["region"],
        "status": order["status"],
        "created_at": str(order["created_at"]),
        "items": [
            {
                "product_id": int(r["product_id"]),
                "product_name": r["product_name"],
                "unit_price": round(float(r["unit_price"]), 2),
                "quantity": int(r["quantity"]),
                "line_total": round(float(r["line_total"]), 2),
            }
            for r in item_rows
        ],
    }


def list_orders(conn: sqlite3.Connection, user_id: int) -> list[dict]:
    """Return all orders for user_id, newest first."""
    rows = conn.execute(
        "SELECT id FROM orders WHERE user_id = ? ORDER BY id DESC",
        (user_id,),
    ).fetchall()
    return [get_order_by_id(conn, user_id, int(row["id"])) for row in rows]
