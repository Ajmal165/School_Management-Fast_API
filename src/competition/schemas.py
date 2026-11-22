from datetime import date

from pydantic import BaseModel


class Competition(BaseModel):
    name: str
    description: str
    start_date: date
    end_date: date
    prize: bool

    class Config:
        from_attributes = True
