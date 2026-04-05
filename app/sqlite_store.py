from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class ParkingSQLiteStore:
    def __init__(self, db_path: str = "parking.db"):
        self.db_path = db_path
        self._memory_connection: sqlite3.Connection | None = None
        if db_path == ":memory:":
            self._memory_connection = sqlite3.connect(":memory:")
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        return self._memory_connection or sqlite3.connect(self.db_path)

    def _initialize(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True) if Path(self.db_path).parent.as_posix() != '.' else None
        conn = self._connect()
        with conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS parking_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS parking_spaces (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    zone TEXT NOT NULL,
                    is_available INTEGER NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS reservations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    car_number TEXT NOT NULL,
                    reservation_start TEXT NOT NULL,
                    reservation_end TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'PENDING_ADMIN_CONFIRMATION'
                )
                """
            )
            conn.commit()
        self.seed_defaults()

    def seed_defaults(self) -> None:
        conn = self._connect()
        with conn:
            cursor = conn.cursor()
            defaults = {
                "working_hours": "Every day from 06:00 to 23:00.",
                "hourly_price": "3 EUR per hour.",
                "daily_price": "18 EUR per day.",
                "location": "12 Central Avenue, next to Terminal A.",
            }
            for key, value in defaults.items():
                cursor.execute(
                    "INSERT OR IGNORE INTO parking_settings(key, value) VALUES (?, ?)",
                    (key, value),
                )

            current_count = cursor.execute("SELECT COUNT(*) FROM parking_spaces").fetchone()[0]
            if current_count == 0:
                for zone, quantity in {"A": 3, "B": 2, "EV": 1}.items():
                    for _ in range(quantity):
                        cursor.execute(
                            "INSERT INTO parking_spaces(zone, is_available) VALUES (?, 1)",
                            (zone,),
                        )
            conn.commit()

    def get_setting(self, key: str) -> str | None:
        conn = self._connect()
        with conn:
            row = conn.execute(
                "SELECT value FROM parking_settings WHERE key = ?",
                (key,),
            ).fetchone()
        return row[0] if row else None

    def get_available_space_count(self) -> int:
        conn = self._connect()
        with conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM parking_spaces WHERE is_available = 1"
            ).fetchone()
        return int(row[0])

    def save_reservation(self, reservation: Any) -> int:
        conn = self._connect()
        with conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO reservations(
                    first_name,
                    last_name,
                    car_number,
                    reservation_start,
                    reservation_end,
                    status
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    reservation.first_name,
                    reservation.last_name,
                    reservation.car_number,
                    reservation.reservation_start,
                    reservation.reservation_end,
                    "PENDING_ADMIN_CONFIRMATION",
                ),
            )
            conn.commit()
            return int(cursor.lastrowid)
