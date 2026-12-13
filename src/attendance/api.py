from datetime import date

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from src.attendance import model, schemas
from src.competition.permission import teacher_dep
from src.course.model import Course, Enrollment
from src.user.deps import authenticated_user
from src.user.model import User

Router = APIRouter(prefix="/attendance", tags=["Attendance"])


def _out(row: model.Attendance) -> schemas.AttendanceOut:
    student_name = None
    if row.student is not None:
        student_name = f"{row.student.firstname} {row.student.lastname}".strip()
    course_name = row.course.name if row.course is not None else None
    return schemas.AttendanceOut(
        id=row.id,
        course_id=row.course_id,
        student_id=row.student_id,
        day=row.day,
        status=row.status,
        marked_by=row.marked_by,
        student_name=student_name,
        course_name=course_name,
    )


def _managed_course(db: Session, user: User, course_id: int) -> Course:
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Course not found"
        )
    if user.user_type != "admin" and course.teacher_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")
    return course


@Router.post("/", response_model=list[schemas.AttendanceOut])
def mark_attendance(
    request: schemas.AttendanceBulk,
    user_db: tuple[User, Session] = teacher_dep,
):
    user, db = user_db
    course = _managed_course(db, user, request.course_id)
    enrolled_ids = {
        row.student_id
        for row in db.query(Enrollment).filter(Enrollment.course_id == course.id).all()
    }
    saved = []
    for record in request.records:
        if record.student_id not in enrolled_ids:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Student is not enrolled in this course",
            )
        existing = (
            db.query(model.Attendance)
            .filter(
                model.Attendance.course_id == course.id,
                model.Attendance.student_id == record.student_id,
                model.Attendance.day == request.day,
            )
            .first()
        )
        if existing:
            existing.status = record.status
            existing.marked_by = user.id
            saved.append(existing)
        else:
            created = model.Attendance(
                course_id=course.id,
                student_id=record.student_id,
                day=request.day,
                status=record.status,
                marked_by=user.id,
            )
            db.add(created)
            saved.append(created)
    db.commit()
    for row in saved:
        db.refresh(row)
    return [_out(row) for row in saved]


@Router.get("/me", response_model=list[schemas.AttendanceOut])
def my_attendance(user_db: authenticated_user):
    user, db = user_db
    rows = (
        db.query(model.Attendance)
        .filter(model.Attendance.student_id == user.id)
        .order_by(model.Attendance.day.desc())
        .all()
    )
    return [_out(row) for row in rows]


@Router.get("/course/{course_id}", response_model=list[schemas.AttendanceOut])
def course_attendance(
    course_id: int,
    user_db: authenticated_user,
    day: date | None = None,
):
    user, db = user_db
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Course not found"
        )

    query = db.query(model.Attendance).filter(model.Attendance.course_id == course_id)
    if user.user_type == "student":
        query = query.filter(model.Attendance.student_id == user.id)
    elif user.user_type != "admin" and course.teacher_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")

    if day:
        query = query.filter(model.Attendance.day == day)
    rows = query.order_by(model.Attendance.day.desc()).all()
    return [_out(row) for row in rows]
