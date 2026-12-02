"""Create the Olist tables in Postgres and check they exist (T1.3, step 2)."""

import os
import re
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv()

SCHEMA_FILE = Path("sql/schema.sql")


def main():
    conn_info = (
        f"host=localhost port=5432 "
        f"dbname={os.environ['POSTGRES_DB']} "
        f"user={os.environ['POSTGRES_USER']} "
        f"password={os.environ['POSTGRES_PASSWORD']}"
    )
    schema_sql = SCHEMA_FILE.read_text(encoding="utf-8")
    expected = set(re.findall(r"CREATE TABLE (\w+)", schema_sql))

    with psycopg.connect(conn_info) as conn:
        conn.execute(schema_sql)
        rows = conn.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'public'"
        ).fetchall()

    found = {row[0] for row in rows}
    missing = expected - found

    print(f"Expected {len(expected)} tables, found {len(found)} in the database.")
    if missing:
        raise SystemExit(f"ERROR: missing tables: {sorted(missing)}")
    print("OK: all tables exist.")


if __name__ == "__main__":
    main()