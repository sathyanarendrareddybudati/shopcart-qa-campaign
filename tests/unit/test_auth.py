"""Unit tests for password hashing and bearer token lifecycle (TC-001, TC-002, TC-003)."""

import time

import pytest

from app.auth import create_token, decode_token, hash_password, verify_password


@pytest.mark.unit
def test_hash_and_verify_password():
    hashed = hash_password("StrongPass99!")
    assert "$" in hashed
    assert hashed != "StrongPass99!"
    assert verify_password("StrongPass99!", hashed) is True
    assert verify_password("WrongPass!", hashed) is False


@pytest.mark.unit
def test_hash_password_rejects_short_password():
    with pytest.raises(ValueError, match="at least 6"):
        hash_password("12345")


@pytest.mark.unit
def test_verify_password_handles_malformed_hash():
    assert verify_password("DemoPass123!", "not-a-valid-hash") is False


@pytest.mark.unit
def test_create_and_decode_valid_token():
    token = create_token(user_id=42, email="alice@example.com", ttl_seconds=60)
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == 42
    assert payload["email"] == "alice@example.com"


@pytest.mark.unit
def test_decode_rejects_tampered_or_expired_token():
    token = create_token(user_id=1, email="alice@example.com", ttl_seconds=60)
    tampered = token[:-4] + "dead"
    assert decode_token(tampered) is None
    assert decode_token("invalid") is None

    expired = create_token(user_id=1, email="alice@example.com", ttl_seconds=-10)
    assert decode_token(expired) is None
