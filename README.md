# Trekking Management Application V2 (IITM MAD2)

A web app for Admin, trek staff and trekkers to manage treks and bookings. Flask API, Vue UI (no build step), Bootstrap, SQLite, Redis and Celery.

## Run it (Windows 11, PowerShell)
```
cd backend
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. The database `backend/trekking.db` and the Admin account are created automatically on first start.

Admin login: `admin@trek.local` / `admin123` (demo only). Trekkers register on the site. Staff accounts are created by the Admin.

## Run the tests
```
cd backend
python -m unittest
```

## Redis and Celery
Added in later milestones (caching, CSV export, reminders, monthly report). Their run commands will be added here.

## Docs
- `docs/how-it-works.md`: how the pieces connect, in plain words
- `docs/db-schema.md`: tables and rules
- `docs/api-spec.md`: every endpoint
- `docs/features/`: one file per feature, with viva questions
