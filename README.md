# Timesheet Management System (FastAPI + PostgreSQL)

A **FastAPI-based** backend for managing companies, projects, users, tasks, timesheets, and leaves — built with **SQLAlchemy ORM** and **PostgreSQL**.  
This project includes authentication via JWT tokens and role-based access control for `admin`, `company`, and `staff` users.

---

## Features

**Authentication & Authorization**
- JWT-based login (secure token system)
- Role-based access (`Admin`, `Company`, `Staff`)

**Core Modules**
- User Management
- Company & Company Users
- Projects & Allocations
- Tasks & Workouts
- Timesheets
- Leave Management
- Access Level Management

**Tech Stack**
- **FastAPI** (backend framework)
- **SQLAlchemy ORM**
- **PostgreSQL** (database)
- **Pydantic** (validation)
- **Passlib** (password hashing)
- **Python-JOSE** (JWT auth)
- **Uvicorn** (ASGI server)

---

## Project Structure

app/
├── core/
│ ├── config.py # JWT & security config
│ ├── security.py # Hashing, token creation
├── crud/ # CRUD logic for all modules
│ ├── user.py
│ ├── project.py
│ ├── ...
├── database.py # SQLAlchemy DB engine/session
├── dependencies.py # Auth & role-based dependencies
├── main.py # FastAPI app entry point
├── models/ # SQLAlchemy models
│ ├── user.py
│ ├── company.py
│ ├── task.py
│ ├── ...
├── routes/ # API route definitions
│ ├── auth.py
│ ├── company.py
│ ├── ...
├── schemas/ # Pydantic schemas
│ ├── user.py
│ ├── task.py
│ ├── ...
├── reset_db.py # Optional script to reset DB
└── init.py

yaml
Copy code

---

## Environment Variables (`.env`)

Create a `.env` file in the root directory:

```bash
# PostgreSQL Database
DATABASE_URL=postgresql://postgres:root@localhost:5432/postgres

# JWT Secret & Config
SECRET_KEY=536ff4832e221d8c268ab9ec70b7ba5c2668b0c321e94ccc6987c540a230f1cb
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
Installation & Setup
1️ Clone the repo
bash
Copy code
git clone https://github.com/yourusername/timesheet-fastapi.git
cd timesheet-fastapi
2️ Create and activate a virtual environment
bash
Copy code
python -m venv venv
source venv/bin/activate  # (Linux/Mac)
venv\Scripts\activate     # (Windows)
3️ Install dependencies
bash
Copy code
pip install -r requirements.txt
4️ Setup the database
Make sure PostgreSQL is running and update your .env file if needed.

Then initialize the database:

bash
Copy code
python -m app.reset_db
This creates all tables and adds a default admin:

👤 username: admin
🔑 password: admin123

5️ Run the FastAPI app
bash
Copy code
uvicorn app.main:app --reload