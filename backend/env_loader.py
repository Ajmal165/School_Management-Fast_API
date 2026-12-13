import os
from pathlib import Path

from dotenv import load_dotenv

# Backend root directory and repository root directory
BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

# Load .env from backend/.env or repository-root .env
for env_path in (BASE_DIR / ".env", ROOT_DIR / ".env"):
    if env_path.exists():
        load_dotenv(env_path)
        break


def env(key, default=None):
    return os.getenv(key, default)
