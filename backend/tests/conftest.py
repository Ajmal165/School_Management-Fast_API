import os

# token.py requires SECRET_KEY when modules are imported during tests.
os.environ.setdefault("SECRET_KEY", "pytest-only-secret-key-not-for-production")

# Import all related models so SQLAlchemy can resolve relationship names.
from src.attendance.model import Attendance  # noqa: E402
from src.competition.model import Competition  # noqa: E402
from src.course.model import Course, Enrollment  # noqa: E402
from src.entry.model import Entry  # noqa: E402
from src.user.model import User  # noqa: E402

MODELS = (User, Competition, Entry, Course, Enrollment, Attendance)
