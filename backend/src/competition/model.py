from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Competition(Base):
    __tablename__ = "competition"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, index=True)
    description: Mapped[str] = mapped_column(String, index=True)
    start_date: Mapped[datetime] = mapped_column(DateTime)
    end_date: Mapped[datetime] = mapped_column(DateTime)
    prize: Mapped[bool] = mapped_column(Boolean)
    # Foreign key to User
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"))
    # Competition belongs to one User (creator)
    creator = relationship("User", back_populates="competitions")
    # One Competition can have multiple Entries
    entries = relationship("Entry", back_populates="competition")
