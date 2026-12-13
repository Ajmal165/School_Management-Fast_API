# School Management System

A full-stack school management application with a FastAPI backend and a React,
TypeScript, and Vite frontend. It provides role-based tools for students,
teachers, and administrators to manage courses, attendance, competitions, and
student entries.

## Features

- User registration and login with bcrypt password hashing
- JWT access and refresh tokens
- Roles: `student`, `teacher`, and `admin`
- Course creation and management, student enrollment, and course rosters
- Attendance marking and role-scoped attendance views
- Competition management and competition entry submissions
- React frontend with authenticated routes and automatic access-token refresh

## Project layout

```text
school_management/
├── backend/
│   ├── alembic/                 # Database migration files
│   ├── src/
│   │   ├── attendance/
│   │   ├── competition/
│   │   ├── course/
│   │   ├── entry/
│   │   └── user/
│   ├── tests/                   # Backend pytest suite
│   ├── database.py
│   ├── env_loader.py
│   ├── main.py                  # FastAPI application
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── api.ts
│   │   ├── auth.tsx
│   │   └── App.tsx               # React Router routes
│   ├── package.json
│   └── vite.config.ts            # Proxies API requests to FastAPI
├── .github/workflows/
└── README.md
```

## Requirements

- Python 3.11 or newer
- PostgreSQL
- Node.js 18 or newer and npm

## Configuration

Create a PostgreSQL database before starting the API. For example, if
PostgreSQL command-line tools are configured for your local server:

```bash
createdb school_db
```

Create a `.env` file in `backend/` (or at the repository root) with your local
database credentials and a private JWT signing key:

```env
DB_ENGINE=postgresql
DB_NAME=school_db
DB_USERNAME=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
SECRET_KEY=replace_with_a_generated_secret
DEBUG=false
```

Generate a signing key locally:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

`backend/env_loader.py` loads `backend/.env` if it exists; otherwise it loads
the repository-root `.env`. Use one file to avoid confusion. Do not commit the
`.env` file or share its secrets.

## Run the application

Run the backend and frontend in separate terminals.

### 1. Start the backend

From the repository root:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

On Windows, activate the virtual environment with:

```powershell
.venv\Scripts\activate
```

The API is at `http://127.0.0.1:8000`. The app creates missing tables from its
SQLAlchemy models at startup; it does not create the PostgreSQL database
itself.

- Health check: <http://127.0.0.1:8000/health>
- Swagger API docs: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

### 2. Start the frontend

In another terminal, from the repository root:

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1
```

Open <http://127.0.0.1:5173>.

The frontend page routes are handled by React Router:

- `/register`
- `/login`
- `/`
- `/courses`, `/courses/new`, `/courses/:id`, `/courses/:id/edit`
- `/competitions`, `/competitions/new`, `/competitions/:id`,
  `/competitions/:id/edit`
- `/entries`
- `/profile`

The Vite development server proxies API requests to port `8000`. For example,
the registration page is `http://127.0.0.1:5173/register`, while the backend
registration API is `POST http://127.0.0.1:8000/user/register`. Opening
`GET /register` on the backend returns 404; the API accepts a `POST` at
`/user/register`.

## API overview

| Area | Routes |
| --- | --- |
| Health | `GET /`, `GET /health` |
| Users | `POST /user/register`, `POST /user/login`, `POST /user/refresh`, `GET /user/me`, `GET /user/show/{id}` |
| Courses | `POST /course/`, `GET /course/`, `GET /course/{id}`, `PUT /course/{id}`, `DELETE /course/{id}`, `POST /course/{id}/enroll`, `DELETE /course/{id}/enroll` |
| Attendance | `POST /attendance/`, `GET /attendance/me`, `GET /attendance/course/{course_id}` |
| Competitions | `POST /competition/`, `GET /competition/`, `GET /competition/{id}`, `PUT /competition/{id}`, `DELETE /competition/{id}` |
| Entries | `POST /entry/`, `GET /entry/`, `GET /entry/{id}`, `PUT /entry/{id}`, `DELETE /entry/{id}` |

Most protected API routes require an access token in the HTTP Bearer
Authorization header. Log in using `POST /user/login`, then use the returned
`access_token`. In Swagger, click **Authorize** and enter the token.

## Roles and account safety

Public registration supports student and teacher accounts. Admin registration
is disabled; a trusted operator must provision an administrator account
separately. Do not make admin account creation publicly available.

Route permissions are enforced by the backend, not just by the frontend. The
frontend stores access and refresh tokens in browser local storage, so this
development setup should not be treated as a production deployment without a
security review.

## Tests and checks

From the repository root, install the backend dependencies and pytest:

```bash
cd backend
python -m pip install -r requirements.txt
python -m pip install pytest
python -m pytest -q
```

Run Ruff checks from `backend/`:

```bash
python -m ruff check .
python -m ruff format --check .
```

Build and type-check the frontend from `frontend/`:

```bash
npm run build
```

## Troubleshooting

- **Backend returns 404 for `/register`:** use the frontend URL
  `http://127.0.0.1:5173/register`. The backend registration endpoint is
  `POST /user/register`.
- **Database connection error:** check PostgreSQL is running, the database
  exists, and the `.env` values match your PostgreSQL setup.
- **Frontend cannot reach API:** start the backend on port `8000` and the Vite
  server on port `5173`; requests are proxied by `frontend/vite.config.ts`.
- **401 Unauthorized:** log in again and send a current access token. The
  frontend attempts to refresh an expired access token when a refresh token is
  available.
