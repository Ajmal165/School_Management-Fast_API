from sqlalchemy import Column, Date, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from database import Base


class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (
        UniqueConstraint(
            "course_id",
            "student_id",
            "day",
            name="uq_attendance_day",
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("course.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    day = Column(Date, nullable=False)
    status = Column(String, nullable=False)
    marked_by = Column(Integer, ForeignKey("user.id"), nullable=False)
    course = relationship("Course")
    student = relationship("User", foreign_keys=[student_id])
    marker = relationship("User", foreign_keys=[marked_by])
