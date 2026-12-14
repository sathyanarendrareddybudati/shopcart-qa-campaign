# 5. Final Presentation Outline & Live Demo Runbook

**Defense Date:** January 11, 2027  

---

## 5.1 Slide Deck Structure (8–10 Slides)

1. **Title Slide:** *ShopCart — Automated Testing & CI/CD Campaign* (Team names, ISEP II.3525, Jan 11, 2027)
2. **Project Context & Challenges:** Why an e-commerce cart/checkout engine was chosen (inventory races, promo edge cases, tax/shipping math).
3. **Manual Testing Campaign:** Scope, 24 prioritized test cases (`High`/`Medium`/`Low`), and baseline defects found.
4. **Test Automation Architecture:** Test Pyramid breakdown (23 Unit, 3 Integration, 5 BDD, 5 API, 2 Playwright UI + Postman collection).
5. **TDD & BDD Methodology:**
   - Gherkin `Given-When-Then` scenarios (`pytest-bdd`)
   - Live Git evolution of 3 TDD features (`Red → Green → Refactor` commits)
6. **CI/CD Pipeline (GitHub Actions):** 5-stage workflow (`build-setup` → parallel test stages → `test-report` dashboard) + triggers (`push`, nightly `cron`, `workflow_dispatch`).
7. **Quality Metrics & Analysis:** 95% code coverage, 100% pass rate (38/38), 10.86s execution time, 3 defects resolved.
8. **AI Usage Disclosure & Lessons Learned:** Transparent breakdown of AI tool usage + engineering takeaways.
9. **Live Demo Slide** (switch to browser / GitHub Actions).

---

## 5.2 Live Demonstration Checklist (Rehearse Before Defense)

1. **Application Quick Walkthrough (1 min):**
   - Run locally: `.venv/bin/uvicorn app.main:app --reload` → open `http://127.0.0.1:8000`
   - Show low-stock badge, search filter, sign in (`demo@shopcart.test` / `DemoPass123!`), add item, apply `SAVE10`, checkout.
2. **Live Pipeline Execution Trigger (1 min):**
   - Open GitHub Repository → **Actions** tab → **ShopCart CI/CD Automated Testing Pipeline**.
   - Click **Run workflow** (`workflow_dispatch` on `main`).
3. **Real-Time Test Results & Dashboard (1.5 min):**
   - Show the 5 stages (`1. Build & Setup` → `2. Unit Tests` → `3. Integration & BDD` → `4. UI & API` → `5. Test Reporting & Metrics Dashboard`).
   - Open the Workflow Run Summary table + download/open `shopcart-qa-dashboard` (`dashboard.html`).
4. **Show Metrics & Git TDD Log (30s):**
   - Show `git log --oneline` demonstrating the `Red → Green → Refactor` commits for all 3 TDD features.
