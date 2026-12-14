# 3. TDD & BDD Implementation — Code Evolution

This document records the **Behavior-Driven Development (BDD)** scenarios and the **Test-Driven Development (TDD)** Red → Green → Refactor cycles verified in the Git history of `ShopCart`.

---

## 3.1 BDD Implementation (`pytest-bdd` + Gherkin)

- **Feature file:** `tests/bdd/features/shopping_cart.feature`
- **Step definitions:** `tests/bdd/steps/test_shopping_cart_bdd.py`
- **Implemented Scenarios (5 total executions):**
  1. *Add an in-stock item and complete checkout with a valid promo code*
  2. *Block adding a product that is out of stock*
  3. *Reject an expired promo code during checkout*
  4. *Scenario Outline: Apply regional tax and shipping threshold at checkout* (2 parameterized rows: `1 × US` and `2 × EU`)

---

## 3.2 TDD Feature 1 — Promo / Discount Code Engine

### Git Commit Evolution
1. **RED (`f5459eb`)** — `test(tdd-1): add failing promo code engine tests (Red)`  
   Created `tests/unit/test_promo_tdd.py` calling `apply_promo_code` before it existed, causing `ImportError` on collection.
2. **GREEN (`243209f`)** — `feat(tdd-1): implement promo code engine (Green)`  
   Added `apply_promo_code` in `app/services/pricing.py` supporting percentage/fixed discounts, case normalization, expiry, active status, minimum spend, and subtotal capping. All 4 tests passed.
3. **REFACTOR (`993cd72`)** — `refactor(tdd-1): extract _fetch_valid_promo validation helper (Refactor)`  
   Extracted `_fetch_valid_promo` and blank-code guard to separate database lookup/validation from discount math while keeping all 16 unit tests green.

---

## 3.3 TDD Feature 2 — Tiered Shipping & Regional Tax Calculator

### Git Commit Evolution
1. **RED (`6a1776d`)** — `test(tdd-2): add failing shipping and regional tax tests (Red)`  
   Created `tests/unit/test_shipping_tax_tdd.py` specifying `< €50.00` flat `€5.99` shipping, `>= €50.00` free shipping, `EU`/`UK` (20%) & `US` (8%) tax rounding, and unsupported region error handling.
2. **GREEN (`b7f53f3`)** — `feat(tdd-2): implement tiered shipping and regional tax calculation (Green)`  
   Implemented `calculate_shipping`, `calculate_tax`, and updated `calculate_order_totals` in `app/services/pricing.py`. All 4 new tests passed.
3. **REFACTOR (`11f5b33`)** — `refactor(tdd-2): parameterize regional tax lookup table and shipping constants (Refactor)`  
   Replaced conditional `if/elif` branches with `REGION_TAX_RATES`, `FREE_SHIPPING_THRESHOLD`, and `FLAT_SHIPPING_FEE` constants. All 20 unit tests remained green.

---

## 3.4 TDD Feature 3 — Catalog Search, Filtering & Low-Stock Indicators

### Git Commit Evolution
1. **RED (`6a511ca`)** — `test(tdd-3): add failing catalog search, filter, and low-stock tests (Red)`  
   Created `tests/unit/test_catalog_filter_tdd.py` expecting `list_products(conn, q=..., category=..., max_price=...)` and `low_stock` flags (`1 <= stock <= 3`). Failed with `TypeError` and `AssertionError`.
2. **GREEN (`16858ba`)** — `feat(tdd-3): implement catalog search, filtering, and low-stock flags (Green)`  
   Updated `app/services/catalog.py` with parameterized SQL `WHERE` filters and wired query parameters in `app/main.py` (`/api/products`). All 3 new tests passed.
3. **REFACTOR (`41ea8a4`)** — `refactor(tdd-3): extract _serialize_product helper (Refactor)`  
   Eliminated duplicated product dictionary construction across `list_products` and `get_product` via `_serialize_product`, keeping all 23 unit tests green.
