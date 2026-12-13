# Import all related models so SQLAlchemy can resolve relationship names.
from src.attendance.model import Attendance
from src.competition.model import Competition
from src.course.model import Course, Enrollment
from src.entry.model import Entry
from src.user.model import User

MODELS = (User, Competition, Entry, Course, Enrollment, Attendance)
