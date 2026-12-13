# School Management System

A full-stack school management application built with a **FastAPI + PostgreSQL** backend and a **React + TypeScript + Vite** frontend (`North Hall`). It supports role-based workflows for **students**, **teachers**, and **admins** across user authentication, courses, enrollment, attendance, competitions, and student entries.

---

## Features

- **Authentication & Role-Based Access (`src/user/`)**
  - User registration and login with `bcrypt` password hashing
  - JWT access and refresh tokens (`PyJWT`) with automatic token refresh in the frontend
  - Roles: `student`, `teacher`, and `admin`
- **Courses & Enrollment (`src/course/`)**
  - Teachers and admins can create, edit, and delete courses with unique uppercase course codes
  - Students can enroll in and leave courses
- **Attendance Tracking (`src/attendance/`)**
  - Course teachers and admins can mark bulk `present` / `absent` attendance per date for enrolled students
  - Students can view their own attendance records; teachers/admins can review course rosters by date
- **Competitions & Entries (`src/competition/`, `src/entry/`)**
  - Teachers and admins can create, update, and delete competitions with start/end dates and prize flags
  - Students (and admins) can submit, edit, and delete competition entries within the active competition date window
  - Role-scoped entry visibility (`admin` sees all, `teacher` sees entries for their competitions, `student` sees their own)

---

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy, PostgreSQL (`psycopg`), Pydantic, PyJWT, bcrypt, Alembic, Uvicorn
- **Frontend:** React 18, TypeScript, Vite 6, React Router DOM 6
- **Quality & Testing:** `pytest`, `ruff` (CI via `.github/workflows/ruff.yml`)

---

## Project Structure

```text
school_management/
├── .github/workflows/ruff.yml   # Ruff lint & format CI workflow
├── alembic/                     # Database migrations
├── frontend/                    # React + TypeScript + Vite web app
│   ├── src/
│   │   ├── components/          # Layout & UI primitives
│   │   ├── pages/               # Dashboard, Auth, Courses, Competitions, Entries, Profile
│   │   ├── api.ts               # Fetch wrapper with Bearer auth & refresh flow
│   │   ├── auth.tsx             # AuthContext & RequireAuth guard
│   │   ├── App.tsx              # Client-side routes
│   │   └── types.ts             # Shared TypeScript types & helpers
│   ├── package.json
│   └── vite.config.ts           # Dev server & backend API proxy
├── src/
│   ├── attendance/              # Attendance model, schemas, and API router
│   ├── competition/             # Competition model, schemas, permissions, and API router
│   ├── course/                  # Course & Enrollment models, schemas, and API router
│   ├── entry/                   # Competition Entry model, schemas, and API router
│   └── user/                    # User model, schemas, JWT helpers, dependencies, and API router
├── tests/                       # Pytest test suite
├── alembic.ini
├── database.py                  # SQLAlchemy engine & session dependency
├── env_loader.py                # Loads project-root .env
├── main.py                      # FastAPI app, CORS, table creation, and router wiring
├── pyproject.toml               # Ruff configuration
└── requirements.txt             # Python dependencies
```

---

## Local Setup & Running the App

Run the full application locally using **two terminals**.

### 1. Start PostgreSQL & Configure `.env`

1. Ensure PostgreSQL is running locally on `localhost:5432` and create the database:
   ```bash
   createdb school_db
   ```
2. Create or update `.env` in the repository root (`.env` is ignored by `.gitignore`). Generate a `SECRET_KEY` with:
   ```bash
   python3 -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
   Example `.env`:
   ```env
   DB_ENGINE=postgresql
   DB_NAME=school_db
   DB_USERNAME=ajmal4619
   DB_PASSWORD=your_db_password
   DB_HOST=localhost
   DB_PORT=5432
   SECRET_KEY=your_generated_secret_key
   DEBUG=false
   ```

### 2. Terminal 1 — Backend (FastAPI)

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

python -m pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

`main.py` creates any missing tables from the SQLAlchemy model metadata on startup.

Verify the backend:
- Health check: `http://127.0.0.1:8000/health`
- Swagger UI: `http://127.0.0.1:8000/docs`

### 3. Terminal 2 — Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1
```

Open **`http://127.0.0.1:5173`** in your browser.

- Client-side routes (`/register`, `/login`, `/courses`, `/competitions`, `/entries`, `/profile`) are handled by React Router (`frontend/src/App.tsx`).
- API calls (`/user/`, `/competition/`, `/entry/`, `/course/`, `/attendance/`, `/health`) are proxied to `http://127.0.0.1:8000` by `frontend/vite.config.ts`.

---

## Security Caution

> **Local-only warning:** The public registration page (`/register`) and `POST /user/register` currently allow selecting the `admin` role without server-side restriction. Use this configuration **only for local development** until admin creation is restricted on the backend.

---

## API Overview

| Module | Endpoints |
| :--- | :--- |
| **Health** | `GET /`, `GET /health` |
| **Users (`/user`)** | `POST /user/register`, `POST /user/login`, `POST /user/refresh`, `GET /user/me`, `GET /user/show/{id}` |
| **Courses (`/course`)** | `POST /course/`, `GET /course/`, `GET /course/{id}`, `PUT /course/{id}`, `DELETE /course/{id}`, `POST /course/{id}/enroll`, `DELETE /course/{id}/enroll` |
| **Attendance (`/attendance`)** | `POST /attendance/`, `GET /attendance/me`, `GET /attendance/course/{course_id}` |
| **Competitions (`/competition`)** | `POST /competition/`, `GET /competition/`, `GET /competition/{id}`, `PUT /competition/{id}`, `DELETE /competition/{id}` |
| **Entries (`/entry`)** | `POST /entry/`, `GET /entry/`, `GET /entry/{id}`, `PUT /entry/{id}`, `DELETE /entry/{id}` |

---

## Tests & Checks

- **Backend unit tests:**
  ```bash
  pytest
  ```
- **Backend lint & format check:**
  ```bash
  ruff check .
  ruff format --check .
  ```
- **Frontend type-check & production build:**
  ```bash
  cd frontend
  npm run build
  ```
