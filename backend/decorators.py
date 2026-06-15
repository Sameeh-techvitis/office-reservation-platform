import time
from functools import wraps
from flask import session, jsonify
from db import get_db
from factorial import refresh_access_token


def _ensure_valid_token() -> bool:
    """Refresh the access token if it is expired or about to expire.
    Returns False (and clears the session) if refresh fails."""
    if time.time() < session.get("token_expires_at", 0):
        return True
    try:
        td = refresh_access_token(session["refresh_token"])
        session["access_token"] = td["access_token"]
        session["token_expires_at"] = time.time() + td.get("expires_in", 3600) - 60
        if "refresh_token" in td:
            session["refresh_token"] = td["refresh_token"]
        return True
    except Exception:
        session.clear()
        return False


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("employee_id"):
            return jsonify({"error": "authentication required"}), 401
        if not _ensure_valid_token():
            return jsonify({"error": "session expired, please log in again"}), 401
        return f(*args, **kwargs)
    return decorated


def manager_only(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("employee_id"):
            return jsonify({"error": "authentication required"}), 401
        if not _ensure_valid_token():
            return jsonify({"error": "session expired, please log in again"}), 401
        if session.get("role") != "manager":
            return jsonify({"error": "manager access required"}), 403
        return f(*args, **kwargs)
    return decorated


def owns_booking(f):
    """Inject the booking row as `booking` kwarg; reject if it doesn't belong to the session user."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("employee_id"):
            return jsonify({"error": "authentication required"}), 401
        booking_id = kwargs.get("booking_id")
        with get_db() as conn:
            booking = conn.execute(
                "SELECT * FROM bookings WHERE id = ?", (booking_id,)
            ).fetchone()
        if booking is None:
            return jsonify({"error": "booking not found"}), 404
        if str(booking["employee_id"]) != str(session["employee_id"]):
            return jsonify({"error": "forbidden"}), 403
        kwargs["booking"] = booking
        return f(*args, **kwargs)
    return decorated
