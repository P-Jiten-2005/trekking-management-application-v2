# backend.md — Flask Backend Breakdown (Trekking Management App V2)

## Built so far (source of truth for the backend)
Flat `backend/` folder (D-034). Folders are added in the milestone that first needs them.

| File | Milestone | Purpose |
|---|---|---|
| `config.py` | M1, M2 | Database path (next to the code, so it works from any folder), the Admin's demo credentials (D-036), the token secret and lifetime (D-050) |
| `db.py` | M1 | `get_db()`: opens a SQLite connection with foreign keys switched on. Every database access goes through it |
| `init_db.py` | M1 | `SCHEMA` (the four tables and two partial unique indexes from db-schema.md) and `init_db()`: creates missing tables and inserts the Admin if none exists |
| `app.py` | M1, M2, M3, M5, M6 | Creates the Flask app, registers the auth, admin, user and staff routes, calls `init_db()` on startup (D-035), and serves the one Jinja2 page `index.html` at `/` |
| `auth.py` | M2 | Token (stdlib HS256 JWT, D-042), the `login_required(role)` decorator, and the register, login and me routes |
| `admin.py` | M3, M4 | Admin trek routes (list, create, edit, delete, approve, M3) and `check_trek()`, the shared input check (D-053); staff routes (list, create, edit, assign trek, M4). See features/treks.md and features/staff.md |
| `test_init_db.py` | M1 | unittest tests for M1 |
| `test_auth.py` | M2 | unittest tests for M2 (Flask test client). All tests: `python -m unittest` inside `backend/` |
| `test_admin.py` | M3 | unittest tests for the admin trek routes (8 tests, temp database) |
| `test_staff.py` | M4 | unittest tests for the staff routes and trek assignment (10 tests, temp database) |
| `user.py` | M5, M7 | Trekker routes: list Open treks, book (BEGIN IMMEDIATE, R1 to R3), cancel (R4), my bookings. M7: the list also returns Approved treks with `status`, bookings carry `trek_status`, and `update_profile()` edits name and phone. See features/booking.md |
| `test_user.py` | M5 | unittest tests for the trekker routes and booking rules (M5: 12 tests; M7: 7 more, 19 in all; temp database) |
| `staff.py` | M6 | Staff routes: my treks, slots, Open or Closed, start, complete, participants, remove a participant. Every route finds the trek by id and assigned staff (ST7). See features/staff-treks.md |
| `test_staff_treks.py` | M6 | unittest tests for the staff trek routes (13 tests, temp database) |
| `requirements.txt` | M1 | `Flask==3.1.3` |

Run locally: `cd backend`, `pip install -r requirements.txt`, `python app.py`. The database file `trekking.db` is created next to `app.py` and ignored by git.

The old layered draft (routes/services/models/utils folders, about 35 files) was removed on 2026-10-21 (D-049): it was over-engineered for this project.

## Planned shape (approved, D-050)
Still flat. One new file only when a milestone needs it. No services/, models/ or utils/ folders, no helper layers.

| File | Added in | Holds |
|---|---|---|
| `admin.py` | M3 built; M4, M8, M9 next | Admin routes: treks (M3, built), staff, users, stats, search, all bookings |
| `user.py` | M5, M7 built; M8 next | Trekker routes: browse/search treks, book, cancel, history, profile |
| `staff.py` | M6 built | Staff routes: assigned treks, slots, Open/Closed, participants, started/completed |
| `tasks.py` | M11 to M13 | Celery app and the three jobs (CSV export, daily reminder, monthly report) |

Routes run their SQL directly with `get_db()`. A business rule (R1 to R4, ST7) lives inside the one route that needs it. Redis caching (M10) is a few lines inside the trek list route, not a separate layer.

