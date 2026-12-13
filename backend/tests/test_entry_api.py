from datetime import date, datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.competition.model import Competition
from src.entry import api, model, schemas
from src.user.model import User


def test_entry_helpers():
    comp = SimpleNamespace(
        id=1,
        name="Science Fair",
        start_date=datetime(2026, 12, 10),
        end_date=datetime(2026, 12, 20),
    )
    creator = SimpleNamespace(firstname="Aarav", lastname="Sharma")
    item = SimpleNamespace(
        id=5,
        name="Aarav",
        title="Solar Pump",
        description="Clean water",
        submission_date=date(2026, 12, 13),
        competition_id=1,
        user_id=3,
        competition=comp,
        creator=creator,
    )

    out = api._out(item)
    assert out.competition_name == "Science Fair"
    assert out.author_name == "Aarav Sharma"

    item.competition = None
    item.creator = None
    out_none = api._out(item)
    assert out_none.competition_name is None
    assert out_none.author_name is None

    query = Mock()
    admin = SimpleNamespace(id=1, user_type="admin")
    teacher = SimpleNamespace(id=2, user_type="teacher")
    student = SimpleNamespace(id=3, user_type="student")
    assert api._visible(query, admin) is query
    api._visible(query, teacher)
    query.join.assert_called_once()
    api._visible(query, student)
    query.filter.assert_called_once()

    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = item
    assert api._get_or_404(db, 5) is item
    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc_404:
        api._get_or_404(db, 99)
    assert exc_404.value.status_code == 404

    api._can_manage(admin, item)
    api._can_manage(student, item)
    with pytest.raises(HTTPException) as exc_403:
        api._can_manage(SimpleNamespace(id=99, user_type="student"), item)
    assert exc_403.value.status_code == 403

    api._competition_open(comp, date(2026, 12, 13))
    with pytest.raises(HTTPException) as exc_early:
        api._competition_open(comp, date(2026, 12, 9))
    assert exc_early.value.status_code == 409
    with pytest.raises(HTTPException) as exc_late:
        api._competition_open(comp, date(2026, 12, 21))
    assert exc_late.value.status_code == 409


def test_create_and_read_entries():
    db = Mock()
    student = User(
        id=3,
        user_type="student",
        firstname="Aarav",
        lastname="S",
        username="aarav",
        email="aarav@example.com",
        password="test-hash",
        birthdate=date(2000, 1, 1),
    )
    comp = Competition(
        id=1,
        name="Science Fair",
        description="Projects",
        start_date=datetime(2026, 12, 10),
        end_date=datetime(2026, 12, 20),
        prize=False,
        user_id=2,
    )
    req = schemas.Entry(
        name="Aarav",
        title="Solar",
        description="Project",
        submission_date=date(2026, 12, 13),
        competition_id=1,
    )

    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc_comp_404:
        api.entry(req, (student, db))
    assert exc_comp_404.value.status_code == 404

    db.query.return_value.filter.return_value.first.return_value = comp

    def fill(obj):
        obj.id = 12
        obj.competition = comp
        obj.creator = student

    db.refresh.side_effect = fill
    created = api.entry(req, (student, db))
    assert isinstance(db.add.call_args.args[0], model.Entry)
    assert created.id == 12
    assert created.competition_name == "Science Fair"

    entry_obj = SimpleNamespace(
        id=12,
        name="Aarav",
        title="Solar",
        description="Project",
        submission_date=date(2026, 12, 13),
        competition_id=1,
        user_id=3,
        competition=comp,
        creator=student,
    )
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [
        entry_obj
    ]
    assert len(api.get_all_entries((student, db))) == 1

    lookup_query = Mock()
    visible_query = Mock()
    lookup_query.filter.return_value.first.return_value = entry_obj
    visible_query.filter.return_value.filter.return_value.first.return_value = entry_obj
    db.query.side_effect = [lookup_query, visible_query]
    assert api.selected_entry(12, (student, db)).title == "Solar"

    lookup_query = Mock()
    visible_query = Mock()
    lookup_query.filter.return_value.first.return_value = entry_obj
    visible_query.filter.return_value.filter.return_value.first.return_value = None
    db.query.side_effect = [lookup_query, visible_query]
    with pytest.raises(HTTPException) as exc_forbidden:
        api.selected_entry(12, (student, db))
    assert exc_forbidden.value.status_code == 403


def test_update_and_delete_entry():
    db = Mock()
    student = SimpleNamespace(
        id=3, user_type="student", firstname="Aarav", lastname="S"
    )
    other = SimpleNamespace(id=8, user_type="student")
    comp = SimpleNamespace(
        id=1,
        name="Science Fair",
        start_date=datetime(2026, 12, 10),
        end_date=datetime(2026, 12, 20),
    )
    entry_obj = SimpleNamespace(
        id=12,
        name="Aarav",
        title="Old",
        description="Old",
        submission_date=date(2026, 12, 13),
        competition_id=1,
        user_id=3,
        competition=comp,
        creator=student,
    )
    req = schemas.Entry(
        name="Aarav",
        title="New",
        description="Updated",
        submission_date=date(2026, 12, 15),
        competition_id=1,
    )

    db.query.return_value.filter.return_value.first.side_effect = [entry_obj, None]
    with pytest.raises(HTTPException) as exc_no_comp:
        api.update_entry(12, req, (student, db))
    assert exc_no_comp.value.status_code == 404

    db.query.return_value.filter.return_value.first.side_effect = [entry_obj]
    with pytest.raises(HTTPException) as exc_forbidden:
        api.update_entry(12, req, (other, db))
    assert exc_forbidden.value.status_code == 403

    db.query.return_value.filter.return_value.first.side_effect = [entry_obj, comp]
    updated = api.update_entry(12, req, (student, db))
    assert updated.title == "New"

    db.query.return_value.filter.return_value.first.side_effect = [entry_obj]
    res = api.destroy(12, (student, db))
    assert res == {"message": "Done"}
    db.delete.assert_called_once_with(entry_obj)
