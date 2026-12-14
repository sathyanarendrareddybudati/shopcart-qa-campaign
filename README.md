# ShopCart — Automated Testing & CI/CD Campaign

**ISEP II.3525 – Tests & Tests Automation (2026–2027)**

ShopCart is a full-stack e-commerce web application (**FastAPI + SQLite + Web UI**) built to demonstrate a complete QA campaign: manual test planning, 95% automated test coverage, **TDD** (3 features with Red → Green → Refactor Git history), **BDD** (`pytest-bdd` + Gherkin), **Playwright** UI tests, **API/Postman** tests, and a 5-stage **GitHub Actions** pipeline with an HTML metrics dashboard.

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# Start the web app at http://127.0.0.1:8000
uvicorn app.main:app --reload
```

Demo account: `demo@shopcart.test` / `DemoPass123!`  
Promo codes: `SAVE10` (10% off >= €20), `FLAT15` (€15 off >= €60), `EXPIRED20` (expired), `DISABLED5` (inactive).

## Running the Automated Test Suite

```bash
# Run all tests (Unit, Integration, API, BDD, Playwright UI) with coverage
pytest --cov=app --cov-report=term-missing

# Run by layer
pytest -m unit
pytest -m "integration or bdd"
pytest -m "api or ui"
```

## Documentation Deliverables

- [Manual Test Plan (24 Test Cases)](docs/01_Manual_Test_Plan.md)
- [Quality Metrics & Analysis Report](docs/02_Quality_Metrics_Report.md)
- [TDD & BDD Code Evolution](docs/03_TDD_Code_Evolution.md)
- [Final Project Documentation & AI Disclosure](docs/04_Final_Project_Report.md)
- [Presentation Outline & Live Demo Runbook](docs/05_Presentation_Outline.md)
- [Postman API Collection](postman/ShopCart_API.postman_collection.json)

## Submission Checklist

- [ ] Push repository to GitHub and verify `.github/workflows/ci.yml` passes on GitHub Actions.
- [ ] Add **`maurras.togbe@isep.fr`** as a collaborator to the GitHub repository.
- [ ] Review and finalize AI disclosure percentages in `docs/04_Final_Project_Report.md`.
- [ ] Export presentation slides from `docs/05_Presentation_Outline.md` and submit deliverables on Moodle before **January 11, 2027**.
