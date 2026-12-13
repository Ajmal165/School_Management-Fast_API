from datetime import date, datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.competition import api, model, permission, schemas
from src.user.model import User


def test_permissions_matrix():
    db = Mock()
    admin = SimpleNamespace(id=1, user_type="admin")
    teacher = SimpleNamespace(id=2, user_type="teacher")
    student = SimpleNamespace(id=3, user_type="student")

    assert permission.teachers_admin((teacher, db)) == (teacher, db)
    assert permission.teachers_admin((admin, db)) == (admin, db)
    with pytest.raises(HTTPException) as exc:
        permission.teachers_admin((student, db))
    assert exc.value.status_code == 403

    assert permission.student_admin((student, db)) == (student, db)
    assert permission.student_admin((admin, db)) == (admin, db)
    with pytest.raises(HTTPException) as exc:
        permission.student_admin((teacher, db))
    assert exc.value.status_code == 403

    assert permission.admin_auth((admin, db)) == (admin, db)
    with pytest.raises(HTTPException) as exc:
        permission.admin_auth((teacher, db))
    assert exc.value.status_code == 403

    assert permission.teacher_auth((teacher, db)) == (teacher, db)
    with pytest.raises(HTTPException) as exc:
        permission.teacher_auth((admin, db))
    assert exc.value.status_code == 403

    assert permission.student_auth((student, db)) == (student, db)
    with pytest.raises(HTTPException) as exc:
        permission.student_auth((teacher, db))
    assert exc.value.status_code == 403


def test_as_date():
    assert schemas.as_date(datetime(2026, 12, 13, 10, 30)) == date(2026, 12, 13)
    assert schemas.as_date(date(2026, 12, 13)) == date(2026, 12, 13)


def test_competition_helpers():
    creator = SimpleNamespace(firstname="Ada", lastname="Lovelace")
    comp = SimpleNamespace(
        id=1,
        name="Science Fair",
        description="Projects",
        start_date=datetime(2026, 12, 1),
        end_date=datetime(2026, 12, 31),
        prize=True,
        user_id=2,
        creator=creator,
    )
    out = api._out(comp)
    assert out.creator_name == "Ada Lovelace"
    assert out.start_date == date(2026, 12, 1)

    comp.creator = None
    assert api._out(comp).creator_name is None

    api._dates_ok(date(2026, 12, 1), date(2026, 12, 1))
    with pytest.raises(HTTPException) as exc_dates:
        api._dates_ok(date(2026, 12, 10), date(2026, 12, 1))
    assert exc_dates.value.status_code == 409

    admin = SimpleNamespace(id=9, user_type="admin")
    owner = SimpleNamespace(id=2, user_type="teacher")
    other = SimpleNamespace(id=3, user_type="teacher")
    api._can_manage(admin, comp)
    api._can_manage(owner, comp)
    with pytest.raises(HTTPException) as exc_manage:
        api._can_manage(other, comp)
    assert exc_manage.value.status_code == 403


def test_add_competition_and_queries():
    db = Mock()
    teacher = SimpleNamespace(id=2, user_type="teacher", firstname="Ada", lastname="L")
    creator = User(
        firstname="Ada",
        lastname="L",
        username="ada",
        email="ada@example.com",
        password="test-hash",
        birthdate=date(2000, 1, 1),
        user_type="teacher",
    )
    req = schemas.Competition(
        name="Math Olympiad",
        description="Annual",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 20),
        prize=True,
    )

    def assign_fields(obj):
        obj.id = 10
        obj.creator = creator

    db.refresh.side_effect = assign_fields
    created = api.add_competition(req, (teacher, db))
    assert isinstance(db.add.call_args.args[0], model.Competition)
    assert created.id == 10
    assert created.creator_name == "Ada L"

    bad_req = schemas.Competition(
        name="Bad",
        description="Dates",
        start_date=date(2026, 12, 20),
        end_date=date(2026, 12, 1),
        prize=False,
    )
    with pytest.raises(HTTPException) as exc_bad:
        api.add_competition(bad_req, (teacher, db))
    assert exc_bad.value.status_code == 409

    comp = SimpleNamespace(
        id=10,
        name="Math Olympiad",
        description="Annual",
        start_date=datetime(2026, 12, 1),
        end_date=datetime(2026, 12, 20),
        prize=True,
        user_id=2,
        creator=teacher,
    )
    db.query.return_value.order_by.return_value.all.return_value = [comp]
    assert len(api.get_all((teacher, db))) == 1

    db.query.return_value.filter.return_value.first.return_value = comp
    assert api.selected_competition(10, (teacher, db)).name == "Math Olympiad"

    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc_missing:
        api.selected_competition(99, (teacher, db))
    assert exc_missing.value.status_code == 404


def test_update_and_destroy_competition():
    db = Mock()
    teacher = SimpleNamespace(id=2, user_type="teacher", firstname="Ada", lastname="L")
    other = SimpleNamespace(id=3, user_type="teacher")
    comp = SimpleNamespace(
        id=10,
        name="Old",
        description="Old",
        start_date=datetime(2026, 12, 1),
        end_date=datetime(2026, 12, 20),
        prize=False,
        user_id=2,
        creator=teacher,
    )
    req = schemas.Competition(
        name="New",
        description="Updated",
        start_date=date(2026, 12, 2),
        end_date=date(2026, 12, 25),
        prize=True,
    )

    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc_404:
        api.update(10, req, (teacher, db))
    assert exc_404.value.status_code == 404

    db.query.return_value.filter.return_value.first.return_value = comp
    with pytest.raises(HTTPException) as exc_403:
        api.update(10, req, (other, db))
    assert exc_403.value.status_code == 403

    updated = api.update(10, req, (teacher, db))
    assert updated.name == "New"
    db.commit.assert_called_once()

    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc_del_404:
        api.destroy(10, (teacher, db))
    assert exc_del_404.value.status_code == 404

    db.query.return_value.filter.return_value.first.return_value = comp
    with pytest.raises(HTTPException) as exc_del_403:
        api.destroy(10, (other, db))
    assert exc_del_403.value.status_code == 403

    res = api.destroy(10, (teacher, db))
    assert res == {"message": "Done"}
    db.delete.assert_called_once_with(comp)
