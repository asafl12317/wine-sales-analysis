"""Load the anonymized sales export (CSV) into SQLite table sales_raw.

Usage: python scripts/load_to_sqlite.py
Reads data/sales_2026_anonymized.csv, creates/overwrites wine.db in the project root.
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = ["family", "product", "qty", "avg_price"]


def main() -> None:
    df = pd.read_csv(ROOT / "data" / "sales_2026_anonymized.csv")
    if list(df.columns) != COLUMNS:
        raise SystemExit(f"Expected columns {COLUMNS}, got {list(df.columns)}")
    with sqlite3.connect(ROOT / "wine.db") as con:
        df.to_sql("sales_raw", con, if_exists="replace", index=False)
        rows, qty = con.execute("SELECT COUNT(*), SUM(qty) FROM sales_raw").fetchone()
    print(f"Loaded {rows} rows into wine.db (sales_raw). Total qty incl. returns: {qty:,}")


if __name__ == "__main__":
    main()
