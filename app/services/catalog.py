"""Product catalog service (base implementation before TDD search/filter enhancement)."""

from __future__ import annotations

import sqlite3


def list_products(conn: sqlite3.Connection) -> list[dict]:
    """Return all products ordered by id."""
    rows = conn.execute(
        "SELECT id, name, category, price, stock, description FROM products ORDER BY id ASC"
    ).fetchall()
    return [
        {
            "id": row["id"],
            "name": row["name"],
            "category": row["category"],
            "price": round(float(row["price"]), 2),
            "stock": int(row["stock"]),
            "description": row["description"],
            "low_stock": False,
        }
        for row in rows
    ]


def get_product(conn: sqlite3.Connection, product_id: int) -> dict | None:
    """Return a single product by id or None."""
    row = conn.execute(
        "SELECT id, name, category, price, stock, description FROM products WHERE id = ?",
        (product_id,),
    ).fetchone()
    if row is None:
        return None
    return {
        "id": row["id"],
        "name": row["name"],
        "category": row["category"],
        "price": round(float(row["price"]), 2),
        "stock": int(row["stock"]),
        "description": row["description"],
        "low_stock": False,
    }
