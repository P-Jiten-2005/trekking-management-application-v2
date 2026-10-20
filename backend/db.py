import sqlite3

import config


def get_db():
    conn = sqlite3.connect(config.DB_PATH)
    # SQLite ignores foreign keys unless this is set on every connection
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
