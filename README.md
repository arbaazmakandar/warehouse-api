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

Only For Production Setup

- dj-database-url
- psycopg
- gunicorn
- whitenoise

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

### 5. Apply database migrations

```bash
python manage.py migrate --noinput
```

### 6. Seed demo data

```bash
python manage.py seed_demo_data
```

This command creates or updates the configured demo users and initializes reproducible warehouse demo data.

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

## Warehouse Layout

The warehouse uses a 5 × 5 grid containing 25 locations.

- `A1` is the designated transfer location.
- The remaining 24 locations are storage locations.
- Each storage location can contain at most one active pallet.

## Roles and Permissions

The system supports three user roles:

| Feature                          | Admin | Auditor | Technician |
| -------------------------------- | ----- | ------- | ---------- |
| View warehouse map and locations | Yes   | Yes     | Yes        |
| View pallet details              | Yes   | Yes     | Yes        |
| View shuttle status              | Yes   | Yes     | Yes        |
| Load and unload pallets          | Yes   | No      | Yes        |
| View occupancy history           | Yes   | Yes     | No         |
| Manage and view users            | Yes   | No      | No         |

- Auditors have read-only access.
- An Admin can update their own username and password but cannot change their own role, deactivate, or delete their account.
- User creation, deletion and update dashboard is only available to Admins, means that auditors/technicians cannot change their own profile details including their password.

## Authentication

The API uses JSON Web Token (JWT) authentication through Simple JWT, supporting access and refresh tokens with token blacklisting.

## API Endpoints

All API endpoints below are relative to `/api/`.

### Authentication

| Method | Endpoint               | Description                          |
| ------ | ---------------------- | ------------------------------------ |
| POST   | `/auth/login/`         | Obtain access and refresh tokens     |
| POST   | `/auth/token/refresh/` | Obtain a new access token            |
| POST   | `/auth/logout/`        | Blacklist a refresh token            |
| GET    | `/auth/who-am-i/`      | Get the authenticated user's details |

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

### Warehouse Operations

| Method | Endpoint              | Description                         |
| ------ | --------------------- | ----------------------------------- |
| GET    | `/locations/`         | List warehouse locations            |
| GET    | `/pallets/`           | List pallets                        |
| POST   | `/pallets/load/`      | Load or reload a pallet             |
| POST   | `/pallets/unload/`    | Unload a pallet and return it to A1 |
| GET    | `/shuttle/`           | Get shuttle status                  |
| GET    | `/warehouse_history/` | View warehouse occupancy history    |

All warehouse endpoints require an authenticated request. Include the JWT access token:

```http
Authorization: Bearer <access_token>
```

#### 1. List warehouse locations

**GET** `/api/locations/`

Returns all the locations. `is_occupied` reflects whether the location currently contains an active pallet.

Example response:

```json
[
  {
    "id": 1,
    "code": "A1",
    "row": 1,
    "column": "A",
    "location_type": "TRANSFER",
    "is_occupied": false
  },
  {
    "id": 2,
    "code": "B1",
    "row": 1,
    "column": "B",
    "location_type": "STORAGE",
    "is_occupied": true
  }
]
```

#### 2. List pallets

**GET** `/api/pallets/`

Returns pallet records, and their details.

Example response:

```json
[
  {
    "id": 1,
    "pallet_number": "PLT-1001",
    "barcode": "BC-1001",
    "product_name": "Electronics",
    "quantity": 50,
    "location_code": "B1",
    "status": "IN_WAREHOUSE",
    "loaded_at": "2026-11-29T10:56:10.618885+05:30",
    "unloaded_at": null
  }
]
```

#### 3. Load or reload a pallet

**POST** `/api/pallets/load/`

Only Admins and Technicians may load pallets. Submit the user-entered pallet details and a free storage location:

Request:

```json
{
  "pallet_number": "PLT-1001",
  "barcode": "BC-1001",
  "product_name": "Electronics",
  "quantity": 50,
  "location_code": "B1"
}
```

Example success response (`201 Created`):

```json
{
  "message": "Pallet loaded successfully.",
  "pallet": {
    "id": 1,
    "pallet_number": "PLT-1001",
    "barcode": "BC-1001",
    "product_name": "Electronics",
    "quantity": 50,
    "location_code": "B1",
    "status": "IN_WAREHOUSE",
    "loaded_at": "2026-11-29T10:56:10.618885+05:30",
    "unloaded_at": null
  }
}
```

The API rejects invalid or occupied locations, the transfer location A1, invalid quantities including 0, pallet numbers already active in the warehouse, and barcodes belonging to another pallet.

