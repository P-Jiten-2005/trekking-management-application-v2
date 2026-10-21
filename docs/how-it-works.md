# How it works

Plain-language tour of the app, kept up to date as milestones are built. Built so far: M1 (database), M2 (login).

## The big picture
```
Browser (Vue + Bootstrap)  --fetch JSON + token-->  Flask (backend/)  --SQL-->  SQLite (trekking.db)
```
- Flask serves one HTML page, `templates/index.html`. It loads Vue and the screen files from `static/`.
- After that, the page never reloads. Vue switches screens by the URL hash (`#/login`, `#/home`) and talks to Flask only through JSON calls under `/api/...`.
- Flask checks who is calling, runs plain SQL on SQLite and returns JSON.

## Starting the app
`python app.py`:
1. creates the Flask app and registers the routes from `auth.py`;
2. runs `init_db()`, which creates any missing tables and the one Admin (nothing is overwritten on later starts);
3. starts the server on port 5000.

## The database (`db.py`, `init_db.py`)
- Every route opens the database through `get_db()`, which also switches foreign keys on (SQLite has them off by default).
- Four tables: `users` (all roles), `staff_profile`, `treks`, `bookings`. Full detail in `db-schema.md`.
- Rules the database itself enforces: one Admin only, valid roles and statuses, no negative slots, end date not before start date, one active booking per user per trek, no booking for a missing user or trek.

## Logging in (`auth.py`)
1. The login screen sends email and password to `POST /api/login`.
2. Flask checks the password against the stored hash (passwords are never stored as plain text) and that the account is active.
3. Flask returns a signed token (a JWT made with Python's standard library) that says "user 5, role user, valid for 24 hours".
4. The browser saves the token and sends it with every later request in the `Authorization` header.
5. Every protected route has `@login_required(...)`. It checks the token's signature and expiry, loads the user from the database, refuses accounts that are no longer active, and checks the role.
6. Logout just deletes the token in the browser.

Why a token and not a server session: the server stores nothing per login, and the same check works for every role. Why still read the database each time: so blacklisting someone takes effect immediately, not when their token expires.

## Coming next
Treks (M3), staff (M4), bookings (M5), staff tools (M6), dashboards and search (M7 to M9), Redis cache (M10), Celery jobs (M11 to M13).
