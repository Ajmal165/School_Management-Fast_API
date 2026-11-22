from datetime import date

from pydantic import BaseModel


class Entry(BaseModel):
    name: str
    title: str
    description: str
    submission_date: date
    competition_id: int

    class Config:
        from_attribute = True
