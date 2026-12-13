from datetime import date

from pydantic import BaseModel, ConfigDict


class Entry(BaseModel):
    name: str
    title: str
    description: str
    submission_date: date
    competition_id: int


class EntryOut(BaseModel):
    id: int
    name: str
    title: str
    description: str
    submission_date: date
    competition_id: int
    user_id: int
    competition_name: str | None = None
    author_name: str | None = None

    model_config = ConfigDict(from_attributes=True)
