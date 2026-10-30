import sqlite3
from datetime import date

from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash

from auth import login_required
from db import get_db

admin_bp = Blueprint("admin", __name__)

DIFFICULTIES = ("Easy", "Moderate", "Hard")


def check_trek(form):
    # Raises ValueError with the message to send back; the routes turn it into a 400
    if any(form.get(field) in (None, "") for field in ("name", "location", "difficulty", "total_slots", "start_date", "end_date")):
        raise ValueError("Name, location, difficulty, total slots and dates are required")
    if form["difficulty"] not in DIFFICULTIES:
        raise ValueError("Difficulty must be Easy, Moderate or Hard")
    if type(form["total_slots"]) is not int or form["total_slots"] < 0:
        raise ValueError("Total slots must be a whole number, 0 or more")
    try:
        start = date.fromisoformat(form["start_date"])
        end = date.fromisoformat(form["end_date"])
    except (TypeError, ValueError):
        raise ValueError("Dates must be in YYYY-MM-DD form")
    if start.isoformat() != form["start_date"] or end.isoformat() != form["end_date"]:
        raise ValueError("Dates must be in YYYY-MM-DD form")
    if end < start:
        raise ValueError("End date cannot be before start date")


@admin_bp.get("/api/admin/treks")
@login_required("admin")
def list_treks():
    conn = get_db()
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT id, name, location, difficulty, total_slots, status, start_date, end_date, description, instructions,
          total_slots - (SELECT COUNT(*) FROM bookings WHERE bookings.trek_id = treks.id AND bookings.status = 'Booked') AS available_slots,
          CAST(julianday(end_date) - julianday(start_date) AS INTEGER) + 1 AS duration_days,
          (SELECT name FROM users WHERE users.id = treks.assigned_staff_id) AS staff_name
        FROM treks ORDER BY start_date
        """
    ).fetchall()
    conn.close()
    return jsonify(treks=[dict(row) for row in rows])


@admin_bp.post("/api/admin/treks")
@login_required("admin")
def create_trek():
    form = request.get_json(silent=True) or {}
    try:
        check_trek(form)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    conn = get_db()
    conn.execute(
        "INSERT INTO treks (name, location, difficulty, total_slots, start_date, end_date, description, instructions) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (form["name"], form["location"], form["difficulty"], form["total_slots"], form["start_date"], form["end_date"], form.get("description"), form.get("instructions")),
    )
    conn.commit()
    conn.close()
    return jsonify(message="Trek created"), 201


@admin_bp.put("/api/admin/treks/<int:trek_id>")
@login_required("admin")
def update_trek(trek_id):
    form = request.get_json(silent=True) or {}
    try:
        check_trek(form)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    conn = get_db()
    cursor = conn.execute(
        "UPDATE treks SET name = ?, location = ?, difficulty = ?, total_slots = ?, start_date = ?, end_date = ?, description = ?, instructions = ? WHERE id = ?",
        (form["name"], form["location"], form["difficulty"], form["total_slots"], form["start_date"], form["end_date"], form.get("description"), form.get("instructions"), trek_id),
    )
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        return jsonify(error="Trek not found"), 404
    return jsonify(message="Trek updated")


@admin_bp.delete("/api/admin/treks/<int:trek_id>")
@login_required("admin")
def delete_trek(trek_id):
    conn = get_db()
    # Any booking row, even a cancelled one, keeps the history (R4, D-030)
    booking_count = conn.execute("SELECT COUNT(*) FROM bookings WHERE trek_id = ?", (trek_id,)).fetchone()[0]
    if booking_count:
        conn.close()
        return jsonify(error="This trek has bookings, so it cannot be deleted"), 409
    cursor = conn.execute("DELETE FROM treks WHERE id = ?", (trek_id,))
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        return jsonify(error="Trek not found"), 404
    return jsonify(message="Trek deleted")


@admin_bp.post("/api/admin/treks/<int:trek_id>/approve")
@login_required("admin")
def approve_trek(trek_id):
    conn = get_db()
    trek = conn.execute("SELECT status FROM treks WHERE id = ?", (trek_id,)).fetchone()
    if not trek:
        conn.close()
        return jsonify(error="Trek not found"), 404
    if trek[0] != "Pending":
        conn.close()
        return jsonify(error="Only a Pending trek can be approved"), 400
    conn.execute("UPDATE treks SET status = 'Approved' WHERE id = ?", (trek_id,))
    conn.commit()
    conn.close()
    return jsonify(message="Trek approved")


@admin_bp.get("/api/admin/staff")
@login_required("admin")
def list_staff():
    conn = get_db()
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT users.id, users.name, users.email, users.phone, users.status,
          staff_profile.experience_years, staff_profile.specialization,
          (SELECT COUNT(*) FROM treks WHERE treks.assigned_staff_id = users.id) AS trek_count
        FROM users JOIN staff_profile ON staff_profile.user_id = users.id
        ORDER BY users.name
        """
    ).fetchall()
    conn.close()
    return jsonify(staff=[dict(row) for row in rows])


