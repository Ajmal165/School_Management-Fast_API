from pydantic import BaseModel, ConfigDict


class CourseCreate(BaseModel):
    name: str
    code: str
    description: str
    teacher_id: int | None = None


class StudentOut(BaseModel):
    id: int
    firstname: str
    lastname: str
    email: str
    username: str

    model_config = ConfigDict(from_attributes=True)


class CourseOut(BaseModel):
    id: int
    name: str
    code: str
    description: str
    teacher_id: int
    teacher_name: str | None = None
    student_count: int = 0
    enrolled: bool = False
    students: list[StudentOut] = []

    model_config = ConfigDict(from_attributes=True)
