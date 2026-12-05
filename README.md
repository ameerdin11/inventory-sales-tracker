# Inventory and Sales Tracker

Inventory and Sales Tracker is a web app for managing products, stock, suppliers, and sales. It has a Streamlit frontend, a FastAPI backend, and a PostgreSQL database.

## Features

- Create an account and sign in.
- View inventory and sales information on the dashboard.
- Manage product categories, suppliers, and products.
- Record stock movements and sales.
- View low-stock products.
- Manage your profile.
- Stay signed in after refreshing the page. The session ends when you log out or your access token expires.

## Technology

- Python 3.10 or later
- PostgreSQL
- FastAPI and Uvicorn (backend API)
- Streamlit (frontend)
- Alembic (database migrations)

## Project layout

```text
backend/
  alembic/       Database migration files
  auth/          Registration, login, and authentication
  categories/    Product category API
  dashboard/     Dashboard API
  products/      Product API
  sales/         Sales API
  stock_movements/ Stock movement API
  suppliers/     Supplier API
  main.py        FastAPI application
frontend/
  assets/        Images used by the app
  components/    Shared interface components
  pages/         Dashboard and app pages
  services/      API and login helpers
  main.py        Streamlit application
requirements.txt Python dependencies
```

## Before you start

Install:

1. Python 3.10 or later.
2. PostgreSQL.
3. PowerShell on Windows.

Create a PostgreSQL database for the app. For example, in `psql`:

```sql
CREATE DATABASE inventory_sales_tracker;
```

If you use another database name, use that name in `backend/.env`.

## Install the app

Run these commands from the project root in PowerShell:

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

If you already created the `venv` folder, you can skip the first command.

## Configure environment files

Create or update `backend/.env` with your PostgreSQL connection and authentication settings:

```env
DATABASE_URL=postgresql://YOUR_USERNAME:YOUR_PASSWORD@localhost:5432/inventory_sales_tracker
SECRET_KEY=replace_with_a_long_random_secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Replace the example database username and password with your own. Keep this file private. `SECRET_KEY` is required. `ALGORITHM` defaults to `HS256`, and `ACCESS_TOKEN_EXPIRE_MINUTES` defaults to `30`.

The frontend connects to `http://127.0.0.1:8002` by default. If your backend uses a different address, create or update `frontend/.env`:

```env
BACKEND_CONNECTION=http://127.0.0.1:8002
```

Do not commit real passwords, secret keys, or other private settings.

## Set up the database

The project already includes a database migration. Apply it from the project root:

```powershell
Set-Location backend
..\venv\Scripts\python.exe -m alembic upgrade head
Set-Location ..
```

Run this command again after installing an updated version that includes new migrations. Do not generate a new initial migration for a database that already has the project tables.

## Run the app

Start the backend in one PowerShell window:

```powershell
Set-Location backend
..\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8002
```

Leave that window open.

Start the frontend in a second PowerShell window:

```powershell
Set-Location frontend
..\venv\Scripts\python.exe -m streamlit run main.py
```

Open the frontend address shown in the terminal. It is usually:

```text
http://localhost:8501
```

The backend API is usually at `http://127.0.0.1:8002`. Its interactive API documentation is at `http://127.0.0.1:8002/docs`.

## Sign in and session behavior

Create an account from the login screen, then sign in. The frontend stores the access token in a same-site browser cookie. The cookie expires with the token, which is 30 minutes by default.

- Refreshing the page keeps you signed in while the token is valid.
- Selecting **Log out** clears the saved token and returns you to the login screen.
- When the token expires, you must sign in again.

## Database changes

When you change database models, create and review a migration before applying it:

```powershell
Set-Location backend
..\venv\Scripts\python.exe -m alembic revision --autogenerate -m "Describe your change"
..\venv\Scripts\python.exe -m alembic upgrade head
Set-Location ..
```

Use a short message that describes the change. Review the generated migration file before applying it to a database with important data.

## Troubleshooting

### The backend says `SECRET_KEY is missing`

Add `SECRET_KEY` to `backend/.env`, then restart the backend.

### The backend cannot connect to PostgreSQL

Check that PostgreSQL is running, the database exists, and the `DATABASE_URL` username, password, host, port, and database name are correct.

### The frontend cannot connect to the backend

Make sure the backend is running. If it is not using `http://127.0.0.1:8002`, update `BACKEND_CONNECTION` in `frontend/.env` and restart the frontend.

### A port is already in use

Close the other app that is using the port, or start this app on another port. If you change the backend port, update `BACKEND_CONNECTION` to match.

## Security

Keep both `.env` files private. Use a unique, long `SECRET_KEY`. For a public deployment, use HTTPS and protect the database and backend with appropriate access controls.
