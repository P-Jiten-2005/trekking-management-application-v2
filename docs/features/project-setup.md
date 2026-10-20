# features/project-setup.md (M1)

## Scope
Flask app that creates the SQLite database in code on every start (only what is missing) and makes sure exactly one Admin exists. No routes, no frontend yet. Covers S1 (partly), S5, S10, A3.

## Decisions used
D-015 (plain sqlite3), D-019 (werkzeug hashing), D-029 (partial unique booking index), D-030 (foreign keys, no cascade), D-034 (flat backend/), D-035 (init on startup), D-036 (schema approved, demo admin credentials), D-045 to D-047 (Auto: layout, tests, INSERT OR IGNORE).

## Files and functions, in plain words

**`backend/config.py`**: settings in one place.
- `DB_PATH`: where the database file lives. Built from `__file__` so the file always lands in `backend/`, whichever folder you run Python from.
- `ADMIN_NAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`: the single Admin's login, created by code because the spec forbids admin registration. Demo values only.

**`backend/db.py`**: the only place that opens the database.
- `get_db()`: opens a connection and runs `PRAGMA foreign_keys = ON`. SQLite switches foreign keys off by default, per connection, so without this line a booking could point at a user that does not exist. It reads `config.DB_PATH` at call time (not copied at import) so tests can point it at a temporary file.

**`backend/init_db.py`**: creates the schema from db-schema.md.
- `SCHEMA`: the SQL for the four tables (users, staff_profile, treks, bookings) and two partial unique indexes. `IF NOT EXISTS` makes it safe to run on every start: existing tables and data are left alone. The CHECK constraints keep bad values out (wrong role, negative slots, end date before start date).
- `one_admin` index: a unique index on `role`, but only over rows where role is 'admin'. Two admin rows would have the same value inside that index, so the database refuses the second one.
- `one_active_booking` index: unique (user_id, trek_id) only over Booked rows. A second active booking of the same trek is refused (R3), but a cancelled booking is outside the index, so the user can book again and the old row stays as history (R4).
- `init_db()`: runs the schema, then inserts the Admin with `INSERT OR IGNORE`. On the first start the row goes in. On every later start the `one_admin` index rejects it and `OR IGNORE` turns that rejection into "do nothing". The password is stored as a werkzeug hash, never as plain text.

**`backend/app.py`**: the entry point.
- Creates the Flask `app` and calls `init_db()` once when the module loads, so `python app.py` alone gives a ready database. `if __name__ == "__main__"` starts the dev server only when the file is run directly, not when it is imported (tests import it).

**`backend/test_init_db.py`**: 6 unittest tests, each on a fresh temporary database.

**`backend/requirements.txt`**, **`.gitignore`**: install Flask; keep the generated `trekking.db` and `__pycache__` out of git.

## Tests (all pass, 2026-10-21, `python -m unittest -v` in backend/)
1. All four tables are created.
2. Running init_db() again still leaves exactly one Admin, and the Admin password verifies.
3. Inserting a second admin raises IntegrityError.
4. A booking for a non-existent user raises IntegrityError (foreign keys are on).
5. A trek with end_date before start_date raises IntegrityError.
6. A second Booked row for the same user and trek is refused; after cancelling, booking again works.
Also checked: `import app` creates `trekking.db` with one active admin row.

## How to check it on your machine
```
cd backend
pip install -r requirements.txt
python -m unittest -v
python app.py      (Ctrl+C to stop; trekking.db now exists)
```

## Changes
- 2026-10-21: built.

## Open questions
None for M1.

## Viva questions (with answers)
1. **Why does `get_db()` run `PRAGMA foreign_keys = ON` every time?** SQLite keeps foreign key enforcement off by default and the setting belongs to one connection, not to the database file. Every new connection has to switch it on, so it lives in the one function that opens connections.
2. **What stops a second Admin, and why does restarting the app not create one?** The partial unique index `one_admin` allows only one row with role 'admin'. `init_db()` inserts the Admin with `INSERT OR IGNORE`, so on later starts the index rejects the duplicate and IGNORE makes that a no-op. Registration (M2) never accepts a role, so no other path can create an admin either.
3. **Why a partial unique index on bookings instead of UNIQUE(user_id, trek_id)?** A full unique constraint would block booking a trek again after cancelling it, or force deleting the cancelled row and losing history. The partial index only covers Booked rows, so it blocks duplicates while cancelled rows stay as history.
