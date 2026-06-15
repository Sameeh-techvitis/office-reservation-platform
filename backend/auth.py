import os
import secrets
import time
import urllib.parse
from flask import Blueprint, redirect, request, session, jsonify, url_for
from factorial import exchange_code_for_token, get_credentials

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

FACTORIAL_AUTHORIZE_URL = "https://api.factorialhr.com/oauth/authorize"
SCOPES = "employees time_off"


@auth_bp.get("/login")
def login():
    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state
    redirect_uri = url_for("auth.callback", _external=True)
    params = {
        "client_id": os.environ["FACTORIAL_CLIENT_ID"],
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": SCOPES,
        "state": state,
    }
    return redirect(f"{FACTORIAL_AUTHORIZE_URL}?{urllib.parse.urlencode(params)}")


@auth_bp.get("/callback")
def callback():
    error = request.args.get("error")
    if error:
        return jsonify({"error": error}), 400

    state = request.args.get("state")
    if not state or state != session.pop("oauth_state", None):
        return jsonify({"error": "invalid state parameter"}), 400

    code = request.args.get("code")
    if not code:
        return jsonify({"error": "missing code"}), 400

    redirect_uri = url_for("auth.callback", _external=True)
    try:
        token_data = exchange_code_for_token(code, redirect_uri)
        access_token = token_data["access_token"]
        credentials = get_credentials(access_token)
    except Exception as exc:
        return jsonify({"error": "authentication failed", "detail": str(exc)}), 502

    session["access_token"] = access_token
    session["refresh_token"] = token_data.get("refresh_token", "")
    session["token_expires_at"] = time.time() + token_data.get("expires_in", 3600) - 60
    session["employee_id"] = str(credentials["id"])
    session["company_id"] = str(credentials.get("company_id", ""))
    # Factorial returns role on the credentials object; treat "admin" as manager
    raw_role = credentials.get("role", "")
    session["role"] = "manager" if raw_role in ("admin", "manager") else "employee"

    return redirect("/")


@auth_bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"ok": True})
