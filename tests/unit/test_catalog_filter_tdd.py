"""TDD Feature 3: Catalog Search, Category/Price Filter & Low-Stock Badge tests (TC-021 to TC-024)."""

import pytest

from app.services.catalog import get_product, list_products


@pytest.mark.unit
def test_filter_products_by_search_keyword(db_conn):
    results = list_products(db_conn, q="keyboard")
    assert len(results) == 1
    assert results[0]["name"] == "Mechanical Keyboard"


@pytest.mark.unit
def test_filter_products_by_category_and_max_price(db_conn):
    results = list_products(db_conn, category="accessories", max_price=30.0)
    names = {p["name"] for p in results}
    assert names == {"USB-C Hub", "Desk Mat XL"}


@pytest.mark.unit
def test_low_stock_flag_rules(db_conn):
    products = {p["name"]: p for p in list_products(db_conn)}
    # USB-C Hub has stock=2 -> low_stock True
    assert products["USB-C Hub"]["low_stock"] is True
    # Studio Microphone has stock=3 -> boundary low_stock True
    assert products["Studio Microphone"]["low_stock"] is True
    # Webcam 1080p has stock=0 -> out of stock, low_stock False
    assert products["Webcam 1080p"]["low_stock"] is False
    # Wireless Mouse has stock=20 -> low_stock False
    assert products["Wireless Mouse"]["low_stock"] is False

    single = get_product(db_conn, products["USB-C Hub"]["id"])
    assert single is not None
    assert single["low_stock"] is True
