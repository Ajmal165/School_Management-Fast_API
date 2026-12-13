import os
from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

# token.py requires SECRET_KEY when the user API module is imported.
os.environ.setdefault("SECRET_KEY", "pytest-only-secret-key-not-for-production")

from src.user import api, model, schemas


@pytest.fixture
def db():
    return Mock()


@pytest.fixture
def registration_request():
    return schemas.User(
        firstname="Test",
        lastname="User",
        username="testuser",
        email="test@example.com",
        password="GoodPass123!",
        birthdate=date(2000, 1, 1),
        user_type=schemas.UserType.STUDENT,
    )


def test_create_user_success(db, registration_request, monkeypatch):
    db.query.return_value.filter.return_value.first.side_effect = [None, None]
    monkeypatch.setattr(api, "hash_password", lambda password: "hashed-password")

    result = api.create_user(registration_request, db)

    assert result == {"email": "test@example.com", "User": "testuser"}
    created_user = db.add.call_args.args[0]
    assert isinstance(created_user, model.User)
    assert created_user.password == "hashed-password"
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(created_user)


def test_create_user_rejects_duplicate_email(db, registration_request):
    db.query.return_value.filter.return_value.first.return_value = object()

    with pytest.raises(HTTPException) as exc_info:
        api.create_user(registration_request, db)

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Email already registered"


def test_create_user_rejects_duplicate_username(db, registration_request):
    db.query.return_value.filter.return_value.first.side_effect = [None, object()]

    with pytest.raises(HTTPException) as exc_info:
        api.create_user(registration_request, db)

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Username already registered"


def test_login_success(db, monkeypatch):
    user = SimpleNamespace(
        username="testuser",
        email="test@example.com",
        firstname="Test",
        lastname="User",
        user_type="student",
        password="hashed-password",
        id=1,
    )
    db.query.return_value.filter.return_value.first.return_value = user

    monkeypatch.setattr(api, "verify_password", lambda password, hashed: True)
    monkeypatch.setattr(api, "create_access_token", lambda data: "access-token")
    monkeypatch.setattr(api, "create_refresh_token", lambda data: "refresh-token")

    result = api.verify_user(
        schemas.Login(email="test@example.com", password="GoodPass123!"),
        db,
    )

    assert result == {
        "name": "Test User",
        "email": "test@example.com",
        "access_token": "access-token",
        "refresh_token": "refresh-token",
        "token_type": "Bearer",
        "user_type": "student",
        "id": 1,
    }


def test_login_rejects_unknown_email(db):
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        api.verify_user(
            schemas.Login(email="test@example.com", password="GoodPass123!"),
            db,
        )

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Incorrect email or password"


def test_login_rejects_wrong_password(db, monkeypatch):
    user = SimpleNamespace(password="hashed-password")
    db.query.return_value.filter.return_value.first.return_value = user
    monkeypatch.setattr(api, "verify_password", lambda password, hashed: False)

    with pytest.raises(HTTPException) as exc_info:
        api.verify_user(
            schemas.Login(email="test@example.com", password="WrongPass123!"),
            db,
        )

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Incorrect email or password"


def test_show_user_success(db):
    user = SimpleNamespace(
        id=1,
        email="test@example.com",
        birthdate=date(2000, 1, 1),
        username="testuser",
    )
    db.query.return_value.filter.return_value.first.return_value = user

    result = api.show_user(1, db)

    assert result is user


def test_show_user_returns_404_when_missing(db):
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        api.show_user(999, db)

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "This user is not exists"
