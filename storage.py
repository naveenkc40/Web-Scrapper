# storage.py
import csv
import sqlite3
import os
from config import CSV_PATH, DB_PATH, DB_TABLE


# ── CSV ────────────────────────────────────────────────────────────────
def save_to_csv(records: list[dict], path: str = CSV_PATH) -> None:
    """Append records to CSV, writing header only on first run."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    file_exists = os.path.isfile(path)

    with open(path, "a", newline="", encoding="utf-8") as f:
        if not records:
            return
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        if not file_exists:
            writer.writeheader()        # write header once
        writer.writerows(records)

    print(f"[CSV]  ✓ {len(records)} records saved → {path}")


# ── SQLite ─────────────────────────────────────────────────────────────
def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    return sqlite3.connect(db_path)


def create_table(conn: sqlite3.Connection) -> None:
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS {DB_TABLE} (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT,
            company    TEXT,
            location   TEXT,
            date       TEXT,
            url        TEXT UNIQUE,     -- UNIQUE prevents duplicate rows on re-runs
            scraped_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()


def save_to_db(records: list[dict], conn: sqlite3.Connection) -> int:
    """Insert records, silently skipping any URL already in the DB."""
    cursor  = conn.cursor()
    inserted = 0
    for r in records:
        cursor.execute(f"""
            INSERT OR IGNORE INTO {DB_TABLE}
                (title, company, location, date, url)
            VALUES
                (:title, :company, :location, :date, :url)
        """, r)
        inserted += cursor.rowcount
    conn.commit()
    print(f"[DB]   ✓ {inserted}/{len(records)} new rows inserted → {DB_PATH}")
    return inserted