from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict


class AttendanceItem(BaseModel):
    student_id: int
    status: Literal["present", "absent"]


class AttendanceBulk(BaseModel):
    course_id: int
    day: date
    records: list[AttendanceItem]


class AttendanceOut(BaseModel):
    id: int
    course_id: int
    student_id: int
    day: date
    status: str
    marked_by: int
    student_name: str | None = None
    course_name: str | None = None

    model_config = ConfigDict(from_attributes=True)
