import os
import tempfile
import unittest

import config
from auth import login_required, make_token
from db import get_db
from init_db import init_db

import app as trek_app


@trek_app.app.get("/test/admin-only")
@login_required("admin")
def admin_only():
    return {"ok": True}


class AuthTest(unittest.TestCase):
    def setUp(self):
        fd, config.DB_PATH = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        init_db()
        self.client = trek_app.app.test_client()

    def tearDown(self):
        os.remove(config.DB_PATH)

    def register(self, email="asha@mail.com", **extra):
        return self.client.post("/api/register", json={"name": "Asha", "email": email, "password": "pw1", **extra})

    def login(self, email="asha@mail.com", password="pw1"):
        return self.client.post("/api/login", json={"email": email, "password": password})

    def auth(self, token):
        return {"Authorization": "Bearer " + token}

    def set_status(self, email, status):
        conn = get_db()
        conn.execute("UPDATE users SET status = ? WHERE email = ?", (status, email))
        conn.commit()
        conn.close()

    def test_register_creates_user_role_even_if_role_sent(self):
        self.assertEqual(self.register(role="admin").status_code, 201)
        self.assertEqual(self.login().get_json()["user"]["role"], "user")

    def test_register_needs_fields_and_unique_email(self):
        self.assertEqual(self.client.post("/api/register", json={"email": "x@mail.com"}).status_code, 400)
        self.register()
        self.assertEqual(self.register(email="ASHA@mail.com").status_code, 409)

    def test_empty_body_gives_400_for_register_and_login(self):
        self.assertEqual(self.client.post("/api/register").status_code, 400)
        self.assertEqual(self.client.post("/api/login").status_code, 400)

    def test_login_and_me(self):
        self.register()
        token = self.login().get_json()["token"]
        res = self.client.get("/api/me", headers=self.auth(token))
        self.assertEqual(res.get_json()["user"]["email"], "asha@mail.com")
        self.assertNotIn("password_hash", res.get_json()["user"])

    def test_wrong_password_and_unknown_email(self):
        self.register()
        self.assertEqual(self.login(password="nope").status_code, 401)
        self.assertEqual(self.login(email="ghost@mail.com").status_code, 401)

    def test_admin_logs_in_with_config_credentials(self):
        res = self.login(config.ADMIN_EMAIL, config.ADMIN_PASSWORD)
        self.assertEqual(res.get_json()["user"]["role"], "admin")

    def test_blacklisted_user_cannot_log_in(self):
        self.register()
        self.set_status("asha@mail.com", "blacklisted")
        self.assertEqual(self.login().status_code, 403)

    def test_token_stops_working_once_user_is_deactivated(self):
        self.register()
        token = self.login().get_json()["token"]
        self.set_status("asha@mail.com", "deactivated")
        self.assertEqual(self.client.get("/api/me", headers=self.auth(token)).status_code, 403)

    def test_missing_tampered_and_expired_tokens_rejected(self):
        self.register()
        token = self.login().get_json()["token"]
        self.assertEqual(self.client.get("/api/me").status_code, 401)
        self.assertEqual(self.client.get("/api/me", headers=self.auth(token[:-2] + "xx")).status_code, 401)
        config.TOKEN_HOURS = -1
        expired = make_token(2, "user")
        config.TOKEN_HOURS = 24
        self.assertEqual(self.client.get("/api/me", headers=self.auth(expired)).status_code, 401)

    def test_role_check(self):
        self.register()
        user_token = self.login().get_json()["token"]
        admin_token = self.login(config.ADMIN_EMAIL, config.ADMIN_PASSWORD).get_json()["token"]
        self.assertEqual(self.client.get("/test/admin-only", headers=self.auth(user_token)).status_code, 403)
        self.assertEqual(self.client.get("/test/admin-only", headers=self.auth(admin_token)).status_code, 200)

    def test_index_page_served(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"vue.global.prod.js", res.data)


if __name__ == "__main__":
    unittest.main()
