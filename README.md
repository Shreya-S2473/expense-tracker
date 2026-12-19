# Smart Expense Tracker

A REST API for tracking personal expenses, built with FastAPI and PostgreSQL.
Users register, log in with JWT authentication, and manage their own expenses,
with filtering and spending summaries.

## Features

- User registration and login (JWT, passwords hashed with Argon2)
- Full CRUD for expenses, with each user able to access only their own data
- Filtering by category and date range, plus pagination
- Summaries: totals by category and by month
- Input validation with Pydantic, auto-generated API docs with Swagger

## Tech Stack

Python, FastAPI, PostgreSQL, SQLAlchemy 2.0, Pydantic, PyJWT, pwdlib (Argon2)

## Getting Started

1. Clone the repo and create a virtual environment:
   ```bash
   git clone https://github.com/Shreya-S2473/expense-tracker.git
   cd expense-tracker
   python -m venv venv
   venv\Scripts\activate        # Linux/Mac: source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Create a PostgreSQL database named `expense_tracker`.
3. Copy `.env.example` to `.env` and fill in your values. Generate a secret key with:
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
4. Create the tables:
   ```bash
   python create_tables.py
   ```
5. Start the server:
   ```bash
   uvicorn main:app --reload
   ```
6. Open http://127.0.0.1:8000/docs to try the API.

## API Endpoints

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | /register | Create an account | No |
| POST | /login | Get an access token | No |
| GET | /me | Current user | Yes |
| POST | /expenses | Add an expense | Yes |
| GET | /expenses | List expenses (filters: category, start_date, end_date, limit, offset) | Yes |
| GET | /expenses/{id} | Get one expense | Yes |
| PATCH | /expenses/{id} | Update an expense | Yes |
| DELETE | /expenses/{id} | Delete an expense | Yes |
| GET | /summary/by-category | Totals per category | Yes |
| GET | /summary/monthly | Totals per month | Yes |

## Roadmap

- Frontend
- Deployment
- AI-assisted expense entry