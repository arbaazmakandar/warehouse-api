# Warehouse Management System — Backend

A Django REST Framework API for managing warehouse locations, pallets, shuttle status, user roles, and warehouse occupancy history.

## Technology Stack

- Python 3.10.8
- Django 5.2
- Django REST Framework
- Django REST Framework Simple JWT
- SQLite
- django-cors-headers
- python-dotenv

## Prerequisites

- Python 3.10 or compatible Python 3.x
- pip
- Git

## Setup

### 1. Clone the repository

```bash
git clone &lt;BACKEND_REPOSITORY_URL&gt;
cd warehouse-api
```

Replace `&lt;BACKEND_REPOSITORY_URL&gt;` with the backend repository URL.

### 2. Create and activate a virtual environment

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local environment file:

```bash
cp .env.example .env
```

Update `.env` with a secure Django secret key and the required demo account passwords.

Required environment variables:

| Variable                   | Purpose                                  |
| -------------------------- | ---------------------------------------- |
| `DJANGO_SECRET_KEY`        | Django secret key                        |
| `DJANGO_DEBUG`             | Enable or disable debug mode             |
| `DJANGO_ALLOWED_HOSTS`     | Comma-separated allowed hostnames        |
| `CORS_ALLOWED_ORIGINS`     | Comma-separated allowed frontend origins |
| `EVAL_ADMIN_USERNAME`      | Admin demo username                      |
| `EVAL_ADMIN_PASSWORD`      | Admin demo password                      |
| `EVAL_AUDITOR_USERNAME`    | Auditor demo username                    |
| `EVAL_AUDITOR_PASSWORD`    | Auditor demo password                    |
| `EVAL_TECHNICIAN_USERNAME` | Technician demo username                 |
| `EVAL_TECHNICIAN_PASSWORD` | Technician demo password                 |
| `SQLITE_PATH`              | Optional SQLite database file path       |

Use the following demo usernames:

- `demo_admin`
- `demo_auditor`
- `demo_technician`

Set separate passwords for each account. Do not commit `.env` or publish demo passwords.

### 5. Apply database migrations

```bash
python manage.py migrate --noinput
```

### 6. Seed demo data

```bash
python manage.py seed_demo_data
```

The seed command creates or updates the configured demo users and initializes reproducible warehouse demo data. It is safe to run again.

### 7. Start the development server

```bash
python manage.py runserver 127.0.0.1:8000 --noreload
```

The API will be available at:

`http://127.0.0.1:8000/`

## Health Check

```http
GET /health/
```

Returns the application and database health status.

## API Endpoints

All API endpoints below are relative to `/api/`.

| Method    | Endpoint              | Description                           |
| --------- | --------------------- | ------------------------------------- |
| POST      | `/auth/login/`        | Obtain JWT authentication tokens      |
| GET       | `/auth/who-am-i/`     | Get the authenticated user's details  |
| GET       | `/locations/`         | List warehouse locations              |
| GET       | `/pallets/`           | List pallets                          |
| POST      | `/pallets/load/`      | Load a pallet into a storage location |
| POST      | `/pallets/unload/`    | Unload a pallet and return it to A1   |
| GET       | `/shuttle/`           | Get shuttle status                    |
| GET       | `/warehouse_history/` | View warehouse occupancy history      |
| GET       | `/users/`             | List users (Admin only)               |
| POST      | `/users/`             | Create a user (Admin only)            |
| GET       | `/users/&lt;id&gt;/`  | Retrieve a user (Admin only)          |
| PUT/PATCH | `/users/&lt;id&gt;/`  | Update a user (Admin only)            |
| DELETE    | `/users/&lt;id&gt;/`  | Delete a user (Admin only)            |

Authenticated endpoints require a valid access token:

```http
Authorization: Bearer &lt;access_token&gt;
```

## Roles and Permissions

| Feature                          | Admin | Auditor | Technician |
| -------------------------------- | ----- | ------- | ---------- |
| View warehouse map and locations | Yes   | Yes     | Yes        |
| View pallet details              | Yes   | Yes     | Yes        |
| View shuttle status              | Yes   | Yes     | Yes        |
| Load and unload pallets          | Yes   | No      | Yes        |
| View occupancy history           | Yes   | Yes     | No         |
| Manage users                     | Yes   | No      | No         |

Auditors have read-only access to warehouse history. User management is restricted to Admin users.

## Warehouse Layout

The warehouse uses a 5 × 5 grid:

- `A1` is the transfer point.
- The remaining 24 locations are storage locations.
- Each storage location can contain at most one active pallet.

## Occupancy History

The demo seed command initializes sample occupancy history.

To create the daily occupancy snapshot manually:

```bash
python manage.py create_occupancy_snapshot
```

The snapshot command records the current occupied storage count and maintains a rolling history of up to seven days.

## Database Configuration

SQLite is used by default.

To use a custom database file, set `SQLITE_PATH` in `.env`, for example:

```env
SQLITE_PATH=/absolute/path/to/warehouse.sqlite3
```

For a fresh database, run migrations and seed demo data after configuring the environment.

## Security Notes

- Keep `.env` private and never commit secrets or passwords.
- Use a strong, unique `DJANGO_SECRET_KEY`.
- Set `DJANGO_DEBUG=False` in hosted environments.
- Configure `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` for the deployment environment.
- Demo accounts are intended for evaluation and should use disposable passwords.
