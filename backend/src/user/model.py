from datetime import date
from enum import Enum

from sqlalchemy import Date, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class UserType(Enum):
    ADMIN = "admin"
    STUDENT = "student"
    TEACHER = "teacher"


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )
    firstname: Mapped[str] = mapped_column(String)
    lastname: Mapped[str] = mapped_column(String)
    username: Mapped[str] = mapped_column(String)
    email: Mapped[str] = mapped_column(String)
    password: Mapped[str] = mapped_column(String)
    birthdate: Mapped[date] = mapped_column(Date)
    user_type: Mapped[str] = mapped_column(
        String, default=UserType.STUDENT.value, nullable=False
    )
    # One User can have multiple Entries
    entries = relationship("Entry", back_populates="creator")
    # One User can create multiple Competitions
    competitions = relationship("Competition", back_populates="creator")
    courses_taught = relationship("Course", back_populates="teacher")
    enrollments = relationship("Enrollment", back_populates="student")
