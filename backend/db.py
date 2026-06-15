import sqlite3
import os

DB_PATH = os.environ.get("DB_PATH", "bookings.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS bookings (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                desk_id   TEXT NOT NULL,
                date      TEXT NOT NULL,
                UNIQUE(desk_id, date)
            );

            CREATE TABLE IF NOT EXISTS fixed_seats (
                employee_id TEXT PRIMARY KEY,
                desk_id     TEXT NOT NULL
            );
        """)
