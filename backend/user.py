import sqlite3

from flask import Blueprint, g, jsonify, request

from auth import login_required
from db import get_db

user_bp = Blueprint("user", __name__)


@user_bp.get("/api/user/treks")
@login_required("user")
def list_open_treks():
    conn = get_db()
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT id, name, location, difficulty, status, start_date, end_date, description, instructions,
          total_slots - (SELECT COUNT(*) FROM bookings WHERE bookings.trek_id = treks.id AND bookings.status = 'Booked') AS available_slots,
          CAST(julianday(end_date) - julianday(start_date) AS INTEGER) + 1 AS duration_days
        FROM treks WHERE status IN ('Open', 'Approved') ORDER BY start_date
        """
    ).fetchall()
    conn.close()
    return jsonify(treks=[dict(row) for row in rows])


@user_bp.post("/api/user/treks/<int:trek_id>/book")
@login_required("user")
def book_trek(trek_id):
    conn = get_db()
    # BEGIN IMMEDIATE takes the write lock now, so no other booking can change the slot count before this insert (R1)
    conn.execute("BEGIN IMMEDIATE")
    try:
        trek = conn.execute(
            """
            SELECT status, total_slots - (SELECT COUNT(*) FROM bookings WHERE bookings.trek_id = treks.id AND bookings.status = 'Booked')
            FROM treks WHERE id = ?
            """,
            (trek_id,),
        ).fetchone()
        if not trek:
            return jsonify(error="Trek not found"), 404
        if trek[0] != "Open":
            return jsonify(error="This trek is not open for booking"), 400
        booked = conn.execute("SELECT 1 FROM bookings WHERE user_id = ? AND trek_id = ? AND status = 'Booked'", (g.user["id"], trek_id)).fetchone()
        if booked:
            return jsonify(error="You have already booked this trek"), 409
        if trek[1] < 1:
            return jsonify(error="This trek is full"), 409
        conn.execute("INSERT INTO bookings (user_id, trek_id) VALUES (?, ?)", (g.user["id"], trek_id))
        conn.commit()
    except sqlite3.IntegrityError:
        # The partial unique index (D-029) refuses a duplicate the check above did not see
        return jsonify(error="You have already booked this trek"), 409
    finally:
        # Closing without a commit rolls back any early return
        conn.close()
    return jsonify(message="Trek booked"), 201


@user_bp.post("/api/user/bookings/<int:booking_id>/cancel")
@login_required("user")
def cancel_booking(booking_id):
    conn = get_db()
    booking = conn.execute("SELECT status FROM bookings WHERE id = ? AND user_id = ?", (booking_id, g.user["id"])).fetchone()
    if not booking:
        conn.close()
        return jsonify(error="Booking not found"), 404
    if booking[0] != "Booked":
        conn.close()
        return jsonify(error="Only a Booked booking can be cancelled"), 400
    conn.execute("UPDATE bookings SET status = 'Cancelled' WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()
    return jsonify(message="Booking cancelled")


@user_bp.get("/api/user/bookings")
@login_required("user")
def list_my_bookings():
    conn = get_db()
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT bookings.id, bookings.status, bookings.booking_date, treks.name AS trek_name, treks.location, treks.start_date, treks.end_date, treks.status AS trek_status
        FROM bookings JOIN treks ON treks.id = bookings.trek_id
        WHERE bookings.user_id = ?
        ORDER BY bookings.booking_date DESC, bookings.id DESC
        """,
        (g.user["id"],),
    ).fetchall()
    conn.close()
    return jsonify(bookings=[dict(row) for row in rows])


@user_bp.put("/api/user/profile")
@login_required("user")
def update_profile():
    form = request.get_json(silent=True) or {}
    name, phone = form.get("name"), form.get("phone")
    if not isinstance(name, str) or not name.strip():
        return jsonify(error="Name is required"), 400
    if phone is not None and not isinstance(phone, str):
        return jsonify(error="Phone must be text"), 400
    conn = get_db()
    conn.execute("UPDATE users SET name = ?, phone = ? WHERE id = ?", (name.strip(), (phone or "").strip() or None, g.user["id"]))
    conn.commit()
    conn.close()
    return jsonify(message="Profile updated")
