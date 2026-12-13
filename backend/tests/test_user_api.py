from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock

import jwt
import pytest
from fastapi import HTTPException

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


def test_claims():
    user = SimpleNamespace(
        id=4,
        username="testuser",
        email="test@example.com",
        user_type="student",
    )
    assert api._claims(user) == {
        "sub": "testuser",
        "id": 4,
        "email": "test@example.com",
        "username": "testuser",
        "user_type": "student",
    }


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


def test_create_user_rejects_admin_registration(db):
    admin_request = schemas.User(
        firstname="Admin",
        lastname="User",
        username="adminuser",
        email="admin@example.com",
        password="GoodPass123!",
        birthdate=date(2000, 1, 1),
        user_type=schemas.UserType.ADMIN,
    )

    with pytest.raises(HTTPException) as exc_info:
        api.create_user(admin_request, db)

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Admin registration is disabled"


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


def test_refresh_session_success(db, monkeypatch):
    user = SimpleNamespace(
        id=1,
        username="testuser",
        email="test@example.com",
        user_type="student",
    )
    db.query.return_value.filter.return_value.first.return_value = user
    monkeypatch.setattr(api, "decode_token", lambda tok: {"type": "refresh", "id": 1})
    monkeypatch.setattr(api, "create_access_token", lambda data: "new-access")

    result = api.refresh_session(schemas.Refresh(refresh_token="ref-tok"), db)
    assert result == {"access_token": "new-access", "token_type": "Bearer"}


def test_refresh_session_errors(db, monkeypatch):
    def raise_expired(_tok):
        raise jwt.ExpiredSignatureError("expired")

    monkeypatch.setattr(api, "decode_token", raise_expired)
    with pytest.raises(HTTPException) as exc_exp:
        api.refresh_session(schemas.Refresh(refresh_token="tok"), db)
    assert exc_exp.value.status_code == 401
    assert exc_exp.value.detail == "Token expired"

    def raise_invalid(_tok):
        raise jwt.InvalidTokenError("bad")

    monkeypatch.setattr(api, "decode_token", raise_invalid)
    with pytest.raises(HTTPException) as exc_inv:
        api.refresh_session(schemas.Refresh(refresh_token="tok"), db)
    assert exc_inv.value.status_code == 401
    assert exc_inv.value.detail == "Invalid token"

    monkeypatch.setattr(api, "decode_token", lambda tok: {"type": "access", "id": 1})
    with pytest.raises(HTTPException) as exc_type:
        api.refresh_session(schemas.Refresh(refresh_token="tok"), db)
    assert exc_type.value.status_code == 401

    monkeypatch.setattr(api, "decode_token", lambda tok: {"type": "refresh", "id": 1})
    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc_user:
        api.refresh_session(schemas.Refresh(refresh_token="tok"), db)
    assert exc_user.value.status_code == 401


def test_current_user():
    user = SimpleNamespace(id=5, username="alice")
    db = Mock()
    assert api.current_user((user, db)) is user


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
    assert exc_info.value.detail == "This user does not exist"
