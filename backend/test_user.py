import os
import tempfile
import unittest

import config
from db import get_db
from init_db import init_db

import app as trek_app


class UserBookingTest(unittest.TestCase):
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

    def register_trekker(self, name="Asha", email="asha@mail.com"):
        self.client.post("/api/register", json={"name": name, "email": email, "password": "pw1"})
        login = self.login(email, "pw1")
        return {"Authorization": "Bearer " + login["token"]}, login["user"]["id"]

    def create_open_trek(self, total_slots=5, name="Kedarkantha", status="Open"):
        self.client.post(
            "/api/admin/treks",
            json={"name": name, "location": "Uttarakhand", "difficulty": "Moderate", "total_slots": total_slots, "start_date": "2026-12-01", "end_date": "2026-12-05"},
            headers=self.admin,
        )
        trek_id = max(t["id"] for t in self.client.get("/api/admin/treks", headers=self.admin).get_json()["treks"])
        # The test sets the status directly, so it does not depend on the staff routes
        conn = get_db()
        conn.execute("UPDATE treks SET status = ? WHERE id = ?", (status, trek_id))
        conn.commit()
        conn.close()
        return trek_id

    def book(self, headers, trek_id):
        return self.client.post(f"/api/user/treks/{trek_id}/book", headers=headers)

    def cancel(self, headers, booking_id):
        return self.client.post(f"/api/user/bookings/{booking_id}/cancel", headers=headers)

    def list_treks(self, headers):
        return self.client.get("/api/user/treks", headers=headers).get_json()["treks"]

    def list_bookings(self, headers):
        return self.client.get("/api/user/bookings", headers=headers).get_json()["bookings"]

    def test_admin_and_staff_get_403_and_no_token_gets_401(self):
        self.client.post("/api/admin/staff", json={"name": "Ravi", "email": "ravi@mail.com", "password": "staff-pw"}, headers=self.admin)
        staff = {"Authorization": "Bearer " + self.login("ravi@mail.com", "staff-pw")["token"]}
        for headers in [self.admin, staff]:
            self.assertEqual(self.client.get("/api/user/treks", headers=headers).status_code, 403)
            self.assertEqual(self.book(headers, 1).status_code, 403)
            self.assertEqual(self.cancel(headers, 1).status_code, 403)
            self.assertEqual(self.client.get("/api/user/bookings", headers=headers).status_code, 403)
        self.assertEqual(self.client.get("/api/user/treks").status_code, 401)

    def test_list_shows_open_treks_with_slots_and_status(self):
        headers, _ = self.register_trekker()
        self.create_open_trek(total_slots=5)
        self.client.post("/api/admin/treks", json={"name": "Hampta", "location": "Manali", "difficulty": "Easy", "total_slots": 3, "start_date": "2026-12-10", "end_date": "2026-12-12"}, headers=self.admin)
        treks = self.list_treks(headers)
        self.assertEqual([(t["name"], t["status"], t["available_slots"], t["duration_days"]) for t in treks], [("Kedarkantha", "Open", 5, 5)])

    def test_booking_reduces_available_slots_by_one(self):
        headers, _ = self.register_trekker()
        trek_id = self.create_open_trek(total_slots=5)
        self.assertEqual(self.book(headers, trek_id).status_code, 201)
        self.assertEqual(self.list_treks(headers)[0]["available_slots"], 4)

    def test_non_open_trek_gives_400(self):
        headers, _ = self.register_trekker()
        self.client.post("/api/admin/treks", json={"name": "Hampta", "location": "Manali", "difficulty": "Easy", "total_slots": 3, "start_date": "2026-12-10", "end_date": "2026-12-12"}, headers=self.admin)
        pending_id = self.client.get("/api/admin/treks", headers=self.admin).get_json()["treks"][0]["id"]
        self.assertEqual(self.book(headers, pending_id).status_code, 400)

    def test_booking_same_trek_twice_gives_409(self):
        headers, _ = self.register_trekker()
        trek_id = self.create_open_trek()
        self.book(headers, trek_id)
        self.assertEqual(self.book(headers, trek_id).status_code, 409)

    def test_full_trek_gives_409_for_second_user(self):
        first, _ = self.register_trekker("Asha", "asha@mail.com")
        second, _ = self.register_trekker("Ravi", "ravi@mail.com")
        trek_id = self.create_open_trek(total_slots=1)
        self.assertEqual(self.book(first, trek_id).status_code, 201)
        self.assertEqual(self.book(second, trek_id).status_code, 409)

    def test_missing_trek_gives_404(self):
        headers, _ = self.register_trekker()
        self.assertEqual(self.book(headers, 999).status_code, 404)

    def test_cancel_frees_the_slot(self):
        headers, _ = self.register_trekker()
        trek_id = self.create_open_trek(total_slots=5)
        self.book(headers, trek_id)
        booking_id = self.list_bookings(headers)[0]["id"]
        self.assertEqual(self.cancel(headers, booking_id).status_code, 200)
        self.assertEqual(self.list_treks(headers)[0]["available_slots"], 5)

    def test_cancelling_someone_elses_booking_gives_404(self):
        owner, _ = self.register_trekker("Asha", "asha@mail.com")
        other, _ = self.register_trekker("Ravi", "ravi@mail.com")
        self.book(owner, self.create_open_trek())
        booking_id = self.list_bookings(owner)[0]["id"]
        self.assertEqual(self.cancel(other, booking_id).status_code, 404)
        self.assertEqual(self.list_bookings(owner)[0]["status"], "Booked")

    def test_cancelling_twice_gives_400(self):
        headers, _ = self.register_trekker()
        self.book(headers, self.create_open_trek())
        booking_id = self.list_bookings(headers)[0]["id"]
        self.cancel(headers, booking_id)
        self.assertEqual(self.cancel(headers, booking_id).status_code, 400)

    def test_booking_again_after_cancel_creates_new_row(self):
        headers, _ = self.register_trekker()
        trek_id = self.create_open_trek()
        self.book(headers, trek_id)
        self.cancel(headers, self.list_bookings(headers)[0]["id"])
        self.assertEqual(self.book(headers, trek_id).status_code, 201)
        self.assertEqual(len(self.list_bookings(headers)), 2)

    def test_bookings_list_shows_active_and_cancelled(self):
        headers, _ = self.register_trekker()
        trek_id = self.create_open_trek(name="Kedarkantha")
        self.book(headers, trek_id)
        self.cancel(headers, self.list_bookings(headers)[0]["id"])
        self.book(headers, trek_id)
        bookings = self.list_bookings(headers)
        self.assertEqual([(b["trek_name"], b["status"]) for b in bookings], [("Kedarkantha", "Booked"), ("Kedarkantha", "Cancelled")])

    def test_list_includes_approved_but_not_pending_closed_or_completed(self):
        headers, _ = self.register_trekker()
        for name, status in [("Open one", "Open"), ("Approved one", "Approved"), ("Pending one", "Pending"), ("Closed one", "Closed"), ("Completed one", "Completed")]:
            self.create_open_trek(name=name, status=status)
        self.assertEqual(sorted((t["name"], t["status"]) for t in self.list_treks(headers)), [("Approved one", "Approved"), ("Open one", "Open")])

    def test_booking_an_approved_trek_gives_400(self):
        headers, _ = self.register_trekker()
        trek_id = self.create_open_trek(status="Approved")
        response = self.book(headers, trek_id)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"], "This trek is not open for booking")

    def test_bookings_carry_the_trek_status(self):
        headers, _ = self.register_trekker()
        self.book(headers, self.create_open_trek())
        self.assertEqual(self.list_bookings(headers)[0]["trek_status"], "Open")

    def update_profile(self, headers, **form):
        return self.client.put("/api/user/profile", json=form, headers=headers)

    def test_profile_update_persists_and_keeps_email(self):
        headers, _ = self.register_trekker()
        self.assertEqual(self.update_profile(headers, name="Asha Rao", phone="9000000002").status_code, 200)
        user = self.client.get("/api/me", headers=headers).get_json()["user"]
        self.assertEqual((user["name"], user["phone"], user["email"]), ("Asha Rao", "9000000002", "asha@mail.com"))

    def test_profile_name_must_be_non_empty_text(self):
        headers, _ = self.register_trekker()
        for name in ["", "   ", None, 5]:
            self.assertEqual(self.update_profile(headers, name=name, phone="1").status_code, 400)
        self.assertEqual(self.client.put("/api/user/profile", headers=headers).status_code, 400)
        self.assertEqual(self.client.get("/api/me", headers=headers).get_json()["user"]["name"], "Asha")

    def test_profile_phone_must_be_text_and_empty_becomes_null(self):
        headers, _ = self.register_trekker()
        self.assertEqual(self.update_profile(headers, name="Asha", phone=12345).status_code, 400)
        self.update_profile(headers, name="Asha", phone="9000000002")
        self.assertEqual(self.update_profile(headers, name="Asha", phone="").status_code, 200)
        self.assertIsNone(self.client.get("/api/me", headers=headers).get_json()["user"]["phone"])
        self.update_profile(headers, name="Asha", phone="9000000002")
        self.update_profile(headers, name="Asha")
        self.assertIsNone(self.client.get("/api/me", headers=headers).get_json()["user"]["phone"])

    def test_profile_needs_a_trekker_token(self):
        self.client.post("/api/admin/staff", json={"name": "Ravi", "email": "ravi@mail.com", "password": "staff-pw"}, headers=self.admin)
        staff = {"Authorization": "Bearer " + self.login("ravi@mail.com", "staff-pw")["token"]}
        for headers in [self.admin, staff]:
            self.assertEqual(self.update_profile(headers, name="X").status_code, 403)
        self.assertEqual(self.client.put("/api/user/profile", json={"name": "X"}).status_code, 401)


if __name__ == "__main__":
    unittest.main()
