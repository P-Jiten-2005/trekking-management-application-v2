import os
import tempfile
import unittest

import config
from init_db import init_db

import app as trek_app


class StaffTreksTest(unittest.TestCase):
    def setUp(self):
        fd, config.DB_PATH = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        init_db()
        self.client = trek_app.app.test_client()
        self.admin = {"Authorization": "Bearer " + self.login(config.ADMIN_EMAIL, config.ADMIN_PASSWORD)["token"]}
        self.ravi = self.create_staff("Ravi", "ravi@mail.com")
        self.meera = self.create_staff("Meera", "meera@mail.com")

    def tearDown(self):
        os.remove(config.DB_PATH)

    def login(self, email, password):
        return self.client.post("/api/login", json={"email": email, "password": password}).get_json()

    def create_staff(self, name, email):
        self.client.post("/api/admin/staff", json={"name": name, "email": email, "password": "staff-pw"}, headers=self.admin)
        login = self.login(email, "staff-pw")
        return {"headers": {"Authorization": "Bearer " + login["token"]}, "id": login["user"]["id"]}

    def register_trekker(self, name="Asha", email="asha@mail.com"):
        self.client.post("/api/register", json={"name": name, "email": email, "password": "pw1"})
        return {"Authorization": "Bearer " + self.login(email, "pw1")["token"]}

    def create_trek(self, staff, name="Kedarkantha", total_slots=5):
        self.client.post(
            "/api/admin/treks",
            json={"name": name, "location": "Uttarakhand", "difficulty": "Moderate", "total_slots": total_slots, "start_date": "2026-12-01", "end_date": "2026-12-05"},
            headers=self.admin,
        )
        trek_id = max(t["id"] for t in self.client.get("/api/admin/treks", headers=self.admin).get_json()["treks"])
        self.client.post(f"/api/admin/treks/{trek_id}/approve", headers=self.admin)
        self.client.post(f"/api/admin/treks/{trek_id}/assign", json={"staff_id": staff["id"]}, headers=self.admin)
        return trek_id

    def open_trek(self, staff, trek_id):
        return self.client.post(f"/api/staff/treks/{trek_id}/status", json={"status": "Open"}, headers=staff["headers"])

    def set_status(self, staff, trek_id, status):
        return self.client.post(f"/api/staff/treks/{trek_id}/status", json={"status": status}, headers=staff["headers"])

    def post(self, staff, path):
        return self.client.post("/api/staff/treks/" + path, headers=staff["headers"])

    def my_trek(self, staff, trek_id):
        treks = self.client.get("/api/staff/treks", headers=staff["headers"]).get_json()["treks"]
        return next(t for t in treks if t["id"] == trek_id)

    def participants(self, staff, trek_id):
        return self.client.get(f"/api/staff/treks/{trek_id}/participants", headers=staff["headers"]).get_json()["participants"]

    def book(self, trekker, trek_id):
        return self.client.post(f"/api/user/treks/{trek_id}/book", headers=trekker)

    def test_trekker_and_admin_get_403_and_no_token_gets_401(self):
        trekker = self.register_trekker()
        for headers in [trekker, self.admin]:
            self.assertEqual(self.client.get("/api/staff/treks", headers=headers).status_code, 403)
            self.assertEqual(self.client.put("/api/staff/treks/1/slots", json={"total_slots": 3}, headers=headers).status_code, 403)
            self.assertEqual(self.client.post("/api/staff/treks/1/status", json={"status": "Open"}, headers=headers).status_code, 403)
            self.assertEqual(self.client.post("/api/staff/treks/1/start", headers=headers).status_code, 403)
            self.assertEqual(self.client.post("/api/staff/treks/1/complete", headers=headers).status_code, 403)
            self.assertEqual(self.client.get("/api/staff/treks/1/participants", headers=headers).status_code, 403)
            self.assertEqual(self.client.post("/api/staff/treks/1/participants/1/remove", headers=headers).status_code, 403)
        self.assertEqual(self.client.get("/api/staff/treks").status_code, 401)
        self.assertEqual(self.client.post("/api/staff/treks/1/start").status_code, 401)

    def test_list_shows_only_my_treks_in_any_status(self):
        mine = self.create_trek(self.ravi, "Kedarkantha")
        self.create_trek(self.meera, "Hampta")
        trekker = self.register_trekker()
        self.open_trek(self.ravi, mine)
        self.book(trekker, mine)
        treks = self.client.get("/api/staff/treks", headers=self.ravi["headers"]).get_json()["treks"]
        self.assertEqual(len(treks), 1)
        self.assertEqual((treks[0]["name"], treks[0]["status"], treks[0]["registered"], treks[0]["available_slots"], treks[0]["duration_days"]), ("Kedarkantha", "Open", 1, 4, 5))

    def test_another_staff_members_trek_gives_404_on_every_route(self):
        theirs = self.create_trek(self.meera)
        headers = self.ravi["headers"]
        responses = [
            self.client.put(f"/api/staff/treks/{theirs}/slots", json={"total_slots": 3}, headers=headers),
            self.client.post(f"/api/staff/treks/{theirs}/status", json={"status": "Open"}, headers=headers),
            self.client.post(f"/api/staff/treks/{theirs}/start", headers=headers),
            self.client.post(f"/api/staff/treks/{theirs}/complete", headers=headers),
            self.client.get(f"/api/staff/treks/{theirs}/participants", headers=headers),
            self.client.post(f"/api/staff/treks/{theirs}/participants/1/remove", headers=headers),
            self.client.post("/api/staff/treks/999/start", headers=headers),
        ]
        for response in responses:
            self.assertEqual(response.status_code, 404)
            self.assertEqual(response.get_json()["error"], "Trek not found")
        self.assertEqual(self.my_trek(self.meera, theirs)["status"], "Approved")

    def test_slots_below_booked_count_gives_400_and_valid_change_works(self):
        trek_id = self.create_trek(self.ravi, total_slots=5)
        self.open_trek(self.ravi, trek_id)
        for name, email in [("Asha", "asha@mail.com"), ("Bala", "bala@mail.com")]:
            self.book(self.register_trekker(name, email), trek_id)
        url = f"/api/staff/treks/{trek_id}/slots"
        self.assertEqual(self.client.put(url, json={"total_slots": 1}, headers=self.ravi["headers"]).status_code, 400)
        for bad in [-1, 2.5, "4", None]:
            self.assertEqual(self.client.put(url, json={"total_slots": bad}, headers=self.ravi["headers"]).status_code, 400)
        self.assertEqual(self.client.put(url, headers=self.ravi["headers"]).status_code, 400)
        self.assertEqual(self.client.put(url, json={"total_slots": 2}, headers=self.ravi["headers"]).status_code, 200)
        trek = self.my_trek(self.ravi, trek_id)
        self.assertEqual((trek["total_slots"], trek["available_slots"]), (2, 0))

    def test_open_close_and_illegal_moves(self):
        trek_id = self.create_trek(self.ravi)
        self.assertEqual(self.set_status(self.ravi, trek_id, "Closed").status_code, 400)
        self.assertEqual(self.set_status(self.ravi, trek_id, "Completed").status_code, 400)
        self.assertEqual(self.set_status(self.ravi, trek_id, "Open").status_code, 200)
        self.assertEqual(self.set_status(self.ravi, trek_id, "Open").status_code, 400)
        self.assertEqual(self.set_status(self.ravi, trek_id, "Closed").status_code, 200)
        self.assertEqual(self.set_status(self.ravi, trek_id, "Open").status_code, 200)
        self.assertEqual(self.my_trek(self.ravi, trek_id)["status"], "Open")

    def test_pending_trek_cannot_be_opened_or_started(self):
        self.client.post(
            "/api/admin/treks",
            json={"name": "Hampta", "location": "Manali", "difficulty": "Easy", "total_slots": 3, "start_date": "2026-12-10", "end_date": "2026-12-12"},
            headers=self.admin,
        )
        trek_id = self.client.get("/api/admin/treks", headers=self.admin).get_json()["treks"][0]["id"]
        self.client.post(f"/api/admin/treks/{trek_id}/assign", json={"staff_id": self.ravi["id"]}, headers=self.admin)
        self.assertEqual(self.set_status(self.ravi, trek_id, "Open").status_code, 400)
        self.assertEqual(self.post(self.ravi, f"{trek_id}/start").status_code, 400)

    def test_open_after_start_is_refused(self):
        trek_id = self.create_trek(self.ravi)
        self.open_trek(self.ravi, trek_id)
        self.post(self.ravi, f"{trek_id}/start")
        response = self.set_status(self.ravi, trek_id, "Open")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"], "A started trek cannot be reopened")

    def test_start_closes_an_open_trek_and_cannot_run_twice(self):
        trek_id = self.create_trek(self.ravi)
        self.assertEqual(self.post(self.ravi, f"{trek_id}/start").status_code, 400)
        self.open_trek(self.ravi, trek_id)
        self.assertEqual(self.post(self.ravi, f"{trek_id}/start").status_code, 200)
        trek = self.my_trek(self.ravi, trek_id)
        self.assertEqual(trek["status"], "Closed")
        self.assertIsNotNone(trek["started_at"])
        self.assertEqual(self.post(self.ravi, f"{trek_id}/start").status_code, 400)
        self.assertEqual(self.book(self.register_trekker(), trek_id).status_code, 400)

    def test_start_keeps_a_closed_trek_closed(self):
        trek_id = self.create_trek(self.ravi)
        self.open_trek(self.ravi, trek_id)
        self.set_status(self.ravi, trek_id, "Closed")
        self.assertEqual(self.post(self.ravi, f"{trek_id}/start").status_code, 200)
        self.assertEqual(self.my_trek(self.ravi, trek_id)["status"], "Closed")

    def test_complete_needs_start_and_completes_booked_bookings(self):
        trek_id = self.create_trek(self.ravi)
        self.open_trek(self.ravi, trek_id)
        asha = self.register_trekker("Asha", "asha@mail.com")
        bala = self.register_trekker("Bala", "bala@mail.com")
        self.book(asha, trek_id)
        self.book(bala, trek_id)
        bala_booking = self.client.get("/api/user/bookings", headers=bala).get_json()["bookings"][0]["id"]
        self.client.post(f"/api/user/bookings/{bala_booking}/cancel", headers=bala)
        self.assertEqual(self.post(self.ravi, f"{trek_id}/complete").status_code, 400)
        self.post(self.ravi, f"{trek_id}/start")
        self.assertEqual(self.post(self.ravi, f"{trek_id}/complete").status_code, 200)
        self.assertEqual(self.my_trek(self.ravi, trek_id)["status"], "Completed")
        self.assertEqual(self.client.get("/api/user/bookings", headers=asha).get_json()["bookings"][0]["status"], "Completed")
        self.assertEqual(self.client.get("/api/user/bookings", headers=bala).get_json()["bookings"][0]["status"], "Cancelled")
        self.assertEqual(self.post(self.ravi, f"{trek_id}/complete").status_code, 400)

    def test_participants_list_excludes_cancelled(self):
        trek_id = self.create_trek(self.ravi)
        self.open_trek(self.ravi, trek_id)
        asha = self.register_trekker("Asha", "asha@mail.com")
        bala = self.register_trekker("Bala", "bala@mail.com")
        self.book(asha, trek_id)
        self.book(bala, trek_id)
        booking_id = self.client.get("/api/user/bookings", headers=bala).get_json()["bookings"][0]["id"]
        self.client.post(f"/api/user/bookings/{booking_id}/cancel", headers=bala)
        people = self.participants(self.ravi, trek_id)
        self.assertEqual([(p["name"], p["email"], p["status"]) for p in people], [("Asha", "asha@mail.com", "Booked")])
        self.assertEqual(self.my_trek(self.ravi, trek_id)["registered"], 1)

    def test_remove_frees_a_slot_and_second_remove_gives_400(self):
        trek_id = self.create_trek(self.ravi, total_slots=2)
        self.open_trek(self.ravi, trek_id)
        asha = self.register_trekker()
        self.book(asha, trek_id)
        booking_id = self.participants(self.ravi, trek_id)[0]["id"]
        self.assertEqual(self.my_trek(self.ravi, trek_id)["available_slots"], 1)
        url = f"/api/staff/treks/{trek_id}/participants/{booking_id}/remove"
        self.assertEqual(self.client.post(url, headers=self.ravi["headers"]).status_code, 200)
        self.assertEqual(self.my_trek(self.ravi, trek_id)["available_slots"], 2)
        self.assertEqual(self.participants(self.ravi, trek_id), [])
        self.assertEqual(self.client.post(url, headers=self.ravi["headers"]).status_code, 400)
        self.assertEqual(self.client.get("/api/user/bookings", headers=asha).get_json()["bookings"][0]["status"], "Cancelled")

    def test_remove_with_a_booking_of_another_trek_gives_404(self):
        mine = self.create_trek(self.ravi, "Kedarkantha")
        other = self.create_trek(self.ravi, "Hampta")
        self.open_trek(self.ravi, other)
        self.book(self.register_trekker(), other)
        booking_id = self.participants(self.ravi, other)[0]["id"]
        self.assertEqual(self.client.post(f"/api/staff/treks/{mine}/participants/{booking_id}/remove", headers=self.ravi["headers"]).status_code, 404)
        self.assertEqual(self.client.post(f"/api/staff/treks/{mine}/participants/999/remove", headers=self.ravi["headers"]).status_code, 404)


if __name__ == "__main__":
    unittest.main()
