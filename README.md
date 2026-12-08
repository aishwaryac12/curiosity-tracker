# Curiosity Tracker v0.1

A FastAPI backend that stores interesting articles/resources and classifies them using Laya AI.

---

# Tech Stack

## Backend

- FastAPI
- Uvicorn
- SQLAlchemy
- Pydantic
- PostgreSQL
- psycopg2-binary
- Laya AI

## Database

PostgreSQL

Connection string:

```python
postgresql+psycopg2://postgres:root@localhost:5432/postgres
```

Configured in:

```text
backend/database.py
```

---

# Python Setup

## IMPORTANT

Use:

```text
Python 3.15.x
```

for this project.

Do NOT use the uv-managed Python installation.

Reason:

- Windows Smart App Control blocks some native modules loaded by uv-managed Python.
- System-installed Python 3.15 works correctly.

Verify:

```powershell
python --version
```

Expected:

```text
Python 3.15.x
```

---

# Package Manager

Use:

```text
pip
```

NOT:

```text
uv pip
```

NOT:

```text
uv run
```

All package installs should use:

```powershell
python -m pip
```

---

# Create Virtual Environment

From project root:

```powershell
cd D:\projects\curiosity_tracker_versions\curiosity_tracker_v0.1
```

Create venv:

```powershell
python -m venv .venv
```

Activate:

```powershell
.venv\Scripts\Activate.ps1
```

Verify:

```powershell
python --version
```

Expected:

```text
Python 3.15.x
```

---

# Install Dependencies

```powershell
python -m pip install -r backend\requirements.txt
```

---

# Current Requirements

```txt
fastapi
uvicorn
supabase
laya
pydantic
email-validator
sqlalchemy==1.4.54
psycopg2-binary
```

## Why SQLAlchemy 1.4?

SQLAlchemy 2.x loads:

```text
_collections_cy.cp315-win_amd64.pyd
```

which is blocked by Windows Smart App Control.

Version:

```text
1.4.54
```

works correctly.

---

# Start Backend

From project root:

```powershell
python -m uvicorn backend.main:app --reload
```

Expected:

```text
INFO: Uvicorn running on http://127.0.0.1:8000
```

---

# API Documentation

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Redoc:

```text
http://127.0.0.1:8000/redoc
```

---

# Project Structure

```text
curiosity_tracker_v0.1/
│
├── backend/
│   ├── database.py
│   ├── db_models.py
│   ├── laya_service.py
│   ├── schemas.py
│   ├── main.py
│   └── requirements.txt
│
├── extension/
│
├── supabase/
│
├── .venv/
│
└── README.md
```

---

# Database Layer

## database.py

Responsible for:

- Creating SQLAlchemy engine
- Creating SessionLocal
- Defining Base model
- Providing database dependency

Exports:

```python
engine
SessionLocal
Base
get_db
```

---

## db_models.py

Contains SQLAlchemy models.

Current models:

```python
User
SavedItems
```

---

## schemas.py

Contains Pydantic request/response models.

Examples:

```python
UserCreate
UserResponse

SavedItemCreate
SavedItemResponse
```

---

# Current API Endpoints

## Health Check

```http
GET /
```

Response:

```json
{
  "message": "Hello World"
}
```

---

## Create User

```http
POST /api/users
```

Request:

```json
{
  "email": "user@test.com",
  "password": "secret-password"
}
```

Passwords are hashed with bcrypt before being stored. Because bcrypt supports at most
72 UTF-8 bytes, longer passwords are rejected.

Response:

```json
{
  "id": 1,
  "email": "user@test.com"
}
```

---

# SQLAlchemy Notes

Because SQLAlchemy 1.4 is being used:

Use:

```python
from sqlalchemy.orm import declarative_base
```

and

```python
Base = declarative_base()
```

Do NOT use:

```python
DeclarativeBase
Mapped
mapped_column
```

These belong to SQLAlchemy 2.x.

Instead use:

```python
Column()
```

Example:

```python
id = Column(Integer, primary_key=True)
name = Column(String)
```

---

# PostgreSQL

Ensure PostgreSQL is running.

The backend reads `DATABASE_URL` from the root `.env` file:

```env
DATABASE_URL=postgresql+psycopg2://postgres:root@localhost:5432/postgres
```

Verify connection:

```powershell
psql -U postgres
```

Current credentials:

```text
User: postgres
Password: root
Database: postgres
Port: 5432
```

These local connection details are configured in:

```text
.env
```

---

# Common Commands

Activate venv:

```powershell
.venv\Scripts\Activate.ps1
```

Install package:

```powershell
python -m pip install package_name
```

Install from requirements:

```powershell
python -m pip install -r backend\requirements.txt
```

Run backend:

```powershell
python -m uvicorn backend.main:app --reload
```

Show installed packages:

```powershell
python -m pip list
```

Show SQLAlchemy version:

```powershell
python -c "import sqlalchemy; print(sqlalchemy.__version__)"
```

Deactivate venv:

```powershell
deactivate
```

---

# Known Windows Issue

Smart App Control blocks:

```text
SQLAlchemy 2.x native extensions
uv-managed Python runtime
some unsigned .pyd files
```

Current workaround:

```text
System Python 3.15
SQLAlchemy 1.4.54
pip-based workflow
```

This setup is currently confirmed working.