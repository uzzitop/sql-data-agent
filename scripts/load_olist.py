"""Create the Olist tables, load the CSV files and check the row counts (T1.3)."""

import csv
import os
import re
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv()

SCHEMA_FILE = Path("sql/schema.sql")
DATA_DIR = Path("data/raw")

# Table -> CSV file. The order matters: a table is loaded
# only after the tables it points to (foreign keys).
TABLE_FILES = {
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "product_category_name_translation": "product_category_name_translation.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
}


def connection_info():
    return (
        f"host=localhost port=5432 "
        f"dbname={os.environ['POSTGRES_DB']} "
        f"user={os.environ['POSTGRES_USER']} "
        f"password={os.environ['POSTGRES_PASSWORD']}"
    )


def check_files():
    missing = []
    for name in TABLE_FILES.values():
        if not (DATA_DIR / name).exists():
            missing.append(name)
    if missing:
        raise SystemExit(f"ERROR: missing CSV files in {DATA_DIR}: {missing}")


def create_tables(conn, schema_sql):
    expected = set(re.findall(r"CREATE TABLE (\w+)", schema_sql))
    conn.execute(schema_sql)
    all_rows = conn.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'public'"
    ).fetchall()
    found = set()
    for one_row in all_rows:
        found.add(one_row[0])
    missing = expected - found
    print(f"Expected {len(expected)} tables, found {len(found)} in the database.")
    if missing:
        raise SystemExit(f"ERROR: missing tables: {sorted(missing)}")
    if expected != set(TABLE_FILES):
        raise SystemExit("ERROR: schema.sql and TABLE_FILES list different tables.")


def count_csv_rows(csv_path):
    with open(csv_path, encoding="utf-8", newline="") as f:
        total = 0
        for csv_row in csv.reader(f):
            total = total + 1
        return total - 1  # minus the header


def load_table(conn, table, csv_path):
    sql = f"COPY {table} FROM STDIN WITH (FORMAT csv, HEADER true)"
    with conn.cursor() as cur:
        with cur.copy(sql) as copy:
            copy.write(csv_path.read_bytes())
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    expected = count_csv_rows(csv_path)
    if count != expected:
        raise SystemExit(f"ERROR: {table} has {count:,} rows, but its CSV has {expected:,}.")
    print(f"  {table}: {count:,} rows (CSV: {expected:,}) OK")


def main():
    check_files()
    schema_sql = SCHEMA_FILE.read_text(encoding="utf-8")

    with psycopg.connect(connection_info()) as conn:
        create_tables(conn, schema_sql)
        print("Loading CSV files...")
        for table, file_name in TABLE_FILES.items():
            load_table(conn, table, DATA_DIR / file_name)

    print("OK: tables created and data loaded.")


if __name__ == "__main__":
    main()