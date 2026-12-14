# 2. Quality Metrics & Analysis Report

**Project:** ShopCart Automated Testing Campaign  
**Target Branch:** `main`  

---

## 2.1 Executive Metrics Summary

| Metric | Target | Observed Result | Status |
|---|---|---|---|
| **Manual Test Case Automation** | >= 70% | **100% (24 / 24 cases)** | Pass |
| **Code Coverage (`app/`)** | >= 70% | **95% full suite** (74.6% unit-only CI gate) | Pass |
| **Test Pass Rate** | 100% | **100% (38 / 38 tests passed)** | Pass |
| **Total Suite Execution Time** | < 60s | **10.86s** (Unit: 0.28s, Full w/ Playwright: 10.86s) | Pass |
| **Open Critical/High Defects** | 0 | **0 open** (3 discovered & resolved during QA) | Pass |

---

## 2.2 Coverage Breakdown by Module (`pytest --cov=app`)

| Module | Statements | Missed | Coverage |
|---|---:|---:|---:|
| `app/__init__.py` | 0 | 0 | 100% |
| `app/auth.py` | 42 | 2 | 95% |
| `app/database.py` | 38 | 1 | 97% |
| `app/main.py` | 123 | 13 | 89% |
| `app/models.py` | 62 | 0 | 100% |
| `app/services/__init__.py` | 0 | 0 | 100% |
| `app/services/cart.py` | 55 | 2 | 96% |
| `app/services/catalog.py` | 25 | 0 | 100% |
| `app/services/orders.py` | 28 | 0 | 100% |
| `app/services/pricing.py` | 49 | 1 | 98% |
| **TOTAL** | **422** | **19** | **95%** |

---

## 2.3 Automated Suite Breakdown (38 Tests)

| Layer | File | Test Count | Pass Rate |
|---|---|---:|---:|
| Unit (Auth, Cart, 3 TDD Features) | `tests/unit/*.py` | 23 | 100% |
| Integration (Checkout & DB) | `tests/integration/test_checkout_flow.py` | 3 | 100% |
| API Contract (`TestClient`) | `tests/api/test_api.py` | 5 | 100% |
| BDD (`pytest-bdd` + Gherkin) | `tests/bdd/steps/test_shopping_cart_bdd.py` | 5 | 100% |
| UI E2E (Playwright Chromium) | `tests/ui/test_shopcart_ui.py` | 2 | 100% |

---

## 2.4 Defects Log (Discovered & Resolved)

| Defect ID | Severity | Feature | Description | Resolution | Verification |
|---|---|---|---|---|---|
| **BUG-001** | High | Pricing / Promo | Fixed promo discount exceeding subtotal could produce negative order total. | Added `min(raw_discount, subtotal)` cap in `apply_promo_code`. | `test_apply_promo_caps_discount_at_subtotal` |
| **BUG-002** | Medium | Catalog Low-Stock | Out-of-stock products (`stock == 0`) risked showing a `Low Stock` warning instead of `Out of Stock`. | Enforced `0 < stock <= LOW_STOCK_THRESHOLD` in `_serialize_product`. | `test_low_stock_flag_rules` |
| **BUG-003** | Medium | Checkout Stock Race | Cart items added before another checkout reduced stock could oversell inventory. | Re-validated `item["quantity"] <= item["available_stock"]` inside `checkout_cart`. | `test_checkout_detects_stock_drop_and_invalid_promo` |
