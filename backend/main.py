from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

import src.attendance.model  # noqa: F401
import src.competition.model  # noqa: F401
import src.course.model  # noqa: F401
import src.entry.model  # noqa: F401
import src.user.model  # noqa: F401
from database import engine
from env_loader import env
from src.attendance import api as attendance_api
from src.competition import api as competion_api
from src.course import api as course_api
from src.entry import api as entry_api
from src.user import api as user_api
from src.user.deps import db_dep
from src.user.model import Base

app = FastAPI(debug=env("DEBUG", "false").lower() == "true")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(engine)

app.include_router(user_api.Router)
app.include_router(entry_api.Router)
app.include_router(competion_api.Router)
app.include_router(course_api.Router)
app.include_router(attendance_api.Router)


@app.get("/")
def home():
    return {"message": "Welcome to FastAPI"}


@app.get("/health")
def health(db: Session = db_dep):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}
