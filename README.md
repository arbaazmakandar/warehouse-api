# Warehouse Management System — Backend

A Django REST Framework API for managing warehouse occupancy, pallet operations, shuttle status, user management, and historical inventory tracking.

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
git clone https://github.com/arbaazmakandar/warehouse-api.git
cd warehouse-api
```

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

Update `.env` with a secure Django secret key and separate passwords for the demo accounts.

Required environment variables:

| Variable                   | Purpose                                  |
| -------------------------- | ---------------------------------------- |
| `DJANGO_SECRET_KEY`        | Django secret key                        |
| `DJANGO_DEBUG`             | Enable or disable debug mode             |
| `DJANGO_ALLOWED_HOSTS`     | Comma-separated allowed backend origins  |
| `CORS_ALLOWED_ORIGINS`     | Comma-separated allowed frontend origins |
| `EVAL_ADMIN_USERNAME`      | Admin demo username                      |
| `EVAL_ADMIN_PASSWORD`      | Admin demo password                      |
| `EVAL_AUDITOR_USERNAME`    | Auditor demo username                    |
| `EVAL_AUDITOR_PASSWORD`    | Auditor demo password                    |
| `EVAL_TECHNICIAN_USERNAME` | Technician demo username                 |
| `EVAL_TECHNICIAN_PASSWORD` | Technician demo password                 |
| `SQLITE_PATH`              | Optional SQLite database file path       |

The default demo usernames are:

- `demo_admin`
- `demo_auditor`
- `demo_technician`

Set a separate password for each account. Never commit `.env` or publish demo passwords.

### 5. Apply database migrations

```bash
python manage.py migrate --noinput
```

### 6. Seed demo data

```bash
python manage.py seed_demo_data
```

This command creates or updates the configured demo users and initializes reproducible warehouse demo data. It can be run again when resetting the evaluation environment.

### 7. Run system checks

```bash
python manage.py check
```

### 8. Start the development server

```bash
python manage.py runserver 127.0.0.1:8000 --noreload
```

The backend will be available at:

`http://127.0.0.1:8000/`

## Health Check

**Endpoint:** `GET /health/`

Returns the application and database health status.

Example:

```bash
curl http://127.0.0.1:8000/health/
```

## API Endpoints

All API endpoints below are relative to `/api/`.

### Authentication

| Method | Endpoint               | Description                          |
| ------ | ---------------------- | ------------------------------------ |
| POST   | `/auth/login/`         | Obtain access and refresh tokens     |
| POST   | `/auth/token/refresh/` | Obtain a new access token            |
| POST   | `/auth/logout/`        | Blacklist a refresh token            |
| GET    | `/auth/who-am-i/`      | Get the authenticated user's details |

### Warehouse Operations

| Method | Endpoint              | Description                         |
| ------ | --------------------- | ----------------------------------- |
| GET    | `/locations/`         | List warehouse locations            |
| GET    | `/pallets/`           | List pallets                        |
| POST   | `/pallets/load/`      | Load or reload a pallet             |
| POST   | `/pallets/unload/`    | Unload a pallet and return it to A1 |
| GET    | `/shuttle/`           | Get shuttle status                  |
| GET    | `/warehouse_history/` | View warehouse occupancy history    |

### User Management

All user-management endpoints require Admin access.

| Method    | Endpoint       | Description     |
| --------- | -------------- | --------------- |
| GET       | `/users/`      | List users      |
| POST      | `/users/`      | Create a user   |
| GET       | `/users/<id>/` | Retrieve a user |
| PUT/PATCH | `/users/<id>/` | Update a user   |
| DELETE    | `/users/<id>/` | Delete a user   |

## Authentication

The API uses JSON Web Token (JWT) authentication through Simple JWT, supporting access and refresh tokens with token blacklisting.

### Token Lifetimes

| Token         | Lifetime  |
| ------------- | --------- |
| Access token  | 5 minutes |
| Refresh token | 1 day     |

