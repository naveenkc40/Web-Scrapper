# query_data.py
# Run this after scraper.py to explore what was collected.

import sqlite3
import csv
from config import DB_PATH, DB_TABLE, CSV_PATH


def query_db(sql: str) -> list[tuple]:
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(sql).fetchall()
    conn.close()
    return rows


if __name__ == "__main__":

    # ── 1. Total count ─────────────────────────────────────────────────
    total = query_db(f"SELECT COUNT(*) FROM {DB_TABLE}")[0][0]
    print(f"Total jobs in DB : {total}")

    # ── 2. Python-related jobs ─────────────────────────────────────────
    print("\n── Python jobs ───────────────────────────────────────────")
    for row in query_db(f"""
        SELECT title, company, location
        FROM   {DB_TABLE}
        WHERE  title LIKE '%Python%'
        ORDER  BY title
    """):
        print(f"  {row[0]:<45} | {row[1]:<30} | {row[2]}")

    # ── 3. Jobs grouped by location ────────────────────────────────────
    print("\n── Jobs per state ────────────────────────────────────────")
    for row in query_db(f"""
        SELECT SUBSTR(location, -2) AS state, COUNT(*) AS cnt
        FROM   {DB_TABLE}
        GROUP  BY state
        ORDER  BY cnt DESC
    """):
        print(f"  {row[0]} : {row[1]} jobs")

    # ── 4. Quick CSV peek ──────────────────────────────────────────────
    print("\n── First 3 rows from CSV ─────────────────────────────────")
    with open(CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i >= 3:
                break
            print(f"  {row}")