@admin_bp.post("/api/admin/staff")
@login_required("admin")
def create_staff():
    form = request.get_json(silent=True) or {}
    if not form.get("name") or not form.get("email") or not form.get("password"):
        return jsonify(error="Name, email and password are required"), 400
    experience = form.get("experience_years")
    if experience is not None and (type(experience) is not int or experience < 0):
        return jsonify(error="Experience must be a whole number, 0 or more"), 400
    conn = get_db()
    try:
        # Both rows in one transaction: a failure leaves no user without a staff profile
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash, role, phone) VALUES (?, ?, ?, 'staff', ?)",
            (form["name"], form["email"].lower(), generate_password_hash(form["password"]), form.get("phone")),
        )
        conn.execute(
            "INSERT INTO staff_profile (user_id, experience_years, specialization) VALUES (?, ?, ?)",
            (cursor.lastrowid, experience, form.get("specialization")),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="That email is already registered"), 409
    finally:
        conn.close()
    return jsonify(message="Staff created"), 201


@admin_bp.put("/api/admin/staff/<int:user_id>")
@login_required("admin")
def update_staff(user_id):
    form = request.get_json(silent=True) or {}
    if not form.get("name"):
        return jsonify(error="Name is required"), 400
    experience = form.get("experience_years")
    if experience is not None and (type(experience) is not int or experience < 0):
        return jsonify(error="Experience must be a whole number, 0 or more"), 400
    conn = get_db()
    cursor = conn.execute("UPDATE users SET name = ?, phone = ? WHERE id = ? AND role = 'staff'", (form["name"], form.get("phone"), user_id))
    found = cursor.rowcount
    conn.execute("UPDATE staff_profile SET experience_years = ?, specialization = ? WHERE user_id = ?", (experience, form.get("specialization"), user_id))
    conn.commit()
    conn.close()
    if not found:
        return jsonify(error="Staff member not found"), 404
    return jsonify(message="Staff updated")


@admin_bp.post("/api/admin/treks/<int:trek_id>/assign")
@login_required("admin")
def assign_trek(trek_id):
    form = request.get_json(silent=True) or {}
    conn = get_db()
    trek = conn.execute("SELECT id FROM treks WHERE id = ?", (trek_id,)).fetchone()
    user = conn.execute("SELECT role FROM users WHERE id = ?", (form.get("staff_id"),)).fetchone()
    if not trek or not user:
        conn.close()
        return jsonify(error="Trek or staff member not found"), 404
    if user[0] != "staff":
        conn.close()
        return jsonify(error="Only a staff member can be assigned to a trek"), 400
    conn.execute("UPDATE treks SET assigned_staff_id = ? WHERE id = ?", (form["staff_id"], trek_id))
    conn.commit()
    conn.close()
    return jsonify(message="Staff assigned")
