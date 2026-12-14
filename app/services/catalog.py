"""Product catalog service with search, filtering, and low-stock indicators."""

from __future__ import annotations

import sqlite3

LOW_STOCK_THRESHOLD = 3


def list_products(
    conn: sqlite3.Connection,
    q: str | None = None,
    category: str | None = None,
    max_price: float | None = None,
) -> list[dict]:
    """Return products optionally filtered by keyword, category, and max price."""
    clauses = []
    params: list[object] = []

    if q and q.strip():
        pattern = f"%{q.strip()}%"
        clauses.append("(LOWER(name) LIKE LOWER(?) OR LOWER(description) LIKE LOWER(?))")
        params.extend([pattern, pattern])

    if category and category.strip():
        clauses.append("LOWER(category) = LOWER(?)")
        params.append(category.strip())

    if max_price is not None:
        clauses.append("price <= ?")
        params.append(float(max_price))

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(
        f"SELECT id, name, category, price, stock, description FROM products {where_sql} ORDER BY id ASC",
        params,
    ).fetchall()

    result = []
    for row in rows:
        stock = int(row["stock"])
        result.append(
            {
                "id": row["id"],
                "name": row["name"],
                "category": row["category"],
                "price": round(float(row["price"]), 2),
                "stock": stock,
                "description": row["description"],
                "low_stock": 0 < stock <= LOW_STOCK_THRESHOLD,
            }
        )
    return result


def get_product(conn: sqlite3.Connection, product_id: int) -> dict | None:
    """Return a single product by id or None."""
    row = conn.execute(
        "SELECT id, name, category, price, stock, description FROM products WHERE id = ?",
        (product_id,),
    ).fetchone()
    if row is None:
        return None
    stock = int(row["stock"])
    return {
        "id": row["id"],
        "name": row["name"],
        "category": row["category"],
        "price": round(float(row["price"]), 2),
        "stock": stock,
        "description": row["description"],
        "low_stock": 0 < stock <= LOW_STOCK_THRESHOLD,
    }
