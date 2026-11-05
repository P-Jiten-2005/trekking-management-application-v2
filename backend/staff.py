import sqlite3

from flask import Blueprint, g, jsonify, request

from auth import login_required
from db import get_db

staff_bp = Blueprint("staff", __name__)


def find_trek(conn, trek_id):
    # One query on id and assigned_staff_id: a missing trek and another staff member's trek look the same (ST7)
    return conn.execute("SELECT status, started_at FROM treks WHERE id = ? AND assigned_staff_id = ?", (trek_id, g.user["id"])).fetchone()


@staff_bp.get("/api/staff/treks")
@login_required("staff")
def list_my_treks():
    conn = get_db()
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT id, name, location, difficulty, status, start_date, end_date, total_slots, started_at,
          total_slots - (SELECT COUNT(*) FROM bookings WHERE bookings.trek_id = treks.id AND bookings.status = 'Booked') AS available_slots,
          CAST(julianday(end_date) - julianday(start_date) AS INTEGER) + 1 AS duration_days,
          (SELECT COUNT(*) FROM bookings WHERE bookings.trek_id = treks.id AND bookings.status != 'Cancelled') AS registered
        FROM treks WHERE assigned_staff_id = ? ORDER BY start_date
        """,
        (g.user["id"],),
    ).fetchall()
    conn.close()
    return jsonify(treks=[dict(row) for row in rows])


@staff_bp.put("/api/staff/treks/<int:trek_id>/slots")
@login_required("staff")
def set_slots(trek_id):
    form = request.get_json(silent=True) or {}
    conn = get_db()
    if not find_trek(conn, trek_id):
        conn.close()
        return jsonify(error="Trek not found"), 404
    slots = form.get("total_slots")
    if type(slots) is not int or slots < 0:
        conn.close()
        return jsonify(error="Total slots must be a whole number, 0 or more"), 400
    # Write lock first, so no booking can land between this count and the UPDATE (R1)
    conn.execute("BEGIN IMMEDIATE")
    booked = conn.execute("SELECT COUNT(*) FROM bookings WHERE trek_id = ? AND status = 'Booked'", (trek_id,)).fetchone()[0]
    if slots < booked:
        conn.close()
        return jsonify(error=f"Total slots cannot be below the {booked} booked"), 400
    conn.execute("UPDATE treks SET total_slots = ? WHERE id = ?", (slots, trek_id))
    conn.commit()
    conn.close()
    return jsonify(message="Slots updated")


@staff_bp.post("/api/staff/treks/<int:trek_id>/status")
@login_required("staff")
def set_status(trek_id):
    form = request.get_json(silent=True) or {}
    conn = get_db()
    trek = find_trek(conn, trek_id)
    if not trek:
        conn.close()
        return jsonify(error="Trek not found"), 404
    status = form.get("status")
    if status not in ("Open", "Closed"):
        conn.close()
        return jsonify(error="Status must be Open or Closed"), 400
    if status == "Open" and trek[1]:
        conn.close()
        return jsonify(error="A started trek cannot be reopened"), 400
    if status == "Open" and trek[0] not in ("Approved", "Closed"):
        conn.close()
        return jsonify(error="Only an Approved or Closed trek can be opened"), 400
    if status == "Closed" and trek[0] != "Open":
        conn.close()
        return jsonify(error="Only an Open trek can be closed"), 400
    conn.execute("UPDATE treks SET status = ? WHERE id = ?", (status, trek_id))
    conn.commit()
    conn.close()
    return jsonify(message=f"Trek is now {status}")


@staff_bp.post("/api/staff/treks/<int:trek_id>/start")
@login_required("staff")
def start_trek(trek_id):
    conn = get_db()
    trek = find_trek(conn, trek_id)
    if not trek:
        conn.close()
        return jsonify(error="Trek not found"), 404
    if trek[0] not in ("Open", "Closed") or trek[1]:
        conn.close()
        return jsonify(error="Only an Open or Closed trek that has not started can be started"), 400
    # An Open trek is closed in the same step so nobody can book a trek that is underway (D-068)
    conn.execute("UPDATE treks SET started_at = CURRENT_TIMESTAMP, status = 'Closed' WHERE id = ?", (trek_id,))
    conn.commit()
    conn.close()
    return jsonify(message="Trek started")


@staff_bp.post("/api/staff/treks/<int:trek_id>/complete")
@login_required("staff")
def complete_trek(trek_id):
    conn = get_db()
    trek = find_trek(conn, trek_id)
    if not trek:
        conn.close()
        return jsonify(error="Trek not found"), 404
    if not trek[1] or trek[0] == "Completed":
        conn.close()
        return jsonify(error="Only a started trek that is not completed can be completed"), 400
    # Both updates share one commit (D-033)
    conn.execute("UPDATE treks SET status = 'Completed' WHERE id = ?", (trek_id,))
    conn.execute("UPDATE bookings SET status = 'Completed' WHERE trek_id = ? AND status = 'Booked'", (trek_id,))
    conn.commit()
    conn.close()
    return jsonify(message="Trek completed")


@staff_bp.get("/api/staff/treks/<int:trek_id>/participants")
@login_required("staff")
def list_participants(trek_id):
    conn = get_db()
    if not find_trek(conn, trek_id):
        conn.close()
        return jsonify(error="Trek not found"), 404
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT bookings.id, users.name, users.email, users.phone, bookings.status, bookings.booking_date
        FROM bookings JOIN users ON users.id = bookings.user_id
        WHERE bookings.trek_id = ? AND bookings.status != 'Cancelled'
        ORDER BY bookings.booking_date, bookings.id
        """,
        (trek_id,),
    ).fetchall()
    conn.close()
    return jsonify(participants=[dict(row) for row in rows])


@staff_bp.post("/api/staff/treks/<int:trek_id>/participants/<int:booking_id>/remove")
@login_required("staff")
def remove_participant(trek_id, booking_id):
    conn = get_db()
    if not find_trek(conn, trek_id):
        conn.close()
        return jsonify(error="Trek not found"), 404
    booking = conn.execute("SELECT status FROM bookings WHERE id = ? AND trek_id = ?", (booking_id, trek_id)).fetchone()
    if not booking:
        conn.close()
        return jsonify(error="Booking not found"), 404
    if booking[0] != "Booked":
        conn.close()
        return jsonify(error="Only a Booked booking can be removed"), 400
    conn.execute("UPDATE bookings SET status = 'Cancelled' WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()
    return jsonify(message="Participant removed")
