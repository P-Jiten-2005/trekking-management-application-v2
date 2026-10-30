import os
import tempfile
import unittest

import config
from init_db import init_db

import app as trek_app


class StaffTest(unittest.TestCase):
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

    def register_trekker(self):
        self.client.post("/api/register", json={"name": "Asha", "email": "asha@mail.com", "password": "pw1"})
        return self.login("asha@mail.com", "pw1")

    def staff(self, **changes):
        form = {"name": "Ravi", "email": "Ravi@Mail.com", "password": "staff-pw", "phone": "9000000001", "experience_years": 3, "specialization": "Snow"}
        form.update(changes)
        return form

    def create(self, **changes):
        return self.client.post("/api/admin/staff", json=self.staff(**changes), headers=self.admin)

    def list_staff(self):
        return self.client.get("/api/admin/staff", headers=self.admin).get_json()["staff"]

    def staff_id(self, name):
        return next(s["id"] for s in self.list_staff() if s["name"] == name)

    def create_trek(self):
        self.client.post(
            "/api/admin/treks",
            json={"name": "Kedarkantha", "location": "Uttarakhand", "difficulty": "Moderate", "total_slots": 10, "start_date": "2026-12-01", "end_date": "2026-12-05"},
            headers=self.admin,
        )
        return self.list_treks()[0]["id"]

    def list_treks(self):
        return self.client.get("/api/admin/treks", headers=self.admin).get_json()["treks"]

    def test_non_admin_gets_403(self):
        headers = {"Authorization": "Bearer " + self.register_trekker()["token"]}
        self.assertEqual(self.client.get("/api/admin/staff", headers=headers).status_code, 403)
        self.assertEqual(self.client.post("/api/admin/staff", json=self.staff(), headers=headers).status_code, 403)
        self.assertEqual(self.client.post("/api/admin/treks/1/assign", json={"staff_id": 1}, headers=headers).status_code, 403)

    def test_created_staff_logs_in_with_typed_password(self):
        self.assertEqual(self.create().status_code, 201)
        self.assertEqual(self.login("ravi@mail.com", "staff-pw")["user"]["role"], "staff")

    def test_duplicate_email_gives_409(self):
        self.create()
        self.assertEqual(self.create(email="RAVI@mail.com").status_code, 409)

    def test_missing_fields_and_negative_experience_give_400(self):
        no_password = self.staff()
        no_password.pop("password")
        for form in [no_password, self.staff(experience_years=-1)]:
            with self.subTest(form=form):
                self.assertEqual(self.client.post("/api/admin/staff", json=form, headers=self.admin).status_code, 400)

    def test_empty_body_gives_400(self):
        self.assertEqual(self.client.post("/api/admin/staff", headers=self.admin).status_code, 400)
        self.assertEqual(self.client.put("/api/admin/staff/1", headers=self.admin).status_code, 400)

    def test_list_shows_staff_with_trek_count(self):
        self.create()
        self.create_trek()
        self.client.post(f"/api/admin/treks/{self.list_treks()[0]['id']}/assign", json={"staff_id": self.staff_id("Ravi")}, headers=self.admin)
        ravi = self.list_staff()[0]
        self.assertEqual((ravi["name"], ravi["email"], ravi["experience_years"], ravi["trek_count"]), ("Ravi", "ravi@mail.com", 3, 1))

    def test_edit_changes_fields_but_not_email_or_password(self):
        self.create()
        res = self.client.put(
            f"/api/admin/staff/{self.staff_id('Ravi')}",
            json={"name": "Ravi K", "phone": "9111", "experience_years": 5, "specialization": "Trekking", "email": "other@mail.com", "password": "changed"},
            headers=self.admin,
        )
        self.assertEqual(res.status_code, 200)
        ravi = self.list_staff()[0]
        self.assertEqual((ravi["name"], ravi["phone"], ravi["experience_years"], ravi["specialization"]), ("Ravi K", "9111", 5, "Trekking"))
        self.assertEqual(ravi["email"], "ravi@mail.com")
        self.assertIn("token", self.login("ravi@mail.com", "staff-pw"))

    def test_edit_of_non_staff_gives_404(self):
        admin_id = self.login(config.ADMIN_EMAIL, config.ADMIN_PASSWORD)["user"]["id"]
        self.assertEqual(self.client.put(f"/api/admin/staff/{admin_id}", json={"name": "Admin"}, headers=self.admin).status_code, 404)

    def test_assign_then_reassign_replaces_staff(self):
        self.create()
        self.create(name="Meera", email="meera@mail.com")
        trek_id = self.create_trek()
        url = f"/api/admin/treks/{trek_id}/assign"
        self.assertEqual(self.client.post(url, json={"staff_id": self.staff_id("Ravi")}, headers=self.admin).status_code, 200)
        self.assertEqual(self.list_treks()[0]["staff_name"], "Ravi")
        self.client.post(url, json={"staff_id": self.staff_id("Meera")}, headers=self.admin)
        self.assertEqual(self.list_treks()[0]["staff_name"], "Meera")

    def test_assign_rejects_trekker_and_missing_ids(self):
        self.create()
        trek_id = self.create_trek()
        trekker_id = self.register_trekker()["user"]["id"]
        url = f"/api/admin/treks/{trek_id}/assign"
        self.assertEqual(self.client.post(url, json={"staff_id": trekker_id}, headers=self.admin).status_code, 400)
        self.assertEqual(self.client.post(url, json={"staff_id": 999}, headers=self.admin).status_code, 404)
        self.assertEqual(self.client.post("/api/admin/treks/999/assign", json={"staff_id": self.staff_id("Ravi")}, headers=self.admin).status_code, 404)


if __name__ == "__main__":
    unittest.main()
