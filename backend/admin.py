import sqlite3
from datetime import date

from flask import Blueprint, jsonify, request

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
          CAST(julianday(end_date) - julianday(start_date) AS INTEGER) + 1 AS duration_days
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
