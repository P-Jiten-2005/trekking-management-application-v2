from werkzeug.security import generate_password_hash

import config
from db import get_db

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'staff', 'user')),
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'deactivated', 'blacklisted')),
    phone TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX IF NOT EXISTS one_admin ON users(role) WHERE role = 'admin';

CREATE TABLE IF NOT EXISTS staff_profile (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    experience_years INTEGER CHECK (experience_years >= 0),
    specialization TEXT
);

CREATE TABLE IF NOT EXISTS treks (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    location TEXT NOT NULL,
    difficulty TEXT NOT NULL CHECK (difficulty IN ('Easy', 'Moderate', 'Hard')),
    total_slots INTEGER NOT NULL CHECK (total_slots >= 0),
    assigned_staff_id INTEGER REFERENCES users(id),
    status TEXT NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending', 'Approved', 'Open', 'Closed', 'Completed')),
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    started_at TEXT,
    description TEXT,
    instructions TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    trek_id INTEGER NOT NULL REFERENCES treks(id),
    booking_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL DEFAULT 'Booked' CHECK (status IN ('Booked', 'Cancelled', 'Completed'))
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking ON bookings(user_id, trek_id) WHERE status = 'Booked';
"""


def init_db():
    conn = get_db()
    conn.executescript(SCHEMA)
    # The one_admin index makes a second admin row fail, so IGNORE skips it on later starts
    conn.execute(
        "INSERT OR IGNORE INTO users (name, email, password_hash, role) VALUES (?, ?, ?, 'admin')",
        (config.ADMIN_NAME, config.ADMIN_EMAIL, generate_password_hash(config.ADMIN_PASSWORD)),
    )
    conn.commit()
    conn.close()
