import os
import threading
import requests

FACTORIAL_BASE = "https://api.factorialhr.com/api/2026-04-01"

_wfh_type_id_cache: int | None = None
_wfh_cache_lock = threading.Lock()


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def get_credentials(token: str) -> dict:
    """Return identity fields from Factorial (employee_id, company_id, role)."""
    resp = requests.get(
        f"{FACTORIAL_BASE}/resources/api_public/credentials",
        headers=_auth_headers(token),
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["data"]


def _fetch_wfh_type_id(token: str) -> int:
    resp = requests.get(
        f"{FACTORIAL_BASE}/resources/timeoff/leave_types",
        headers=_auth_headers(token),
        timeout=10,
    )
    resp.raise_for_status()
    for lt in resp.json().get("data", []):
        if "work" in lt.get("name", "").lower() and "home" in lt.get("name", "").lower():
            return lt["id"]
    raise ValueError("Could not find WFH leave type in Factorial")


def get_wfh_type_id(token: str) -> int:
    global _wfh_type_id_cache
    with _wfh_cache_lock:
        if _wfh_type_id_cache is None:
            _wfh_type_id_cache = _fetch_wfh_type_id(token)
        return _wfh_type_id_cache


def is_employee_wfh(token: str, employee_id: str, date: str) -> bool:
    """Return True if the employee has an approved WFH leave on the given date (YYYY-MM-DD)."""
    wfh_type_id = get_wfh_type_id(token)
    resp = requests.get(
        f"{FACTORIAL_BASE}/resources/timeoff/leaves",
        headers=_auth_headers(token),
        params={"employee_id": employee_id, "date": date},
        timeout=10,
    )
    resp.raise_for_status()
    for leave in resp.json().get("data", []):
        if leave.get("leave_type_id") == wfh_type_id and leave.get("status") == "approved":
            return True
    return False


def exchange_code_for_token(code: str, redirect_uri: str) -> dict:
    """Exchange an OAuth2 authorization code for an access token."""
    resp = requests.post(
        "https://api.factorialhr.com/oauth/token",
        data={
            "grant_type": "authorization_code",
            "client_id": os.environ["FACTORIAL_CLIENT_ID"],
            "client_secret": os.environ["FACTORIAL_CLIENT_SECRET"],
            "redirect_uri": redirect_uri,
            "code": code,
        },
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def refresh_access_token(refresh_token: str) -> dict:
    """Exchange a refresh token for a new access token."""
    resp = requests.post(
        "https://api.factorialhr.com/oauth/token",
        data={
            "grant_type": "refresh_token",
            "client_id": os.environ["FACTORIAL_CLIENT_ID"],
            "client_secret": os.environ["FACTORIAL_CLIENT_SECRET"],
            "refresh_token": refresh_token,
        },
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()
