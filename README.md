# Finance Dashboard API

A role-based finance dashboard backend built with **FastAPI**, **SQLAlchemy**, and **MySQL**. Provides user management, financial record CRUD with advanced filtering/pagination, and aggregated dashboard analytics — all secured by JWT authentication and role-based access control.

---

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Running the Application](#running-the-application)
- [Running Tests](#running-tests)
- [API Documentation](#api-documentation)
- [Authentication & Authorization](#authentication--authorization)
- [API Endpoints](#api-endpoints)
- [Design Decisions & Assumptions](#design-decisions--assumptions)
- [Enhancements Implemented](#enhancements-implemented)

---

## Architecture Overview

The application follows a **layered architecture** with clear separation of concerns:

```
Routes (API endpoints)
  ↓
Middleware (Auth / RBAC guards)
  ↓
Services (Business logic)
  ↓
Models (SQLAlchemy ORM)
  ↓
Database (MySQL)
```

Each layer has a single responsibility: routes handle HTTP concerns, services encapsulate business logic and are independently testable, and models define the data schema. Pydantic schemas enforce request/response validation at the boundary.

---

## Tech Stack

| Layer              | Technology                     |
|--------------------|-------------------------------|
| Framework          | FastAPI 0.115                 |
| ORM                | SQLAlchemy 2.0                |
| Database           | MySQL 8+ (via PyMySQL)        |
| Auth               | JWT (python-jose) + bcrypt    |
| Validation         | Pydantic v2                   |
| Rate Limiting      | SlowAPI                       |
| Testing            | pytest + httpx (SQLite in-memory) |
| API Docs           | Auto-generated OpenAPI (Swagger + ReDoc) |

---

## Project Structure

```
finance-dashboard-api/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py          # Register & Login
│   │       │   ├── users.py         # User CRUD (Admin)
│   │       │   ├── records.py       # Financial record CRUD
│   │       │   └── dashboard.py     # Aggregated analytics
│   │       └── router.py           # v1 router aggregator
│   ├── core/
│   │   ├── config.py               # Pydantic Settings (.env)
│   │   └── security.py             # bcrypt hashing, JWT utils
│   ├── db/
│   │   └── session.py              # Engine, SessionLocal, Base
│   ├── middleware/
│   │   └── auth.py                 # get_current_user, require_role
│   ├── models/
│   │   └── models.py               # User, FinancialRecord ORM
│   ├── schemas/
│   │   ├── user.py                 # User request/response schemas
│   │   ├── record.py               # Record request/response schemas
│   │   └── dashboard.py            # Dashboard summary schemas
│   ├── services/
│   │   ├── user_service.py         # User business logic
│   │   ├── record_service.py       # Record business logic
│   │   └── dashboard_service.py    # Aggregation queries
│   ├── tests/
│   │   ├── conftest.py             # Fixtures (SQLite test DB)
│   │   ├── test_auth.py            # 6 auth tests
│   │   ├── test_users.py           # 5 user tests
│   │   ├── test_records.py         # 9 record tests
│   │   └── test_dashboard.py       # 4 dashboard tests
│   └── main.py                     # FastAPI app entry point
├── scripts/
│   └── seed.py                     # DB seeder (demo data)
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup & Installation

### Prerequisites

- Python 3.11+
- MySQL 8+ (running locally or remotely)

### 1. Clone & install dependencies

```bash
git clone <your-repo-url>
cd finance-dashboard-api

python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 2. Create the MySQL database

```sql
CREATE DATABASE finance_dashboard CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Configure environment variables

```bash
cp .env.example .env
# Edit .env with your MySQL credentials and a strong SECRET_KEY
```

Key variables in `.env`:

| Variable                       | Description                          | Default                                          |
|-------------------------------|--------------------------------------|--------------------------------------------------|
| `DATABASE_URL`                | MySQL connection string              | `mysql+pymysql://root:password@localhost:3306/finance_dashboard` |
| `SECRET_KEY`                  | JWT signing secret (change this!)    | `change-me-to-a-random-...`                      |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token TTL in minutes                 | `60`                                             |
| `RATE_LIMIT_PER_MINUTE`       | API rate limit per IP                | `60`                                             |

---

## Running the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Tables are auto-created on startup. To seed demo data (3 users + 6 months of records):

```bash
python -m scripts.seed
```

This creates:

| Username  | Password    | Role    |
|-----------|-------------|---------|
| `admin`   | `Password1` | Admin   |
| `analyst` | `Password1` | Analyst |
| `viewer`  | `Password1` | Viewer  |

---

## Running Tests

Tests use an **in-memory SQLite** database — no MySQL needed:

```bash
python -m pytest app/tests/ -v
```

All 25 tests cover authentication, RBAC enforcement, CRUD operations, input validation, filtering, soft-delete, and dashboard aggregation.

---

## API Documentation

Once the server is running, interactive docs are available at:

- **Swagger UI**: [https://finance-dashboard-apihs.up.railway.app/docs](https://finance-dashboard-apihs.up.railway.app/docs)
- **ReDoc**: [https://finance-dashboard-apihs.up.railway.app/redoc](https://finance-dashboard-apihs.up.railway.app/redoc)
- **OpenAPI JSON**: [https://finance-dashboard-apihs.up.railway.app/openapi.json](https://finance-dashboard-apihs.up.railway.app/openapi.json)

---

## Authentication & Authorization

### JWT Flow

1. Register via `POST /api/v1/auth/register`
2. Login via `POST /api/v1/auth/login` → receive a Bearer token
3. Include the token in subsequent requests: `Authorization: Bearer <token>`

### Role-Based Access Control (RBAC)

| Action                        | Viewer | Analyst | Admin |
|------------------------------|--------|---------|-------|
| View own profile (`/me`)     | ✅     | ✅      | ✅    |
| List/view records            | ✅     | ✅      | ✅    |
| Create/update/delete records | ❌     | ❌      | ✅    |
| View dashboard summary       | ❌     | ✅      | ✅    |
| Manage users                 | ❌     | ❌      | ✅    |

RBAC is enforced via FastAPI dependency injection (`require_role`, `require_roles`) — applied at the route level.

---

## API Endpoints

### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/`      | Health check |

### Authentication
| Method | Endpoint              | Description          |
|--------|-----------------------|----------------------|
| POST   | `/api/v1/auth/register` | Register a new user |
| POST   | `/api/v1/auth/login`    | Login, get JWT      |

### Users (Admin only, except `/me`)
| Method | Endpoint               | Description           |
|--------|------------------------|-----------------------|
| GET    | `/api/v1/users/me`     | Current user profile  |
| GET    | `/api/v1/users`        | List users (paginated, searchable) |
| GET    | `/api/v1/users/{id}`   | Get user by ID        |
| PUT    | `/api/v1/users/{id}`   | Update user (role, status, etc.) |
| DELETE | `/api/v1/users/{id}`   | Soft-delete user      |

### Financial Records
| Method | Endpoint                 | Auth Required | Description |
|--------|--------------------------|---------------|-------------|
| GET    | `/api/v1/records`        | Any role      | List with filtering, sorting, pagination |
| GET    | `/api/v1/records/{id}`   | Any role      | Get single record |
| POST   | `/api/v1/records`        | Admin         | Create record |
| PUT    | `/api/v1/records/{id}`   | Admin         | Update record |
| DELETE | `/api/v1/records/{id}`   | Admin         | Soft-delete record |

**Supported filters** (query params): `type`, `category`, `date_from`, `date_to`, `amount_min`, `amount_max`, `search`, `sort_by`, `sort_order`, `page`, `per_page`

### Dashboard (Analyst + Admin)
| Method | Endpoint                   | Description |
|--------|----------------------------|-------------|
| GET    | `/api/v1/dashboard/summary` | Aggregated summary with optional date range filter |

Returns: total income, total expenses, net balance, record count, category-wise totals, monthly trends, and recent activity (last 10 records).

---

## Design Decisions & Assumptions

1. **Roles stored as ENUM on user table**: Three fixed roles (viewer, analyst, admin) don't justify a separate roles/permissions table. This keeps the data model simple and queries fast.

2. **Soft-delete via `deleted_at` timestamp**: Records and users are never physically removed, enabling audit trails and potential restoration. All queries filter `WHERE deleted_at IS NULL`.

3. **Service layer pattern**: Business logic lives in service classes, not route handlers. This makes the code testable in isolation and keeps routes thin.

4. **Decimal for money**: All amounts use `DECIMAL(14,2)` — never floats — to avoid floating-point precision issues in financial calculations.

5. **SQLite for tests**: Tests use in-memory SQLite for speed and zero-config CI. The dashboard service uses `strftime()` which works on both MySQL and SQLite.

6. **Password rules**: Minimum 8 characters, at least one uppercase letter, at least one digit. Passwords are hashed with bcrypt.

7. **Category normalization**: Categories are auto-normalized to Title Case on write (e.g., "groceries" → "Groceries") for consistent aggregation.

8. **API versioning**: All endpoints are under `/api/v1/` to support future breaking changes without disrupting existing clients.

9. **Rate limiting**: Global rate limit of 60 requests/minute per IP address, configurable via environment variable.

---

## Enhancements Implemented

Beyond the core requirements, the following enhancements have been added:

- ✅ **JWT Authentication** – Stateless token-based auth with configurable expiry
- ✅ **Pagination & Search** – Cursor-based pagination + full-text search on records and users
- ✅ **Soft Deletes** – `deleted_at` timestamps on both tables for audit safety
- ✅ **Rate Limiting** – Per-IP throttling via SlowAPI (configurable)
- ✅ **25 Unit/Integration Tests** – Full test suite covering auth, RBAC, CRUD, validation, and aggregation
- ✅ **Auto-generated API Documentation** – Swagger UI and ReDoc at `/docs` and `/redoc`
- ✅ **Input Validation** – Pydantic v2 schemas with custom validators (password strength, category normalization)
- ✅ **CORS Middleware** – Configured for frontend integration
- ✅ **Database Seeder** – One-command demo data population
- ✅ **Global Error Handler** – Unhandled exceptions return JSON, not HTML
- ✅ **Environment Configuration** – Pydantic Settings with `.env` file support
