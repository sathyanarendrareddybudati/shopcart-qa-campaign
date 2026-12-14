# 1. Manual Testing Campaign — Test Plan

**Course:** ISEP II.3525 – Tests & Tests Automation (2026–2027)  
**Application:** ShopCart E-Commerce Storefront & Order API  

---

## 1.1 Application Description & Testing Scope

**ShopCart** is a full-stack e-commerce web application built with **FastAPI**, **SQLite**, and a responsive HTML/CSS/JS frontend. Users can register/authenticate, browse and filter products, manage a shopping cart with live stock checks, apply promo codes, compute regional shipping and taxes, and place orders with persistent order history.

### In Scope
- User authentication (registration, login, token validation, logout)
- Product catalog listing, search, category/price filtering, and low-stock indicators
- Shopping cart CRUD operations and inventory enforcement
- Promo code validation (`SAVE10`, `FLAT15`, expired, inactive, minimum subtotal)
- Tiered shipping (`€5.99` below `€50.00`, free at/above `€50.00`) and regional tax (`EU` 20%, `UK` 20%, `US` 8%)
- Checkout transaction, stock decrement, and order history retrieval
- Web UI responsiveness and error feedback

### Out of Scope
- Third-party payment gateway integration (simulated confirmation)
- Load/stress testing above 100 concurrent users

---

## 1.2 Testing Objectives & Acceptance Criteria

### Objectives
1. Verify functional correctness across all 9 features before release.
2. Catch boundary, validation, and state-consistency defects early (e.g., negative quantity, expired coupons, out-of-stock checkout).
3. Automate at least **70%** of manual test cases as unit/automated tests and maintain **>= 70%** code coverage.

### Acceptance Criteria
- **100%** of `High`-priority test cases pass without critical or high-severity defects.
- **>= 70%** of manual test cases covered by automated tests (current: **24/24 = 100%**).
- **>= 70%** code coverage enforced by CI/CD pipeline (`--cov-fail-under=70`, current: **95%**).

---

## 1.3 Complete List of Features to Be Tested

