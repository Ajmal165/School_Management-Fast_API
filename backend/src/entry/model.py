from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Entry(Base):
    __tablename__ = "entry"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String)
    title: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    submission_date: Mapped[date] = mapped_column(Date)
    # Foreign key to User
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"))
    # Foreign key to Competition
    competition_id: Mapped[int] = mapped_column(Integer, ForeignKey("competition.id"))
    # Entry belongs to one User
    creator = relationship("User", back_populates="entries")
    # Entry belongs to one Competition
    competition = relationship("Competition", back_populates="entries")
