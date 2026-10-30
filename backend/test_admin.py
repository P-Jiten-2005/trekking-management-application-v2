import os
import tempfile
import unittest

import config
from db import get_db
from init_db import init_db

import app as trek_app


class AdminTreksTest(unittest.TestCase):
    def setUp(self):
        fd, config.DB_PATH = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        init_db()
        self.client = trek_app.app.test_client()
        self.admin = {"Authorization": "Bearer " + self.login(config.ADMIN_EMAIL, config.ADMIN_PASSWORD)["token"]}

    def tearDown(self):
        os.remove(config.DB_PATH)

    def login(self, email, password):
        return self.client.post("/api/login", json={"email": email, "password": password}).get_json()

    def trek(self, **changes):
        form = {
            "name": "Kedarkantha",
            "location": "Uttarakhand",
            "difficulty": "Moderate",
            "total_slots": 10,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05",
            "description": "Snow trek",
            "instructions": "Bring warm clothes",
        }
        form.update(changes)
        return form

    def create(self, **changes):
        return self.client.post("/api/admin/treks", json=self.trek(**changes), headers=self.admin)

    def list_treks(self):
        return self.client.get("/api/admin/treks", headers=self.admin).get_json()["treks"]

    def test_non_admin_gets_403(self):
        self.client.post("/api/register", json={"name": "Asha", "email": "asha@mail.com", "password": "pw1"})
        token = self.login("asha@mail.com", "pw1")["token"]
        headers = {"Authorization": "Bearer " + token}
        self.assertEqual(self.client.get("/api/admin/treks", headers=headers).status_code, 403)
        self.assertEqual(self.client.post("/api/admin/treks", json=self.trek(), headers=headers).status_code, 403)

    def test_empty_body_gives_400(self):
        self.assertEqual(self.client.post("/api/admin/treks", headers=self.admin).status_code, 400)

    def test_create_starts_pending_with_slots_and_duration(self):
        self.assertEqual(self.create().status_code, 201)
        trek = self.list_treks()[0]
        self.assertEqual(trek["status"], "Pending")
        self.assertEqual(trek["available_slots"], 10)
        self.assertEqual(trek["duration_days"], 5)
        self.assertIsNone(trek["staff_name"])

    def test_edit_updates_fields(self):
        self.create()
        trek_id = self.list_treks()[0]["id"]
        res = self.client.put(f"/api/admin/treks/{trek_id}", json=self.trek(name="Hampta Pass", total_slots=12), headers=self.admin)
        self.assertEqual(res.status_code, 200)
        trek = self.list_treks()[0]
        self.assertEqual((trek["name"], trek["total_slots"]), ("Hampta Pass", 12))
        self.assertEqual(self.client.put("/api/admin/treks/999", json=self.trek(), headers=self.admin).status_code, 404)

    def test_approve_once_then_400(self):
        self.create()
        url = f"/api/admin/treks/{self.list_treks()[0]['id']}/approve"
        self.assertEqual(self.client.post(url, headers=self.admin).status_code, 200)
        self.assertEqual(self.list_treks()[0]["status"], "Approved")
        self.assertEqual(self.client.post(url, headers=self.admin).status_code, 400)

    def test_delete_trek_without_bookings(self):
        self.create()
        trek_id = self.list_treks()[0]["id"]
        self.assertEqual(self.client.delete(f"/api/admin/treks/{trek_id}", headers=self.admin).status_code, 200)
        self.assertEqual(self.list_treks(), [])

    def test_delete_trek_with_booking_gives_409(self):
        self.create()
        trek_id = self.list_treks()[0]["id"]
        self.client.post("/api/register", json={"name": "Asha", "email": "asha@mail.com", "password": "pw1"})
        user_id = self.login("asha@mail.com", "pw1")["user"]["id"]
        conn = get_db()
        conn.execute("INSERT INTO bookings (user_id, trek_id) VALUES (?, ?)", (user_id, trek_id))
        conn.commit()
        conn.close()
        self.assertEqual(self.list_treks()[0]["available_slots"], 9)
        res = self.client.delete(f"/api/admin/treks/{trek_id}", headers=self.admin)
        self.assertEqual(res.status_code, 409)
        self.assertEqual(len(self.list_treks()), 1)

    def test_bad_input_gives_400(self):
        no_name = self.trek()
        no_name.pop("name")
        cases = [
            self.trek(start_date="2026-12-05", end_date="2026-12-01"),
            self.trek(start_date="01-12-2026"),
            self.trek(start_date="20261201"),
            self.trek(difficulty="Extreme"),
            self.trek(total_slots=-1),
            no_name,
        ]
        for form in cases:
            with self.subTest(form=form):
                self.assertEqual(self.client.post("/api/admin/treks", json=form, headers=self.admin).status_code, 400)
        self.assertEqual(self.list_treks(), [])


if __name__ == "__main__":
    unittest.main()