1. User Registration & Login (Auth)
2. Product Catalog Listing & Detail Retrieval
3. Shopping Cart Add / Update / Remove
4. Stock Availability & Quantity Validation
5. Checkout Transaction & Stock Decrement
6. Order History Viewing
7. *(TDD #1)* Promo / Discount Code Engine
8. *(TDD #2)* Tiered Shipping & Regional Tax Calculator
9. *(TDD #3)* Catalog Search, Category/Price Filtering & Low-Stock Badges

---

## 1.4 Test Environment

- **OS:** macOS 26.2 (arm64) / Ubuntu Latest (GitHub Actions CI)
- **Runtime:** Python 3.13.5, FastAPI + Uvicorn, SQLite 3
- **Browser (UI):** Chromium (Playwright Headless)
- **Tools:** `pytest`, `pytest-cov`, `pytest-bdd`, `pytest-html`, `playwright`, Postman

---

## 1.5 Detailed Manual Test Cases

| ID | Description | Preconditions | Execution Steps | Expected Result | Priority | Automated Mapping |
|---|---|---|---|---|---|---|
| **TC-001** | Register a new valid user | App running; email unused | 1. Open Auth panel -> Register tab.<br>2. Enter name, valid email, 6+ char password.<br>3. Submit form. | Account created (`201`); user signed in and greeting displays full name. | High | `test_register_duplicate_and_login_flow` |
| **TC-002** | Reject duplicate email registration | `demo@shopcart.test` exists | 1. Submit `POST /api/auth/register` with `demo@shopcart.test`. | Rejected with `409 Conflict` ("Email is already registered."). | High | `test_register_duplicate_and_login_flow` |
| **TC-003** | Login with valid demo credentials | Demo user seeded | 1. Click **Sign In**.<br>2. Submit `demo@shopcart.test` / `DemoPass123!`. | Returns `200`, bearer token stored, greeting updates to `Hi, Demo Shopper`. | High | `test_hash_and_verify_password`, `test_ui_login_add_cart_and_checkout_flow` |
| **TC-004** | Reject invalid login password | Demo user seeded | 1. Enter `demo@shopcart.test` and wrong password.<br>2. Submit login. | Returns `401 Unauthorized`; error toast displayed; user remains Guest. | High | `test_register_duplicate_and_login_flow` |
| **TC-005** | Block protected endpoints without token | User signed out | 1. Request `GET /api/cart` without `Authorization` header. | Returns `401 Unauthorized` ("Authentication required."). | High | `test_protected_endpoints_require_valid_bearer_token` |
| **TC-006** | Load full product catalog | 8 products seeded | 1. Open `/` or call `GET /api/products`. | All 8 seeded products displayed with name, category, price, and stock. | High | `test_products_filtering_and_detail_endpoints` |
| **TC-007** | Add in-stock item to cart | Signed in; product 1 has stock 12 | 1. Click **Add to Cart** on Mechanical Keyboard.<br>2. Check cart panel. | Cart count becomes `1`; subtotal shows `€89.99`. | High | `test_add_to_cart_and_increment` |
| **TC-008** | Increment existing cart item quantity | Product 1 in cart (qty 1) | 1. Click `+` on Mechanical Keyboard in cart. | Quantity updates to `2`; subtotal updates to `€179.98`. | High | `test_update_cart_item_quantity_and_zero_removes` |
| **TC-009** | Remove item when quantity set to 0 or delete clicked | Product in cart | 1. Click `×` remove button (or decrement qty from 1 to 0). | Item removed from cart; cart count and subtotal reset. | Medium | `test_remove_from_cart` |
| **TC-010** | Block adding out-of-stock product | Product 7 (Webcam) has stock `0` | 1. Inspect Webcam card.<br>2. Attempt API add for product 7. | UI button is disabled with `Out of Stock` badge; API returns `400`. | High | `test_add_to_cart_rejects_out_of_stock_or_excess_quantity`, `test_ui_search_filter_and_low_stock_badges` |
| **TC-011** | Block quantity exceeding available stock | Product 3 (USB-C Hub) has stock `2` | 1. Add 3 units of product 3 to cart. | Rejected with `400` ("exceeds available stock (2)"). | High | `test_add_to_cart_rejects_out_of_stock_or_excess_quantity` |
| **TC-012** | Reject checkout with empty cart | Signed in; cart empty | 1. Click **Checkout** with 0 items in cart. | Rejected with `400` ("Cannot checkout an empty cart."). | Medium | `test_checkout_empty_cart_raises` |
| **TC-013** | Complete checkout, decrement stock & view order history | Cart has 2× Product 1 | 1. Click **Checkout**.<br>2. Inspect Order History & catalog stock. | Order created (`CONFIRMED`), cart cleared, Product 1 stock drops `12 -> 10`. | High | `test_checkout_decrements_stock_clears_cart_and_persists_order` |
| **TC-014** | Apply valid percentage promo code (`SAVE10`) | Subtotal `€100.00` | 1. Enter `save10 ` at checkout.<br>2. Submit checkout. | Case-normalized to `SAVE10`; `€10.00` discount applied. | High | `test_apply_percentage_promo_code` |
| **TC-015** | Apply valid fixed promo code (`FLAT15`) | Subtotal `>= €60.00` | 1. Enter `FLAT15` at checkout with `€80.00` subtotal. | `€15.00` fixed discount applied. | Medium | `test_apply_fixed_promo_code` |
| **TC-016** | Reject promo code below minimum subtotal | `FLAT15` requires `€60.00` | 1. Enter `FLAT15` with `€40.00` subtotal. | Rejected with `400` mentioning minimum subtotal `€60.00`. | Medium | `test_apply_promo_rejects_expired_disabled_unknown_and_below_min` |
| **TC-017** | Reject expired, inactive, or unknown promo codes | `EXPIRED20`, `DISABLED5` seeded | 1. Try checkout with `EXPIRED20`, `DISABLED5`, and `NOPE99`. | Each rejected with descriptive `400` PricingError message. | High | `test_apply_promo_rejects_expired_disabled_unknown_and_below_min` |
| **TC-018** | Apply €5.99 shipping when discounted subtotal < €50 | Discounted subtotal `€45.00` | 1. Checkout with `€50.00` subtotal + `SAVE10`. | Shipping charged as `€5.99`. | High | `test_tiered_shipping_threshold` |
| **TC-019** | Grant free shipping at/above €50 threshold | Discounted subtotal `€50.00` | 1. Checkout with `€50.00` discounted subtotal. | Shipping is `€0.00`. | Medium | `test_tiered_shipping_threshold` |
| **TC-020** | Calculate regional tax accurately (EU/UK/US) | Valid region selected | 1. Checkout in `EU` (20%), `UK` (20%), `US` (8%), and invalid `JP`. | Exact 2-decimal tax for EU/UK/US; `400` error for unsupported `JP`. | High | `test_regional_tax_rates_and_rounding`, `test_unsupported_region_raises_pricing_error` |
| **TC-021** | Search products by keyword | Catalog loaded | 1. Enter `Keyboard` in search input.<br>2. Click **Filter**. | Only `Mechanical Keyboard` card displayed. | Medium | `test_filter_products_by_search_keyword`, `test_ui_search_filter_and_low_stock_badges` |
| **TC-022** | Filter products by category & max price | Catalog loaded | 1. Select `Accessories` and max price `30`.<br>2. Click **Filter**. | Only `USB-C Hub` (`€29.00`) and `Desk Mat XL` (`€19.99`) shown. | Medium | `test_filter_products_by_category_and_max_price` |
| **TC-023** | Display Low Stock badge when `1 <= stock <= 3` | Product 3 stock=`2`, Product 8 stock=`3` | 1. Load catalog and inspect stock badges. | `Low Stock` badge shown on stock `2` and `3`; hidden on stock `0` or `> 3`. | Low | `test_low_stock_flag_rules` |
| **TC-024** | Reject negative cart quantity & malformed tokens | Signed in | 1. Send `PUT /api/cart/items/1` with `quantity: -1` or tampered JWT. | Quantity `-1` rejected (`422`/`400`); tampered token returns `401`. | Low | `test_update_cart_item_rejects_negative_or_missing`, `test_decode_rejects_tampered_or_expired_token` |