### 1. Login

**POST** `/api/auth/login/`

Request:

```json
{
  "username": "demo_admin",
  "password": "your_demo_password"
}
```

The response contains an access token and a refresh token.

### 2. Access protected endpoints

Include the access token in the request header:

```http
Authorization: Bearer <access_token>
```

### 3. Refresh an access token

**POST** `/api/auth/token/refresh/`

Request:

```json
{
  "refresh": "<refresh_token>"
}
```

Use the returned access token for subsequent authenticated requests.

### 4. Logout

**POST** `/api/auth/logout/`

Request:

```json
{
  "refresh": "<refresh_token>"
}
```

The refresh token is blacklisted and cannot be used to obtain new access tokens.

## Roles and Permissions

The system supports three user roles:

| Feature                          | Admin | Auditor | Technician |
| -------------------------------- | ----- | ------- | ---------- |
| View warehouse map and locations | Yes   | Yes     | Yes        |
| View pallet details              | Yes   | Yes     | Yes        |
| View shuttle status              | Yes   | Yes     | Yes        |
| Load and unload pallets          | Yes   | No      | Yes        |
| View occupancy history           | Yes   | Yes     | No         |
| Manage users                     | Yes   | No      | No         |

Additional access-control rules:

- Auditors have read-only access to warehouse information and occupancy history.
- An Admin cannot change their own role, deactivate their own account, or delete their own account. However, other Admins can change or delete other Admin accounts.

## Warehouse Layout

The warehouse uses a 5 × 5 grid containing 25 locations.

- `A1` is the designated transfer location.
- The remaining 24 locations are storage locations.
- Each storage location can contain at most one active pallet.

## Pallet Operations

### Loading

A pallet can be loaded into an available storage location and its loaded_at timestamp is updated.

### Unloading

When a pallet is unloaded:

- Its status changes to `UNLOADED`.
- Its location is set to the transfer location `A1`.
- Its unloaded_at timestamp is recorded.

### Reloading

An unloaded pallet can be loaded again using its existing pallet number and original barcode.

The existing pallet record is reused rather than creating a duplicate record. Its location, product details, quantity, and loading timestamp are updated, setting unloaded_at to NULL.

## Occupancy History

The system maintains daily snapshots of warehouse occupancy.

### Manual Snapshot Creation

To create the current day's occupancy snapshot roll 1 day ahead:

```bash
python manage.py create_occupancy_snapshot
```

### Automated Daily Scheduling

A GitHub Actions workflow automatically executes this management command every day at **6:00 AM IST**.

**Workflow:** `.github/workflows/daily-occupancy-snapshot.yml`

**Schedule configuration:**

```yaml
on:
  schedule:
    - cron: "30 0 * * *"
  workflow_dispatch:
```

GitHub Actions uses UTC, so `30 0` corresponds to 6:00 AM IST.

The workflow:

1. Checks out the backend repository.
2. Sets up Python 3.10.
3. Installs backend dependencies.
4. Connects directly to the Neon PostgreSQL database using GitHub repository secrets.
5. Executes `python manage.py create_occupancy_snapshot`.

The workflow can also be triggered manually from the repository's **Actions** tab using the `workflow_dispatch` option.

## Database Configuration

SQLite is used by default.

To use a custom database file, configure `SQLITE_PATH` in `.env`:

```env
SQLITE_PATH=/absolute/path/to/warehouse.sqlite3
```

For a fresh database, apply migrations and run the demo seed command after configuring the environment.

## Security Notes

- Keep `.env` private and never commit secrets or passwords.
- Use a strong, unique `DJANGO_SECRET_KEY`.
- Set `DJANGO_DEBUG=False` in hosted environments.
- Configure `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` for the deployment environment.
- Use separate, disposable passwords for evaluation accounts.
- Do not expose refresh tokens or access tokens in public logs or repositories.
