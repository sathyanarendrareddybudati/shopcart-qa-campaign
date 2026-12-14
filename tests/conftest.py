"""Shared pytest fixtures for isolated DB and FastAPI TestClient."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.database import get_connection, init_db
from app.main import app


@pytest.fixture()
def temp_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """Create a fresh seeded SQLite database for each test."""
    db_file = str(tmp_path / "test_shopcart.db")
    monkeypatch.setenv("SHOPCART_DB_PATH", db_file)
    init_db(db_file, seed=True)
    return db_file


@pytest.fixture()
def db_conn(temp_db: str):
    """Yield an active SQLite connection bound to the temporary test database."""
    with get_connection(temp_db) as conn:
        yield conn


@pytest.fixture()
def client(temp_db: str) -> TestClient:
    """Return a FastAPI TestClient backed by a clean temporary database."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def auth_headers(client: TestClient) -> dict[str, str]:
    """Authenticate as the seeded demo user and return Bearer headers."""
    res = client.post(
        "/api/auth/login",
        json={"email": "demo@shopcart.test", "password": "DemoPass123!"},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
