from datetime import datetime
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "comfort.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recorded_at TEXT NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL,
            co2 REAL NOT NULL,
            aqi REAL NOT NULL,
            source TEXT NOT NULL CHECK(source IN ('MANUAL','SIMULATED')),
            comfort_label TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn

def classify(temp, humidity, co2, aqi):
    comfortable = (
        20 <= temp <= 26 and 30 <= humidity <= 60
        and co2 <= 1000 and aqi <= 50
    )
    wider_limits = (
        18 <= temp <= 29 and 25 <= humidity <= 70
        and co2 <= 1500 and aqi <= 100
    )
    if comfortable:
        return "Comfortable"
    if wider_limits:
        return "Slightly Uncomfortable"
    return "Uncomfortable"

def add_reading(temp, humidity, co2, aqi, source="MANUAL"):
    if not (-10 <= temp <= 60):
        raise ValueError("Temperature must be between -10 and 60 °C.")
    if not (0 <= humidity <= 100):
        raise ValueError("Humidity must be between 0 and 100%.")
    if not (0 <= co2 <= 10000):
        raise ValueError("CO2 must be between 0 and 10000 ppm.")
    if not (0 <= aqi <= 500):
        raise ValueError("AQI must be between 0 and 500.")
    source = source.upper()
    if source not in ("MANUAL", "SIMULATED"):
        raise ValueError("Source must be MANUAL or SIMULATED.")
    label = classify(temp, humidity, co2, aqi)
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO readings
            (recorded_at, temperature, humidity, co2, aqi, source, comfort_label)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (datetime.now().astimezone().isoformat(timespec="seconds"),
             temp, humidity, co2, aqi, source, label)
        )
    return label

def load_readings():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM readings ORDER BY recorded_at DESC").fetchall()
    return [dict(row) for row in rows]
