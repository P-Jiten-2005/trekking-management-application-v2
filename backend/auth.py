import base64
import hashlib
import hmac
import json
import sqlite3
import time
from functools import wraps

from flask import Blueprint, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

import config
from db import get_db

auth_bp = Blueprint("auth", __name__)


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def sign(text):
    return b64(hmac.new(config.SECRET_KEY.encode(), text.encode(), hashlib.sha256).digest())


def make_token(user_id, role):
    header = b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    payload = b64(json.dumps({"id": user_id, "role": role, "exp": int(time.time()) + config.TOKEN_HOURS * 3600}).encode())
    return f"{header}.{payload}.{sign(header + '.' + payload)}"


def read_token(token):
    try:
        header, payload, signature = token.split(".")
    except ValueError:
        return None
    if not hmac.compare_digest(signature, sign(header + "." + payload)):
        return None
    data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    return data if data["exp"] > time.time() else None


def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            data = read_token(request.headers.get("Authorization", "").removeprefix("Bearer "))
            if not data:
                return jsonify(error="Please log in"), 401
            conn = get_db()
            conn.row_factory = sqlite3.Row
            user = conn.execute("SELECT id, name, email, phone, role, status FROM users WHERE id = ?", (data["id"],)).fetchone()
            conn.close()
            # Checked on every request, so blocking a user takes effect before their token expires (D-013)
            if not user or user["status"] != "active":
                return jsonify(error="Your account is not active"), 403
            if role and user["role"] != role:
                return jsonify(error="Not allowed"), 403
            g.user = dict(user)
            return view(*args, **kwargs)
        return wrapper
    return decorator


@auth_bp.post("/api/register")
def register():
    form = request.get_json(silent=True) or {}
    if not form.get("name") or not form.get("email") or not form.get("password"):
        return jsonify(error="Name, email and password are required"), 400
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (name, email, password_hash, role, phone) VALUES (?, ?, ?, 'user', ?)",
            (form["name"], form["email"].lower(), generate_password_hash(form["password"]), form.get("phone")),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="That email is already registered"), 409
    finally:
        conn.close()
    return jsonify(message="Registered, please log in"), 201


@auth_bp.post("/api/login")
def login():
    form = request.get_json(silent=True) or {}
    if not form.get("email") or not form.get("password"):
        return jsonify(error="Email and password are required"), 400
    conn = get_db()
    conn.row_factory = sqlite3.Row
    user = conn.execute("SELECT * FROM users WHERE email = ?", ((form.get("email") or "").lower(),)).fetchone()
    conn.close()
    if not user or not check_password_hash(user["password_hash"], form.get("password") or ""):
        return jsonify(error="Wrong email or password"), 401
    if user["status"] != "active":
        return jsonify(error=f"Your account is {user['status']}"), 403
    return jsonify(token=make_token(user["id"], user["role"]), user={"id": user["id"], "name": user["name"], "role": user["role"]})


@auth_bp.get("/api/me")
@login_required()
def me():
    return jsonify(user=g.user)
