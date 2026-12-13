from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class Competition(BaseModel):
    name: str
    description: str
    start_date: date
    end_date: date
    prize: bool


class CompetitionOut(BaseModel):
    id: int
    name: str
    description: str
    start_date: date
    end_date: date
    prize: bool
    user_id: int
    creator_name: str | None = None

    model_config = ConfigDict(from_attributes=True)


def as_date(value: date | datetime) -> date:
    if isinstance(value, datetime):
        return value.date()
    return value
