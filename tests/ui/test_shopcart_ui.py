"""End-to-End Playwright UI tests running against a live uvicorn server."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest
from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture()
def live_server(tmp_path: Path):
    """Start an isolated uvicorn instance with a fresh seeded SQLite DB."""
    port = _find_free_port()
    db_file = str(tmp_path / "ui_test.db")
    env = os.environ.copy()
    env["SHOPCART_DB_PATH"] = db_file

    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=str(PROJECT_ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    base_url = f"http://127.0.0.1:{port}"
    deadline = time.time() + 15
    while time.time() < deadline:
        try:
            r = httpx.get(f"{base_url}/health", timeout=1.0)
            if r.status_code == 200:
                break
        except Exception:
            time.sleep(0.2)
    else:
        proc.terminate()
        raise RuntimeError("Uvicorn test server failed to start in time.")

    try:
        yield base_url
    finally:
        proc.terminate()
        proc.wait(timeout=5)


@pytest.mark.ui
def test_ui_search_filter_and_low_stock_badges(live_server: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(live_server, wait_until="networkidle")

        # Low stock badge visible for USB-C Hub (id=3, stock=2)
        hub_card = page.get_by_test_id("product-card-3")
        assert "Low Stock" in hub_card.inner_text()

        # Out-of-stock button disabled for Webcam 1080p (id=7, stock=0)
        assert page.get_by_test_id("add-to-cart-7").is_disabled()

        # Filter by search + category
        page.get_by_test_id("search-input").fill("Keyboard")
        page.get_by_test_id("category-select").select_option("Electronics")
        page.get_by_test_id("filter-btn").click()

        page.wait_for_timeout(300)
        cards = page.locator("[data-testid^='product-card-']")
        assert cards.count() == 1
        assert "Mechanical Keyboard" in cards.first.inner_text()

        browser.close()


@pytest.mark.ui
def test_ui_login_add_cart_and_checkout_flow(live_server: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(live_server, wait_until="networkidle")

        # Sign in via UI with demo credentials
        page.get_by_test_id("open-auth-btn").click()
        page.get_by_test_id("login-submit").click()
        page.wait_for_selector("[data-testid='user-greeting']:has-text('Demo Shopper')")

        # Add Mechanical Keyboard (id=1, €89.99)
        page.get_by_test_id("add-to-cart-1").click()
        page.wait_for_selector("[data-testid='cart-count']:has-text('1')")
        assert "€89.99" in page.get_by_test_id("cart-subtotal").inner_text()

        # Increment quantity to 2
        page.get_by_test_id("inc-qty-1").click()
        page.wait_for_selector("[data-testid='cart-count']:has-text('2')")
        assert "€179.98" in page.get_by_test_id("cart-subtotal").inner_text()

        # Apply SAVE10 promo and checkout
        page.get_by_test_id("promo-input").fill("SAVE10")
        page.get_by_test_id("region-select").select_option("EU")
        page.get_by_test_id("checkout-btn").click()

        page.wait_for_selector("[data-testid='order-card-1']")
        order_text = page.get_by_test_id("order-card-1").inner_text()
        assert "CONFIRMED" in order_text
        assert "€194.38" in order_text
        assert page.get_by_test_id("cart-count").inner_text() == "0"

        browser.close()
