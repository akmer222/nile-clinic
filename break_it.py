import sqlite3
from pathlib import Path

SCHEMA = Path("app/db/schema.sql").read_text(encoding="utf-8")


def make_db(foreign_keys: bool) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute(f"PRAGMA foreign_keys = {'ON' if foreign_keys else 'OFF'}")
    conn.executescript(SCHEMA)
    conn.execute("INSERT INTO doctors VALUES (1, 'Dr. Adel', 'Internal Medicine', 450)")
    conn.execute("INSERT INTO patients VALUES (1, 'Ahmed Ali', '01012345678')")
    conn.execute("INSERT INTO slots VALUES (1, 1, '2026-12-17 18:30')")
    conn.execute("INSERT INTO slots VALUES (2, 1, '2026-12-17 19:00')")
    conn.execute("INSERT INTO appointments (patient_id, slot_id) VALUES (1, 1)")  # one valid booking
    conn.commit()
    return conn


def attack(conn, label, sql):
    try:
        conn.execute(sql)
        conn.commit()
        print(f"  ACCEPTED (bad!)  {label}")
    except sqlite3.IntegrityError as e:
        print(f"  rejected         {label}  ->  {e}")


ATTACKS = [
    ("slot 999999 does not exist", "INSERT INTO appointments (patient_id, slot_id) VALUES (1, 999999)"),
    ("patient 999 does not exist", "INSERT INTO appointments (patient_id, slot_id) VALUES (999, 2)"),
    ("slot 1 booked twice", "INSERT INTO appointments (patient_id, slot_id) VALUES (1, 1)"),
    ("phone '123'", "INSERT INTO patients (full_name, phone) VALUES ('Sara', '123')"),
    ("name is NULL", "INSERT INTO patients (full_name, phone) VALUES (NULL, '01012345678')"),
    ("fee is -5", "INSERT INTO doctors (name, specialty, fee) VALUES ('Dr. X', 'Dermatology', -5)"),
]

for foreign_keys in (False, True):
    print(f"\n--- PRAGMA foreign_keys = {'ON' if foreign_keys else 'OFF (SQLite default)'} ---")
    conn = make_db(foreign_keys)
    for label, sql in ATTACKS:
        attack(conn, label, sql)