# 4. Final Project Documentation & Reports

**Course:** ISEP II.3525 – Tests & Tests Automation (2026–2027)  
**Project:** ShopCart Automated Testing Campaign  

---

## 4.1 Testing Strategy & Approach

Our testing strategy follows the **Test Pyramid** combined with **shift-left TDD/BDD**:
1. **Manual Baseline Campaign (24 test cases):** Established functional acceptance criteria and discovered edge-case risks before full automation.
2. **Unit Tests (23 tests, 60% of suite):** Fast, isolated tests for auth hashing/tokens, cart rules, promo codes, shipping/tax, and catalog filtering (`0.28s`).
3. **Integration & BDD Tests (8 tests):** Verify multi-table SQLite checkout transactions, stock decrements, and business-readable Gherkin specifications (`pytest-bdd`).
4. **API & Playwright E2E UI Tests (7 tests):** Validate HTTP status codes, schemas, auth guards (`401`/`409`/`422`), and real Chromium user journeys against a live Uvicorn server.

---

## 4.2 Test Automation Framework Architecture

```text
shopcart-qa-campaign/
├── app/                         # FastAPI + SQLite + Static Web UI
│   ├── main.py                  # REST API & UI endpoints
│   ├── auth.py                  # PBKDF2 password hashing & HMAC tokens
│   ├── database.py              # Schema & deterministic seed data
│   └── services/                # Pure business logic (catalog, cart, pricing, orders)
├── tests/
│   ├── conftest.py              # Isolated per-test SQLite DB & TestClient fixtures
│   ├── unit/                    # Fast unit & TDD suites (@pytest.mark.unit)
│   ├── integration/             # DB transaction flows (@pytest.mark.integration)
│   ├── api/                     # Endpoint contracts (@pytest.mark.api)
│   ├── bdd/                     # Gherkin .feature + pytest-bdd steps (@pytest.mark.bdd)
│   └── ui/                      # Live server + Playwright Chromium (@pytest.mark.ui)
├── postman/                     # Importable Postman v2.1 collection
├── scripts/generate_dashboard.py# Aggregates JUnit + Cobertura into HTML dashboard
└── .github/workflows/ci.yml     # 5-stage GitHub Actions pipeline
```

---

## 4.3 CI/CD Pipeline Deployment Plan (`.github/workflows/ci.yml`)

### Triggers
- **`push`** to `main`: Immediate feedback on every commit.
- **`schedule` (`0 2 * * *`)**: Nightly regression run at 02:00 UTC.
- **`workflow_dispatch`**: Manual trigger for on-demand QA verification and live defense demo.

### 5 Pipeline Stages
1. **`build-setup`:** Checkout, Python 3.13 setup with pip cache, dependency install, and `compileall` syntax verification.
2. **`unit-tests`:** Runs `pytest -m unit` with `--cov-fail-under=70` coverage quality gate and uploads JUnit + Cobertura XML.
3. **`integration-tests`:** Runs `pytest -m "integration or bdd"` in parallel with unit/UI jobs and uploads JUnit + HTML reports.
4. **`ui-api-tests`:** Installs Playwright Chromium and runs `pytest -m "api or ui"` against a live Uvicorn instance.
5. **`test-report`:** Downloads all job artifacts (`always()`), generates `reports/dashboard.html`, and publishes a live summary table to `$GITHUB_STEP_SUMMARY`.

---

## 4.4 Test Results & Quality Metrics Summary

See [02_Quality_Metrics_Report.md](02_Quality_Metrics_Report.md) for the complete breakdown:
- **Tests:** 38/38 passed (100% pass rate)
- **Code Coverage:** 95% across `app/` (exceeds 70% threshold)
- **Manual Test Case Automation:** 24/24 (100% mapped)
- **Execution Time:** 10.86s total locally

---

## 4.5 Lessons Learned & Recommendations

- **Deterministic test isolation matters:** Using per-test temporary SQLite databases (`tmp_path`) eliminated shared-state flakiness across parallel/sequential runs.
- **TDD catches boundary bugs early:** Writing tests first forced explicit handling of promo discount caps (`min(raw_discount, subtotal)`), zero-stock vs. low-stock boundaries, and blank promo inputs.
- **Recommendation for future scaling:** Add PostgreSQL service container testing in CI if migrating off SQLite, and enable GitHub Pages deployment for `reports/dashboard.html` for historical trend charts.

---

## 4.6 AI Usage Disclosure

> *Note: Review and update the percentages below before final Moodle submission to reflect your team's exact contributions and manual refinements.*

- **AI Tool Used:** Antigravity AI coding assistant (Gemini)
- **Parts Created/Assisted by AI (~65% estimated scaffolding & boilerplate, reviewed/verified by team):**
  - Initial FastAPI application scaffolding, SQLite schema/seeding, and static frontend UI
  - Automated test suite structure (`pytest`, `pytest-bdd`, Playwright fixtures), `.github/workflows/ci.yml`, and dashboard aggregation script
  - Documentation templates (`01`–`05`)
- **Human / Team Responsibilities (~35%+):**
  - Requirement alignment, project selection, manual exploratory verification, GitHub repository setup & secret/collaborator configuration (`maurras.togbe@isep.fr`), slide deck customization, and live defense execution.
