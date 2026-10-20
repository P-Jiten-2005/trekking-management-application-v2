import os
import sqlite3
import tempfile
import unittest

from werkzeug.security import check_password_hash

import config
from db import get_db
from init_db import init_db


class InitDbTest(unittest.TestCase):
    def setUp(self):
        fd, config.DB_PATH = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        init_db()
        self.conn = get_db()

    def tearDown(self):
        self.conn.close()
        os.remove(config.DB_PATH)

    def add_user(self, email, role="user"):
        cur = self.conn.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES ('U', ?, 'x', ?)", (email, role)
        )
        return cur.lastrowid

    def add_trek(self, start="2026-11-01", end="2026-11-03"):
        cur = self.conn.execute(
            "INSERT INTO treks (name, location, difficulty, total_slots, start_date, end_date)"
            " VALUES ('T', 'L', 'Easy', 5, ?, ?)",
            (start, end),
        )
        return cur.lastrowid

    def test_tables_created(self):
        names = {r[0] for r in self.conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        self.assertEqual(names, {"users", "staff_profile", "treks", "bookings"})

    def test_restart_keeps_one_admin_with_working_password(self):
        init_db()
        rows = self.conn.execute("SELECT email, password_hash FROM users WHERE role = 'admin'").fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], config.ADMIN_EMAIL)
        self.assertTrue(check_password_hash(rows[0][1], config.ADMIN_PASSWORD))

    def test_second_admin_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.add_user("other@trek.local", role="admin")

    def test_foreign_keys_enforced(self):
        trek_id = self.add_trek()
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO bookings (user_id, trek_id) VALUES (999, ?)", (trek_id,))

    def test_end_date_before_start_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.add_trek(start="2026-11-05", end="2026-11-01")

    def test_one_active_booking_but_rebook_after_cancel(self):
        user_id, trek_id = self.add_user("u@trek.local"), self.add_trek()
        book = "INSERT INTO bookings (user_id, trek_id) VALUES (?, ?)"
        self.conn.execute(book, (user_id, trek_id))
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute(book, (user_id, trek_id))
        self.conn.execute("UPDATE bookings SET status = 'Cancelled' WHERE user_id = ?", (user_id,))
        self.conn.execute(book, (user_id, trek_id))


if __name__ == "__main__":
    unittest.main()
