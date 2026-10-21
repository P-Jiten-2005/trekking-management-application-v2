import os

DB_PATH = os.path.join(os.path.dirname(__file__), "trekking.db")

# Local demo values only (D-036)
ADMIN_NAME = "Admin"
ADMIN_EMAIL = "admin@trek.local"
ADMIN_PASSWORD = "admin123"
SECRET_KEY = "change-me-for-a-real-deployment"
TOKEN_HOURS = 24
