# backend.md — Flask Backend Breakdown (Trekking Management App V2)

## Built so far (source of truth for the backend)
Flat `backend/` folder (D-034). Folders are added in the milestone that first needs them.

| File | Milestone | Purpose |
|---|---|---|
| `config.py` | M1 | Database path (next to the code, so it works from any folder) and the Admin's demo credentials (D-036) |
| `db.py` | M1 | `get_db()`: opens a SQLite connection with foreign keys switched on. Every database access goes through it |
| `init_db.py` | M1 | `SCHEMA` (the four tables and two partial unique indexes from db-schema.md) and `init_db()`: creates missing tables and inserts the Admin if none exists |
| `app.py` | M1 | Creates the Flask app and calls `init_db()` on startup (D-035). No routes yet |
| `test_init_db.py` | M1 | unittest tests for M1, run with `python -m unittest` inside `backend/` |
| `requirements.txt` | M1 | `Flask==3.1.3` |

Run locally: `cd backend`, `pip install -r requirements.txt`, `python app.py`. The database file `trekking.db` is created next to `app.py` and ignored by git.

The draft below is outdated and is replaced milestone by milestone. Superseded parts: ORM models (D-015, plain sqlite3), PyJWT (D-042, stdlib token), reminder channel (D-007, email), PDF report (D-014, HTML only), `available_slots` column (D-022, computed), unique (user_id, trek_id) (D-029, partial index), folder tree (D-034).

---

Status: DRAFT. Items marked (?) depend on open questions at the bottom.

## Rules
- Flask, SQLite, Redis, Celery only. No other framework or library without approval.
- Layering: routes (HTTP only) -> services (business rules) -> models (database). Routes never hold business logic. Models never hold HTTP logic.
- Every business rule lives in exactly one service function. Routes call it. Celery jobs call it too.
- The database is created in code. One Admin is created in code. No manual DB tools.
- Endpoint shapes come from `api-spec.md`. Table shapes come from `db-schema.md`. This file only says where code lives.

## Folder structure

```
backend/
  app.py
  config.py
  extensions.py
  models/
    __init__.py
    user.py
    staff_profile.py
    trek.py
    booking.py
  routes/
    __init__.py
    auth_routes.py
    admin_routes.py
    staff_routes.py
    user_routes.py
    trek_routes.py
    booking_routes.py
    job_routes.py
  services/
    auth_service.py
    user_service.py
    staff_service.py
    trek_service.py
    booking_service.py
    stats_service.py
    cache_service.py
    report_service.py
  auth/
    decorators.py
    security.py
  jobs/
    celery_app.py
    reminder_job.py
    monthly_report_job.py
    export_csv_job.py
  utils/
    validators.py
    responses.py
    mailer.py
    dates.py
  templates/
    index.html
    monthly_report.html
  scripts/
    init_db.py
    seed_demo.py
  exports/
  tests/
```

## Core files

| File | Purpose |
|---|---|
| `app.py` | App factory, registers blueprints, error handlers, calls DB setup |
| `config.py` | Secret key, DB path, Redis URL, Celery config, mail/webhook settings, cache TTLs, reminder time |
| `extensions.py` | Creates shared objects (database handle, Redis client) so other files import them without circular imports |
| `scripts/init_db.py` | Creates all tables and creates the single Admin if missing. Safe to run repeatedly |
| `scripts/seed_demo.py` | Optional demo data for the viva |

## Models

| File | Holds |
|---|---|
| `user.py` | Unified user: id, name, email, password hash, role (admin / staff / user), status (active / deactivated / blacklisted), contact, created_at |
| `staff_profile.py` | Linked to a user with role staff: contact details, status, extra fields |
| `trek.py` | Trek fields from the problem statement, with assigned_staff_id, total_slots, available_slots, status |
| `booking.py` | user_id, trek_id, booking date, status (Booked / Cancelled / Completed), optional payment status. Unique constraint on (user_id, trek_id) |

## Routes (blueprints)

| File | Prefix | Role | Responsibility |
|---|---|---|---|
| `auth_routes.py` | `/api/auth` | public | register (users only), login, logout, current user |
| `admin_routes.py` | `/api/admin` | admin | stats, staff CRUD, assign staff, user management, blacklist, all bookings, search, reports |
| `staff_routes.py` | `/api/staff` | staff | assigned treks, update slots and status, participants, mark started/completed |
| `user_routes.py` | `/api/user` | user | get and update profile |
| `trek_routes.py` | `/api/treks` | role-dependent | list with search and filter (cached), trek detail, admin create/update/delete |
| `booking_routes.py` | `/api/bookings` | user | create, cancel, list mine, history |
| `job_routes.py` | `/api/jobs` | user | trigger CSV export, check export status, download file |

