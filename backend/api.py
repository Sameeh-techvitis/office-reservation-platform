import os
from flask import Blueprint, request, session, jsonify
from db import get_db
from decorators import login_required, manager_only, owns_booking
from factorial import is_employee_wfh

api_bp = Blueprint("api", __name__, url_prefix="/api")

# Total desks in the office — override via env var
TOTAL_DESKS = int(os.environ.get("TOTAL_DESKS", "20"))
ALL_DESKS = [str(i) for i in range(1, TOTAL_DESKS + 1)]


@api_bp.get("/slots")
@login_required
def get_slots():
    date = request.args.get("date")
    if not date:
        return jsonify({"error": "date query parameter required (YYYY-MM-DD)"}), 400

    token = session["access_token"]

    with get_db() as conn:
        booked_rows = conn.execute(
            "SELECT desk_id FROM bookings WHERE date = ?", (date,)
        ).fetchall()
        fixed_rows = conn.execute("SELECT desk_id FROM fixed_seats").fetchall()

    booked_desks = {row["desk_id"] for row in booked_rows}
    fixed_desks = {row["desk_id"] for row in fixed_rows}

    # A desk is available if it's not booked and not a fixed seat (fixed seats are
    # reserved for their owners outside the normal booking pool)
    available = [
        d for d in ALL_DESKS
        if d not in booked_desks and d not in fixed_desks
    ]

    # If the requesting employee is WFH they have no available desks
    employee_id = session["employee_id"]
    wfh = is_employee_wfh(token, employee_id, date)

    return jsonify({
        "date": date,
        "available_desks": [] if wfh else available,
        "employee_wfh": wfh,
    })


@api_bp.post("/bookings")
@login_required
def create_booking():
    data = request.get_json(silent=True) or {}
    desk_id = data.get("desk_id")
    date = data.get("date")

    if not desk_id or not date:
        return jsonify({"error": "desk_id and date are required"}), 400

    if str(desk_id) not in ALL_DESKS:
        return jsonify({"error": "invalid desk_id"}), 400

    employee_id = session["employee_id"]
    token = session["access_token"]

    # Block booking when employee is WFH
    if is_employee_wfh(token, employee_id, date):
        return jsonify({"error": "cannot book a desk on a WFH day"}), 409

    # Block if desk_id is a fixed seat owned by someone else
    with get_db() as conn:
        fixed = conn.execute(
            "SELECT employee_id FROM fixed_seats WHERE desk_id = ?", (str(desk_id),)
        ).fetchone()
        if fixed and str(fixed["employee_id"]) != str(employee_id):
            return jsonify({"error": "desk is a fixed seat for another employee"}), 409

        try:
            cur = conn.execute(
                "INSERT INTO bookings (employee_id, desk_id, date) VALUES (?, ?, ?)",
                (employee_id, str(desk_id), date),
            )
            conn.commit()
            booking_id = cur.lastrowid
        except Exception as exc:
            if "UNIQUE constraint failed" in str(exc):
                return jsonify({"error": "desk already booked for that date"}), 409
            raise

    return jsonify({"id": booking_id, "employee_id": employee_id, "desk_id": str(desk_id), "date": date}), 201


@api_bp.delete("/bookings/<int:booking_id>")
@login_required
@owns_booking
def cancel_booking(booking_id: int, booking=None):
    with get_db() as conn:
        conn.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
        conn.commit()
    return jsonify({"ok": True})


@api_bp.get("/reservations")
@manager_only
def list_reservations():
    date = request.args.get("date")
    with get_db() as conn:
        if date:
            rows = conn.execute(
                "SELECT * FROM bookings WHERE date = ? ORDER BY date, desk_id", (date,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM bookings ORDER BY date, desk_id"
            ).fetchall()
    return jsonify([dict(r) for r in rows])
