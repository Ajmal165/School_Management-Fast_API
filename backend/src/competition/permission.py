from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.user.deps import authenticated_user
from src.user.model import User


def teachers_admin(user_db: authenticated_user) -> tuple[User, Session]:
    user, db = user_db
    if user.user_type == "student":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")
    return user, db


def student_admin(user_db: authenticated_user) -> tuple[User, Session]:
    user, db = user_db
    if user.user_type == "teacher":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")
    return user, db


def admin_auth(user_db: authenticated_user) -> tuple[User, Session]:
    user, db = user_db
    if user.user_type != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")
    return user, db


def teacher_auth(user_db: authenticated_user) -> tuple[User, Session]:
    user, db = user_db
    if user.user_type != "teacher":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")
    return user, db


def student_auth(user_db: authenticated_user) -> tuple[User, Session]:
    user, db = user_db
    if user.user_type != "student":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")
    return user, db


teacher_dep = Depends(teachers_admin)
student_dep = Depends(student_admin)