Routes only: parse input, call a service, return JSON.

## Services: where each business rule lives

| Rule | Enforced in |
|---|---|
| Prevent overbooking beyond available slots | `booking_service.create_booking` (inside a transaction so two requests can't take the last slot) |
| Allow booking only when trek status is Open | `booking_service.create_booking` |
| Prevent duplicate booking of the same trek | `booking_service.create_booking` and the unique constraint on the table |
| Restore a slot on cancellation | `booking_service.cancel_booking` |
| Only the assigned staff can manage a trek | `trek_service.assert_staff_owns_trek`, called by every staff route |
| Only one Admin, created in code, no admin registration | `scripts/init_db.py`, and `auth_service` rejects role choice at registration |
| Deactivated or blacklisted users cannot log in or book | `auth_service.login`, plus a check in `decorators.py` |
| Staff can log in only after the Admin creates them | `staff_service.create_staff`, and registration never creates staff |
| Valid status transitions (Pending -> Approved -> Open -> Closed -> Completed) | `trek_service.change_status` |
| Complete history is kept per user | `booking_service.get_history` (never hard-delete bookings) |

Other service files:
- `user_service.py`: profile read and update, search users, set status.
- `stats_service.py`: counts for the admin dashboard, popular treks, participation per month. Reused by the monthly report.
- `report_service.py`: builds the monthly report data and renders `monthly_report.html`.
- `cache_service.py`: get, set, and invalidate helpers so no other file touches Redis keys directly.

## Auth

| File | Purpose |
|---|---|
| `auth/security.py` | Password hashing and verification, token or session helpers (?) |
| `auth/decorators.py` | `login_required`, `role_required("admin")`, and the active-status check |

## Caching (Redis)

| Cached item | Key idea | Expiry | Invalidated when |
|---|---|---|---|
| Trek list (with filters) | per filter combination | short TTL (set in config) | any trek create, update, delete, status change, slot change, or booking |
| Single trek detail | per trek id | short TTL | that trek changes or a booking is made or cancelled |
| Admin dashboard stats (optional) | one key | short TTL | expires on its own |

All of this goes through `cache_service.py`. Slot counts must stay correct, so booking and cancellation always invalidate the trek keys.

## Background jobs (Celery)

| File | Type | What it does |
|---|---|---|
| `celery_app.py` | setup | Celery config, Redis broker, beat schedule |
| `reminder_job.py` | scheduled, daily | Finds users with a booked trek starting soon, sends a reminder (start date and instructions) by Google Chat webhook, email, or SMS (?) |
| `monthly_report_job.py` | scheduled, 1st of each month | Calls `report_service`, renders the HTML report, emails the Admin |
| `export_csv_job.py` | user-triggered | Builds the CSV (user ID, trek name, location, booking status, dates), saves to `exports/`, then notifies the user when done |

Jobs call services. They do not duplicate query logic.

## Utils

| File | Purpose |
|---|---|
| `validators.py` | Backend validation for every input (required fields, formats, dates, slot counts) |
| `responses.py` | One JSON format for success and errors, so the frontend handles errors in one place |
| `mailer.py` | Sends email (HTML body for reports) |
| `dates.py` | Date helpers shared by reminders and reports |

## Templates
Jinja2 is used only for the entry point `index.html` that loads Vue, and for `monthly_report.html` (the email body). It is not used for the UI.

## How to run locally (to be confirmed in README)
Redis server, Flask app, Celery worker, Celery beat, then the frontend. Detailed commands go in `README.md`.

## Suggested build order
1. `config.py`, `extensions.py`, models, `scripts/init_db.py` (tables and Admin)
2. `auth/` and `auth_routes.py`, with login and role checks working
3. Trek service and routes, then admin staff management and staff assignment
4. Booking service and routes, with all booking rules and tests
5. Staff routes, then user profile
6. Search and filter, then Redis caching
7. Celery: CSV export first, then daily reminder, then monthly report
8. Validation pass, error format check, seed script, tests

## Open questions
1. Is an ORM such as SQLAlchemy allowed, or must it be plain `sqlite3`? The stack list doesn't name one.
2. Session or JWT? This decides `security.py`, `decorators.py`, and the frontend `http.js`.
3. Reminder channel: Google Chat webhook, email, or SMS? Webhook is the easiest to demo locally.
4. Monthly report: HTML only, or also PDF? PDF needs an extra library, which the rules may not allow.
5. Which libraries count as allowed? Needed for password hashing, email sending, and CORS, since none are named in the problem statement.

(All five answered: D-015, D-013/D-042, D-007, D-014, D-019.)
