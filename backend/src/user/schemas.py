from datetime import date
from enum import Enum

from pydantic import BaseModel, ConfigDict


class UserType(Enum):
    ADMIN = "admin"
    STUDENT = "student"
    TEACHER = "teacher"


class User(BaseModel):
    firstname: str
    lastname: str
    username: str
    email: str
    password: str
    birthdate: date
    user_type: UserType


class Login(BaseModel):
    email: str
    password: str


class Refresh(BaseModel):
    refresh_token: str


class ShowUser(BaseModel):
    id: int
    firstname: str
    lastname: str
    email: str
    username: str
    birthdate: date
    user_type: str

    model_config = ConfigDict(from_attributes=True)


class TokenData(BaseModel):
    email: str | None = None


class UserInDB(User):
    hashed_password: str
