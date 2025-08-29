"""
Builds SQLite DB at src/data/banking.db from schema and data SQL files.
"""
import sqlite3, os, pathlib

BASE = pathlib.Path(__file__).parent
DB_PATH = BASE / "banking.db"
SCHEMA_SQL = BASE / "banking_schema_sqlite.sql"
DATA_SQL = BASE / "banking_data.sql"

def run_sql_file(cur, path):
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()
    cur.executescript(sql)

def main():
    if DB_PATH.exists():
        print(f"Recreating DB: {DB_PATH}")
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    print("Applying schema...")
    run_sql_file(cur, SCHEMA_SQL)
    print("Seeding data...")
    run_sql_file(cur, DATA_SQL)
    conn.commit()
    conn.close()
    print(f"Done. DB at {DB_PATH}")

if __name__ == "__main__":
    main()
