from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.attendance import api, model, schemas


def test_attendance_helpers():
    student = SimpleNamespace(firstname="Maya", lastname="Lin")
    course = SimpleNamespace(id=1, name="Design", teacher_id=2)
    row = SimpleNamespace(
        id=11,
        course_id=1,
        student_id=5,
        day=date(2026, 12, 13),
        status="present",
        marked_by=2,
        student=student,
        course=course,
    )

    out = api._out(row)
    assert out.student_name == "Maya Lin"
    assert out.course_name == "Design"

    row.student = None
    row.course = None
    out_none = api._out(row)
    assert out_none.student_name is None
    assert out_none.course_name is None

    db = Mock()
    admin = SimpleNamespace(id=9, user_type="admin")
    owner = SimpleNamespace(id=2, user_type="teacher")
    other = SimpleNamespace(id=3, user_type="teacher")

    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc_404:
        api._managed_course(db, owner, 1)
    assert exc_404.value.status_code == 404

    db.query.return_value.filter.return_value.first.return_value = course
    assert api._managed_course(db, admin, 1) is course
    assert api._managed_course(db, owner, 1) is course
    with pytest.raises(HTTPException) as exc_403:
        api._managed_course(db, other, 1)
    assert exc_403.value.status_code == 403


def test_mark_attendance():
    db = Mock()
    teacher = SimpleNamespace(id=2, user_type="teacher")
    course = SimpleNamespace(id=1, name="Physics", teacher_id=2)
    student_user = SimpleNamespace(firstname="Aarav", lastname="S")

    req_bad = schemas.AttendanceBulk(
        course_id=1,
        day=date(2026, 12, 13),
        records=[schemas.AttendanceItem(student_id=99, status="present")],
    )
    db.query.return_value.filter.return_value.first.return_value = course
    db.query.return_value.filter.return_value.all.return_value = [
        SimpleNamespace(student_id=5)
    ]
    with pytest.raises(HTTPException) as exc_unenrolled:
        api.mark_attendance(req_bad, (teacher, db))
    assert exc_unenrolled.value.status_code == 409

    existing = SimpleNamespace(
        id=20,
        course_id=1,
        student_id=6,
        day=date(2026, 12, 13),
        status="absent",
        marked_by=2,
        student=student_user,
        course=course,
    )
    req_ok = schemas.AttendanceBulk(
        course_id=1,
        day=date(2026, 12, 13),
        records=[
            schemas.AttendanceItem(student_id=5, status="present"),
            schemas.AttendanceItem(student_id=6, status="present"),
        ],
    )
    db.query.return_value.filter.return_value.all.return_value = [
        SimpleNamespace(student_id=5),
        SimpleNamespace(student_id=6),
    ]
    db.query.return_value.filter.return_value.first.side_effect = [
        course,
        None,
        existing,
    ]

    def hydrate(obj):
        if getattr(obj, "id", None) is None:
            obj.id = 21
            obj.student = student_user
            obj.course = course

    db.refresh.side_effect = hydrate
    saved = api.mark_attendance(req_ok, (teacher, db))
    assert isinstance(db.add.call_args.args[0], model.Attendance)
    assert len(saved) == 2
    assert existing.status == "present"
    db.commit.assert_called_once()


def test_my_and_course_attendance():
    db = Mock()
    student = SimpleNamespace(id=5, user_type="student")
    teacher = SimpleNamespace(id=2, user_type="teacher")
    other = SimpleNamespace(id=3, user_type="teacher")
    course = SimpleNamespace(id=1, name="Physics", teacher_id=2)
    row = SimpleNamespace(
        id=11,
        course_id=1,
        student_id=5,
        day=date(2026, 12, 13),
        status="present",
        marked_by=2,
        student=SimpleNamespace(firstname="Aarav", lastname="S"),
        course=course,
    )

    q = db.query.return_value
    q.filter.return_value = q
    q.order_by.return_value.all.return_value = [row]
    assert len(api.my_attendance((student, db))) == 1

    q.first.return_value = None
    with pytest.raises(HTTPException) as exc_404:
        api.course_attendance(1, (student, db))
    assert exc_404.value.status_code == 404

    q.first.return_value = course
    with pytest.raises(HTTPException) as exc_403:
        api.course_attendance(1, (other, db))
    assert exc_403.value.status_code == 403

    assert len(api.course_attendance(1, (student, db), day=date(2026, 12, 13))) == 1
    assert len(api.course_attendance(1, (teacher, db))) == 1
