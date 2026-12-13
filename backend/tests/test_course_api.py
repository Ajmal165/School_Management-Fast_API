from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.course import api, model, schemas
from src.user.model import User


def test_course_helpers():
    teacher = SimpleNamespace(firstname="Grace", lastname="Hopper")
    student = SimpleNamespace(
        id=10,
        firstname="Linus",
        lastname="Torvalds",
        email="linus@example.com",
        username="linus",
    )
    course = SimpleNamespace(
        id=1,
        name="Compilers",
        code="CS-401",
        description="Parsing",
        teacher_id=2,
        teacher=teacher,
        enrollments=[
            SimpleNamespace(student_id=10, student=student),
            SimpleNamespace(student_id=11, student=None),
        ],
    )

    assert api._teacher_name(course) == "Grace Hopper"
    assert api._teacher_name(SimpleNamespace(teacher=None)) is None
    assert len(api._students(course)) == 1

    owner = SimpleNamespace(id=2, user_type="teacher")
    admin = SimpleNamespace(id=99, user_type="admin")
    enrolled_student = SimpleNamespace(id=10, user_type="student")

    owner_out = api._out(course, owner, include_students=True)
    assert owner_out.student_count == 2
    assert len(owner_out.students) == 1

    admin_out = api._out(course, admin, include_students=True)
    assert len(admin_out.students) == 1

    student_out = api._out(course, enrolled_student, include_students=True)
    assert student_out.enrolled is True
    assert student_out.students == []

    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = course
    assert api._get_or_404(db, 1) is course
    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc_404:
        api._get_or_404(db, 1)
    assert exc_404.value.status_code == 404

    api._can_manage(admin, course)
    api._can_manage(owner, course)
    with pytest.raises(HTTPException) as exc_403:
        api._can_manage(SimpleNamespace(id=5, user_type="teacher"), course)
    assert exc_403.value.status_code == 403


def test_create_list_and_get_course():
    db = Mock()
    teacher = SimpleNamespace(
        id=2, user_type="teacher", firstname="Grace", lastname="H"
    )
    teacher_record = User(
        id=2,
        firstname="Grace",
        lastname="H",
        username="grace",
        email="grace@example.com",
        password="test-hash",
        birthdate=date(2000, 1, 1),
        user_type="teacher",
    )
    admin = SimpleNamespace(id=1, user_type="admin", firstname="Root", lastname="A")
    req = schemas.CourseCreate(
        name="  Physics ",
        code=" phys-101 ",
        description=" Mechanics ",
    )

    db.query.return_value.filter.return_value.first.return_value = object()
    with pytest.raises(HTTPException) as exc_dup:
        api.create_course(req, (teacher, db))
    assert exc_dup.value.status_code == 409

    db.query.return_value.filter.return_value.first.return_value = None

    def hydrate(obj):
        obj.id = 7
        obj.teacher = teacher_record
        obj.enrollments = []

    db.refresh.side_effect = hydrate
    created = api.create_course(req, (teacher, db))
    assert isinstance(db.add.call_args.args[0], model.Course)
    assert created.code == "PHYS-101"
    assert created.name == "Physics"

    # Admin assigning an invalid or student teacher_id fails with 404
    bad_assign = schemas.CourseCreate(
        name="Math",
        code="MATH-101",
        description="Algebra",
        teacher_id=50,
    )
    student_user = SimpleNamespace(id=50, user_type="student")
    db.query.return_value.filter.return_value.first.side_effect = [None, student_user]
    with pytest.raises(HTTPException) as exc_teacher:
        api.create_course(bad_assign, (admin, db))
    assert exc_teacher.value.status_code == 404

    # Admin assigning valid teacher succeeds
    db.query.return_value.filter.return_value.first.side_effect = [None, teacher]
    created_admin = api.create_course(bad_assign, (admin, db))
    assert created_admin.teacher_id == 2

    course_obj = SimpleNamespace(
        id=7,
        name="Physics",
        code="PHYS-101",
        description="Mechanics",
        teacher_id=2,
        teacher=teacher,
        enrollments=[],
    )
    db.query.return_value.order_by.return_value.all.return_value = [course_obj]
    assert len(api.list_courses((teacher, db))) == 1

    db.query.return_value.filter.return_value.first.side_effect = [course_obj]
    assert api.get_course(7, (teacher, db)).code == "PHYS-101"


def test_update_delete_enroll_and_leave_course():
    db = Mock()
    teacher = SimpleNamespace(
        id=2, user_type="teacher", firstname="Grace", lastname="H"
    )
    student = SimpleNamespace(
        id=10, user_type="student", firstname="Stu", lastname="Dent"
    )
    course = SimpleNamespace(
        id=7,
        name="Physics",
        code="PHYS-101",
        description="Mechanics",
        teacher_id=2,
        teacher=teacher,
        enrollments=[],
    )
    req = schemas.CourseCreate(
        name="Advanced Physics",
        code="phys-201",
        description="Waves",
    )

    db.query.return_value.filter.return_value.first.side_effect = [course, object()]
    with pytest.raises(HTTPException) as exc_code:
        api.update_course(7, req, (teacher, db))
    assert exc_code.value.status_code == 409

    db.query.return_value.filter.return_value.first.side_effect = [course, None]
    updated = api.update_course(7, req, (teacher, db))
    assert updated.code == "PHYS-201"
    assert updated.name == "Advanced Physics"

    db.query.return_value.filter.return_value.first.side_effect = [course]
    assert api.delete_course(7, (teacher, db)) == {"message": "Done"}
    db.delete.assert_called_once_with(course)

    # Enroll rules
    admin = SimpleNamespace(id=1, user_type="admin")
    with pytest.raises(HTTPException) as exc_admin_enroll:
        api.enroll(7, (admin, db))
    assert exc_admin_enroll.value.status_code == 403

    db.query.return_value.filter.return_value.first.side_effect = [course, object()]
    with pytest.raises(HTTPException) as exc_dup_enroll:
        api.enroll(7, (student, db))
    assert exc_dup_enroll.value.status_code == 409

    db.query.return_value.filter.return_value.first.side_effect = [course, None]
    enrolled_res = api.enroll(7, (student, db))
    assert enrolled_res.code == "PHYS-201"

    # Leave rules
    db.query.return_value.filter.return_value.first.side_effect = [course, None]
    with pytest.raises(HTTPException) as exc_not_enrolled:
        api.leave(7, (student, db))
    assert exc_not_enrolled.value.status_code == 404

    enrollment = SimpleNamespace(id=99)
    db.query.return_value.filter.return_value.first.side_effect = [course, enrollment]
    assert api.leave(7, (student, db)) == {"message": "Done"}
    db.delete.assert_called_with(enrollment)
