from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from src.attendance.model import Attendance
from src.competition.permission import student_dep, teacher_dep
from src.course import model, schemas
from src.user.deps import authenticated_user
from src.user.model import User

Router = APIRouter(prefix="/course", tags=["Courses"])


def _teacher_name(course: model.Course) -> str | None:
    if course.teacher is None:
        return None
    return f"{course.teacher.firstname} {course.teacher.lastname}".strip()


def _students(course: model.Course) -> list[schemas.StudentOut]:
    people = []
    for enrollment in course.enrollments:
        student = enrollment.student
        if student is None:
            continue
        people.append(
            schemas.StudentOut(
                id=student.id,
                firstname=student.firstname,
                lastname=student.lastname,
                email=student.email,
                username=student.username,
            )
        )
    return people


def _out(
    course: model.Course, viewer: User, include_students: bool
) -> schemas.CourseOut:
    enrolled = any(item.student_id == viewer.id for item in course.enrollments)
    show_roster = include_students and (
        viewer.user_type == "admin" or course.teacher_id == viewer.id
    )
    return schemas.CourseOut(
        id=course.id,
        name=course.name,
        code=course.code,
        description=course.description,
        teacher_id=course.teacher_id,
        teacher_name=_teacher_name(course),
        student_count=len(course.enrollments),
        enrolled=enrolled,
        students=_students(course) if show_roster else [],
    )


def _get_or_404(db: Session, course_id: int) -> model.Course:
    course = db.query(model.Course).filter(model.Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Course not found"
        )
    return course


def _can_manage(user: User, course: model.Course) -> None:
    if user.user_type != "admin" and course.teacher_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")


@Router.post("/", response_model=schemas.CourseOut)
def create_course(
    request: schemas.CourseCreate,
    user_db: tuple[User, Session] = teacher_dep,
):
    user, db = user_db
    code = request.code.strip().upper()
    if db.query(model.Course).filter(model.Course.code == code).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Course code already exists",
        )

    teacher_id = user.id
    if user.user_type == "admin" and request.teacher_id:
        teacher = db.query(User).filter(User.id == request.teacher_id).first()
        if not teacher or teacher.user_type == "student":
            raise HTTPException(status_code=404, detail="Teacher not found")
        teacher_id = teacher.id

    course = model.Course(
        name=request.name.strip(),
        code=code,
        description=request.description.strip(),
        teacher_id=teacher_id,
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    return _out(course, user, include_students=True)


@Router.get("/", response_model=list[schemas.CourseOut])
def list_courses(user_db: authenticated_user):
    user, db = user_db
    courses = db.query(model.Course).order_by(model.Course.code).all()
    return [_out(course, user, include_students=False) for course in courses]


@Router.get("/{id:int}", response_model=schemas.CourseOut)
def get_course(id: int, user_db: authenticated_user):
    user, db = user_db
    course = _get_or_404(db, id)
    return _out(course, user, include_students=True)


@Router.put("/{id:int}", response_model=schemas.CourseOut)
def update_course(
    id: int,
    request: schemas.CourseCreate,
    user_db: tuple[User, Session] = teacher_dep,
):
    user, db = user_db
    course = _get_or_404(db, id)
    _can_manage(user, course)
    code = request.code.strip().upper()
    taken = (
        db.query(model.Course)
        .filter(model.Course.code == code, model.Course.id != id)
        .first()
    )
    if taken:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Course code already exists",
        )
    course.name = request.name.strip()
    course.code = code
    course.description = request.description.strip()
    db.commit()
    db.refresh(course)
    return _out(course, user, include_students=True)


@Router.delete("/{id:int}")
def delete_course(
    id: int,
    user_db: tuple[User, Session] = teacher_dep,
):
    user, db = user_db
    course = _get_or_404(db, id)
    _can_manage(user, course)
    db.query(Attendance).filter(Attendance.course_id == id).delete(
        synchronize_session=False
    )
    db.query(model.Enrollment).filter(model.Enrollment.course_id == id).delete(
        synchronize_session=False
    )
    db.delete(course)
    db.commit()
    return {"message": "Done"}


@Router.post("/{id:int}/enroll", response_model=schemas.CourseOut)
def enroll(
    id: int,
    user_db: tuple[User, Session] = student_dep,
):
    user, db = user_db
    if user.user_type != "student":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only students can enroll")
    course = _get_or_404(db, id)
    existing = (
        db.query(model.Enrollment)
        .filter(
            model.Enrollment.course_id == course.id,
            model.Enrollment.student_id == user.id,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Already enrolled"
        )
    db.add(model.Enrollment(course_id=course.id, student_id=user.id))
    db.commit()
    db.refresh(course)
    return _out(course, user, include_students=True)


@Router.delete("/{id:int}/enroll")
def leave(
    id: int,
    user_db: tuple[User, Session] = student_dep,
):
    user, db = user_db
    course = _get_or_404(db, id)
    enrollment = (
        db.query(model.Enrollment)
        .filter(
            model.Enrollment.course_id == course.id,
            model.Enrollment.student_id == user.id,
        )
        .first()
    )
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Not enrolled"
        )
    db.delete(enrollment)
    db.commit()
    return {"message": "Done"}
