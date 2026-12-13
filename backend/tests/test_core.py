from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import jwt
import pytest
from fastapi import HTTPException

import database
import env_loader
import main
from src.user import deps, token
from src.user.helper import password


def test_env_returns_value_and_default(monkeypatch):
    monkeypatch.setenv("TEST_SCHOOL_KEY", "present")
    assert env_loader.env("TEST_SCHOOL_KEY") == "present"
    monkeypatch.delenv("TEST_SCHOOL_KEY", raising=False)
    assert env_loader.env("TEST_SCHOOL_KEY", "fallback") == "fallback"
    assert env_loader.env("TEST_SCHOOL_KEY") is None


def test_get_db_yields_and_closes_session(monkeypatch):
    session = Mock()
    monkeypatch.setattr(database, "SessionLocal", lambda: session)

    gen = database.get_db()
    yielded = next(gen)
    assert yielded is session

    with pytest.raises(StopIteration):
        next(gen)
    session.close.assert_called_once()


def test_get_db_closes_session_on_exception(monkeypatch):
    session = Mock()
    monkeypatch.setattr(database, "SessionLocal", lambda: session)

    gen = database.get_db()
    assert next(gen) is session

    with pytest.raises(RuntimeError):
        gen.throw(RuntimeError("boom"))
    session.close.assert_called_once()


def test_home_and_health():
    assert main.home() == {"message": "Welcome to FastAPI"}

    db = Mock()
    assert main.health(db) == {"status": "ok"}
    db.execute.assert_called_once()


def test_password_hash_and_verify():
    hashed = password.hash_password("Secret123!")
    assert hashed != "Secret123!"
    assert password.verify_password("Secret123!", hashed) is True
    assert password.verify_password("WrongPass!", hashed) is False


def test_token_create_and_decode():
    access = token.create_access_token({"sub": "alice", "id": 1})
    refresh = token.create_refresh_token({"sub": "alice", "id": 1})

    access_payload = token.decode_token(access)
    refresh_payload = token.decode_token(refresh)

    assert access_payload["sub"] == "alice"
    assert access_payload["type"] == "access"
    assert refresh_payload["sub"] == "alice"
    assert refresh_payload["type"] == "refresh"

    expired = jwt.encode(
        {"sub": "alice", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        token.SECRET_KEY,
        algorithm=token.ALGORITHM,
    )
    with pytest.raises(jwt.ExpiredSignatureError):
        token.decode_token(expired)

    with pytest.raises(jwt.InvalidTokenError):
        token.decode_token("not-a-jwt")


def test_extract_token_variants():
    assert deps._extract_token("Bearer abc.def") == "abc.def"
    assert deps._extract_token("bearer abc.def") == "abc.def"
    assert deps._extract_token("abc.def") == "abc.def"

    with pytest.raises(HTTPException) as exc_none:
        deps._extract_token(None)
    assert exc_none.value.status_code == 401

    with pytest.raises(HTTPException) as exc_empty:
        deps._extract_token("")
    assert exc_empty.value.status_code == 401

    with pytest.raises(HTTPException) as exc_bad:
        deps._extract_token("Basic one two")
    assert exc_bad.value.status_code == 401


def test_authenticated_user_paths():
    db = Mock()
    user = SimpleNamespace(id=7, username="alice")
    db.query.return_value.filter.return_value.first.return_value = user

    access = token.create_access_token({"id": 7, "sub": "alice"})
    found_user, returned_db = deps._authenticated_user(f"Bearer {access}", db)
    assert found_user is user
    assert returned_db is db

    # Fallback lookup by username/sub when id is absent
    db.query.return_value.filter.return_value.first.return_value = user
    sub_only = token.create_access_token({"sub": "alice"})
    found_user2, _ = deps._authenticated_user(f"Bearer {sub_only}", db)
    assert found_user2 is user

    # Refresh token rejected on authenticated routes
    refresh = token.create_refresh_token({"id": 7, "sub": "alice"})
    with pytest.raises(HTTPException) as exc_refresh:
        deps._authenticated_user(f"Bearer {refresh}", db)
    assert exc_refresh.value.status_code == 401

    # Invalid token rejected
    with pytest.raises(HTTPException) as exc_invalid:
        deps._authenticated_user("Bearer invalid-token", db)
    assert exc_invalid.value.status_code == 401

    # Expired token rejected
    expired = jwt.encode(
        {"id": 7, "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        token.SECRET_KEY,
        algorithm=token.ALGORITHM,
    )
    with pytest.raises(HTTPException) as exc_expired:
        deps._authenticated_user(f"Bearer {expired}", db)
    assert exc_expired.value.status_code == 401

    # Unknown user rejected
    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc_missing:
        deps._authenticated_user(f"Bearer {access}", db)
    assert exc_missing.value.status_code == 401
    assert exc_missing.value.detail == "Invalid User"
