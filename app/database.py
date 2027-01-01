"""SQLite database setup, schema initialization, and deterministic seed data."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.auth import hash_password

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "shopcart.db"

SEED_PRODUCTS = [
    ("Mechanical Keyboard", "Electronics", 89.99, 12, "Compact 75% tactile mechanical keyboard"),
    ("Wireless Mouse", "Electronics", 34.50, 20, "Ergonomic 2.4GHz wireless mouse with USB-C"),
    ("USB-C Hub", "Accessories", 29.00, 2, "6-in-1 aluminum USB-C hub with HDMI and PD"),
    ("Laptop Stand", "Accessories", 42.00, 8, "Foldable anodized aluminum laptop riser"),
    ("Noise-Canceling Headphones", "Audio", 149.00, 5, "Over-ear Bluetooth ANC headphones"),
    ("Desk Mat XL", "Accessories", 19.99, 15, "Water-resistant stitched microfiber desk mat"),
    ("Webcam 1080p", "Electronics", 54.99, 0, "Full HD autofocus webcam with privacy shutter"),
    ("Studio Microphone", "Audio", 79.00, 3, "Cardioid USB condenser mic for calls and streaming"),
]

SEED_PROMO_CODES = [
    ("SAVE10", "percent", 10.0, 20.0, "2028-12-31", 1),
    ("FLAT15", "fixed", 15.0, 60.0, "2028-12-31", 1),
    ("EXPIRED20", "percent", 20.0, 0.0, "2020-01-01", 1),
    ("DISABLED5", "fixed", 5.0, 0.0, "2028-12-31", 0),
]


def get_db_path() -> str:
    """Return the active SQLite database path from env or default."""
    return os.environ.get("SHOPCART_DB_PATH", str(DEFAULT_DB_PATH))


@contextmanager
def get_connection(db_path: str | None = None) -> Iterator[sqlite3.Connection]:
    """Yield a configured SQLite connection that commits or rolls back cleanly."""
    conn = sqlite3.connect(db_path or get_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: str | None = None, seed: bool = True) -> None:
    """Create tables if needed and seed default catalog, promo codes, and demo user."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL CHECK (price >= 0),
                stock INTEGER NOT NULL CHECK (stock >= 0),
                description TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS cart_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                UNIQUE(user_id, product_id),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS promo_codes (
                code TEXT PRIMARY KEY,
                discount_type TEXT NOT NULL CHECK (discount_type IN ('percent', 'fixed')),
                value REAL NOT NULL CHECK (value > 0),
                min_subtotal REAL NOT NULL DEFAULT 0,
                expires_at TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subtotal REAL NOT NULL,
                discount REAL NOT NULL DEFAULT 0,
                shipping REAL NOT NULL DEFAULT 0,
                tax REAL NOT NULL DEFAULT 0,
                total REAL NOT NULL,
                promo_code TEXT,
                region TEXT NOT NULL DEFAULT 'EU',
                status TEXT NOT NULL DEFAULT 'confirmed',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                unit_price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                line_total REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
            );
            """
        )

        if not seed:
            return

        existing_products = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if existing_products == 0:
            conn.executemany(
                "INSERT INTO products (name, category, price, stock, description) VALUES (?, ?, ?, ?, ?)",
                SEED_PRODUCTS,
            )

        existing_promos = conn.execute("SELECT COUNT(*) FROM promo_codes").fetchone()[0]
        if existing_promos == 0:
            conn.executemany(
                "INSERT INTO promo_codes (code, discount_type, value, min_subtotal, expires_at, active) VALUES (?, ?, ?, ?, ?, ?)",
                SEED_PROMO_CODES,
            )

        demo_user = conn.execute(
            "SELECT id FROM users WHERE email = ?", ("demo@shopcart.test",)
        ).fetchone()
        if demo_user is None:
            conn.execute(
                "INSERT INTO users (email, full_name, password_hash) VALUES (?, ?, ?)",
                ("demo@shopcart.test", "Demo Shopper", hash_password("DemoPass123!")),
            )