If a pallet is being reloaded, its existing pallet number and barcode must be reused. for reload hit the same API with same pallet_number and barcode, apart from these, the record will be updated with given details, new loaded_at timestamp, and unloaded_at timestamp to NULL and location_code which is specified in request.

#### 4. Unload a pallet

**POST** `/api/pallets/unload/`

Only Admins and Technicians may unload. Identify the pallet by its occupied storage location:

```json
{ "location_code": "B1" }
```

Example success response (`200 OK`):

```json
{
  "message": "Pallet unloaded successfully and returned to A1.",
  "pallet": {
    "id": 1,
    "pallet_number": "PLT-1001",
    "barcode": "BC-1001",
    "product_name": "Electronics",
    "quantity": 50,
    "location_code": "A1",
    "status": "UNLOADED",
    "loaded_at": "2026-11-29T10:56:10.618885+05:30",
    "unloaded_at": "2026-11-29T10:57:04.867473+05:30"
  }
}
```

We get a unloaded_at timestamp in response and also location_code is changed to A1.

The request fails if invalid or out-of-range location_code., is a transfer location, or has no active pallet.

#### 5. View shuttle status

**GET** `/api/shuttle/`

Returns database-backed shuttle identifiers, statuses, and battery percentages.

Example response:

```json
[
  {
    "identifier": "DEMO-SHUTTLE-01",
    "status": "IDLE",
    "battery_percentage": 100
  }
]
```

#### 6. View occupancy history

**GET** `/api/warehouse_history/`

Available to Admins and Auditors only. Each record is a daily occupied-storage count; the warehouse has 24 storage locations. Free capacity can be calculated as `24 - occupied_count`.

Example response:

```json
[
  {
    "date": "2026-11-28",
    "occupied_count": 18
  },
  {
    "date": "2026-11-29",
    "occupied_count": 5
  }
]
```

### User Management

All user-management endpoints require Admin access.

| Method    | Endpoint       | Description     |
| --------- | -------------- | --------------- |
| GET       | `/users/`      | List users      |
| POST      | `/users/`      | Create a user   |
| GET       | `/users/<id>/` | Retrieve a user |
| PUT/PATCH | `/users/<id>/` | Update a user   |
| DELETE    | `/users/<id>/` | Delete a user   |

Include the JWT access token in every request:

```http
Authorization: Bearer <access_token>
```

Only Admins can use these endpoints. Passwords are write-only: they can be supplied when creating or updating a user, but are never included in responses. Role values are normalized to uppercase by the API internally.

#### 1. List users

**GET** `/api/users/`

Example response:

```json
[
  {
    "id": 1,
    "username": "demo_admin",
    "is_active": true,
    "role": "ADMIN"
  },
  {
    "id": 2,
    "username": "warehouse_auditor",
    "is_active": true,
    "role": "AUDITOR"
  }
]
```

#### 2. Create a user

**POST** `/api/users/`

```json
{
  "username": "warehouse_technician",
  "password": "<strong-disposable-password>",
  "is_active": true,
  "role": "TECHNICIAN"
}
```

Example success response (`201 Created`):

```json
{
  "id": 12,
  "username": "warehouse_technician",
  "is_active": true,
  "role": "TECHNICIAN"
}
```

The password is hashed before storage and is not returned. Django password validators apply.

#### 3. Retrieve a user

**GET** `/api/users/<id>/`

Example response:

```json
{
  "id": 12,
  "username": "warehouse_technician",
  "is_active": true,
  "role": "TECHNICIAN"
}
```

#### 4. Update a user

Use **PATCH** `/api/users/<id>/` to update only the fields supplied. For example, change a role and set a new password:

```json
{
  "role": "AUDITOR",
  "password": "<new-strong-disposable-password>"
}
```

Example success response (`200 OK`):

```json
{
  "id": 12,
  "username": "warehouse_technician",
  "is_active": true,
  "role": "AUDITOR"
}
```

`PUT` is also supported for full updates; include all required fields, including a password. For partial updates, use `PATCH`.

#### 5. Delete a user

**DELETE** `/api/users/<id>/`

Success returns `204 No Content` with an empty response body.

An Admin cannot change their own role, deactivate their own account, or delete their own account. They may update their own username or password. Non-Admin roles receive `403 Forbidden`; when try to change own user details.

### Token Lifetimes

| Token         | Lifetime  |
| ------------- | --------- |
| Access token  | 5 minutes |
| Refresh token | 1 day     |

## Occupancy History Snapshot Scheduler

The system generates daily snapshots of warehouse occupancy, which is visible on **GET** `/api/warehouse_history/`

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
- Set `DJANGO_DEBUG=False` in production environments.
- Configure `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` for the production environment.
