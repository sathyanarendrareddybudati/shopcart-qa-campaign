"""Shopping cart operations and stock validation."""

from __future__ import annotations

import sqlite3


class CartError(ValueError):
    """Raised when a cart operation violates business or stock rules."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


def compute_cart_totals(items: list[dict]) -> tuple[int, float]:
    """Compute total item count and rounded subtotal from cart line items."""
    item_count = sum(int(item["quantity"]) for item in items)
    subtotal = round(sum(float(item["unit_price"]) * int(item["quantity"]) for item in items), 2)
    return item_count, subtotal


def get_cart(conn: sqlite3.Connection, user_id: int) -> dict:
    """Return the user's cart items, total item count, and subtotal."""
    rows = conn.execute(
        """
        SELECT ci.product_id, p.name, p.price AS unit_price, ci.quantity, p.stock AS available_stock
        FROM cart_items ci
        JOIN products p ON p.id = ci.product_id
        WHERE ci.user_id = ?
        ORDER BY ci.id ASC
        """,
        (user_id,),
    ).fetchall()

    items = []
    for row in rows:
        unit_price = round(float(row["unit_price"]), 2)
        qty = int(row["quantity"])
        items.append(
            {
                "product_id": int(row["product_id"]),
                "name": row["name"],
                "unit_price": unit_price,
                "quantity": qty,
                "line_total": round(unit_price * qty, 2),
                "available_stock": int(row["available_stock"]),
            }
        )

    item_count, subtotal = compute_cart_totals(items)
    return {"items": items, "item_count": item_count, "subtotal": subtotal}


def add_to_cart(conn: sqlite3.Connection, user_id: int, product_id: int, quantity: int) -> dict:
    """Add quantity of product to cart, enforcing positive quantity and stock limits."""
    if quantity <= 0:
        raise CartError("Quantity must be greater than zero.", status_code=400)

    product = conn.execute(
        "SELECT id, name, stock FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if product is None:
        raise CartError("Product not found.", status_code=404)

    existing = conn.execute(
        "SELECT quantity FROM cart_items WHERE user_id = ? AND product_id = ?",
        (user_id, product_id),
    ).fetchone()
    new_qty = quantity + (int(existing["quantity"]) if existing else 0)

    if int(product["stock"]) == 0:
        raise CartError(f"{product['name']} is currently out of stock.", status_code=400)
    if new_qty > int(product["stock"]):
        raise CartError(
            f"Requested quantity ({new_qty}) exceeds available stock ({product['stock']}).",
            status_code=400,
        )

    if existing:
        conn.execute(
            "UPDATE cart_items SET quantity = ? WHERE user_id = ? AND product_id = ?",
            (new_qty, user_id, product_id),
        )
    else:
        conn.execute(
            "INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?)",
            (user_id, product_id, new_qty),
        )

    return get_cart(conn, user_id)


def update_cart_item(conn: sqlite3.Connection, user_id: int, product_id: int, quantity: int) -> dict:
    """Update item quantity in cart, or remove item if quantity is 0."""
    if quantity < 0:
        raise CartError("Quantity cannot be negative.", status_code=400)

    existing = conn.execute(
        "SELECT id FROM cart_items WHERE user_id = ? AND product_id = ?",
        (user_id, product_id),
    ).fetchone()
    if existing is None:
        raise CartError("Item not found in cart.", status_code=404)

    if quantity == 0:
        conn.execute(
            "DELETE FROM cart_items WHERE user_id = ? AND product_id = ?",
            (user_id, product_id),
        )
        return get_cart(conn, user_id)

    product = conn.execute(
        "SELECT stock FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if product is None or quantity > int(product["stock"]):
        available = int(product["stock"]) if product else 0
        raise CartError(
            f"Requested quantity ({quantity}) exceeds available stock ({available}).",
            status_code=400,
        )

    conn.execute(
        "UPDATE cart_items SET quantity = ? WHERE user_id = ? AND product_id = ?",
        (quantity, user_id, product_id),
    )
    return get_cart(conn, user_id)


def remove_from_cart(conn: sqlite3.Connection, user_id: int, product_id: int) -> dict:
    """Remove an item from the user's cart."""
    cur = conn.execute(
        "DELETE FROM cart_items WHERE user_id = ? AND product_id = ?",
        (user_id, product_id),
    )
    if cur.rowcount == 0:
        raise CartError("Item not found in cart.", status_code=404)
    return get_cart(conn, user_id)
