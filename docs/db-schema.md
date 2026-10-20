# db-schema.md

Status: APPROVED (D-036, 2026-10-21). Built in M1: `backend/init_db.py` holds this schema as SQL.

Plain `sqlite3` (D-015). Tables are created in code by `init_db()` in `backend/init_db.py`, called by app.py on startup (S10, D-034, D-035). Dates are stored as TEXT in `YYYY-MM-DD` form so text comparison equals date comparison (D-036). Timestamps use `CURRENT_TIMESTAMP` (UTC).

Every connection must run `PRAGMA foreign_keys = ON` (done in `backend/db.py`). SQLite ignores foreign keys without it, and D-030 depends on them.

## users
Unified user model for all roles (A5).

| Column | Type | Rule |
|---|---|---|
| id | INTEGER PRIMARY KEY | |
| name | TEXT NOT NULL | |
| email | TEXT NOT NULL UNIQUE | login id |
| password_hash | TEXT NOT NULL | werkzeug.security (D-019) |
| role | TEXT NOT NULL | CHECK in ('admin','staff','user') |
| status | TEXT NOT NULL DEFAULT 'active' | CHECK in ('active','deactivated','blacklisted'). Single status for all roles, including staff |
| phone | TEXT | All roles; editable in the profile (D-031) |
| created_at | TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP | |

Partial unique index `one_admin ON users(role) WHERE role = 'admin'`: the database itself refuses a second Admin (A3).

## staff_profile
Spec entity "Staff Profile" (D-026). One row per user with role staff, created together with the user by the staff service.

| Column | Type | Rule |
|---|---|---|
| user_id | INTEGER PRIMARY KEY | REFERENCES users(id). This is the spec's "Staff ID" |
| experience_years | INTEGER | Optional, CHECK (experience_years >= 0) (D-032) |
| specialization | TEXT | Optional (D-032) |

Spec attributes mapped elsewhere, not duplicated: Name = users.name, Contact Details = users.phone and users.email, Status = users.status, Assigned Trek(s) = treks.assigned_staff_id.

## treks

| Column | Type | Rule |
|---|---|---|
| id | INTEGER PRIMARY KEY | |
| name | TEXT NOT NULL | |
| location | TEXT NOT NULL | |
| difficulty | TEXT NOT NULL | CHECK in ('Easy','Moderate','Hard') |
| total_slots | INTEGER NOT NULL | CHECK (total_slots >= 0). Staff edit this (D-010) |
| assigned_staff_id | INTEGER | REFERENCES users(id) (D-036). NULL until Admin assigns (AD5). Role = staff is checked in the service, SQLite cannot check it |
| status | TEXT NOT NULL DEFAULT 'Pending' | CHECK in ('Pending','Approved','Open','Closed','Completed'). Transitions: D-016 |
| start_date | TEXT NOT NULL | YYYY-MM-DD |
| end_date | TEXT NOT NULL | YYYY-MM-DD, CHECK (end_date >= start_date) |
| started_at | TEXT | NULL until staff mark started (D-009) |
| description | TEXT | D-027 |
| instructions | TEXT | D-027, used in the reminder email (J1) |
| created_at | TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP | |

Derived, not stored:
- Available slots = total_slots − count of bookings with status 'Booked' (D-022)
- Duration (days) = julianday(end_date) − julianday(start_date) + 1 (D-028)

## bookings

| Column | Type | Rule |
|---|---|---|
| id | INTEGER PRIMARY KEY | |
| user_id | INTEGER NOT NULL | REFERENCES users(id) |
| trek_id | INTEGER NOT NULL | REFERENCES treks(id) |
| booking_date | TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP | |
| status | TEXT NOT NULL DEFAULT 'Booked' | CHECK in ('Booked','Cancelled','Completed'). Booked rows become Completed when their trek is marked Completed (D-033) |

Partial unique index `one_active_booking ON bookings(user_id, trek_id) WHERE status = 'Booked'` (D-029): one active booking per user per trek (R3); cancelled rows stay as history (R4) and the user can book again.

Rows are never deleted (R4). Payment status is left out: payment simulation (O9) is optional and not decided.

## Relations (for the ER diagram, E6)
- users 1 — 0..1 staff_profile
- users (staff) 1 — 0..n treks (assigned_staff_id)
- users (user) 1 — 0..n bookings
- treks 1 — 0..n bookings

## Delete behaviour
No ON DELETE CASCADE anywhere. Deleting a trek that has bookings fails with a foreign key error (D-030); the trek service checks first and returns a clear message. Users are never deleted, only deactivated or blacklisted (AD8).
