"""Run the ABC analysis (sql/06 to sql/11, and sql/13) and save each result to output/*.csv.

Usage: python3 scripts/run_abc.py
Reads only public files: data/sales_2026_anonymized.csv and data/product_features.csv.
Works in memory, so it does not create or change wine.db.
"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUERIES = ["07_abc_summary", "08_abc_by_price_band", "09_abc_bottles_vs_revenue",
           "10_features_a_vs_c", "11_color_same_price", "13_band_concentration"]


def load(con, table, path, columns):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        if header != [c.split()[0] for c in columns]:
            raise SystemExit(f"CHECK FAILED: unexpected columns in {path.name}: {header}")
        con.execute(f"CREATE TABLE {table} ({', '.join(columns)})")
        con.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(columns))})", reader)


def main():
    con = sqlite3.connect(":memory:")
    load(con, "sales_raw", ROOT / "data" / "sales_2026_anonymized.csv",
         ["family TEXT", "product TEXT", "qty INTEGER", "avg_price REAL"])
    load(con, "product_features", ROOT / "data" / "product_features.csv",
         ["product TEXT", "category TEXT", "color TEXT", "sweetness TEXT", "sparkling TEXT"])
    for name in ("01_clean", "06_abc_class"):
        con.executescript((ROOT / "sql" / f"{name}.sql").read_text(encoding="utf-8"))

    # Checks: one class per clean product, and every product has features
    clean, classed, with_features = con.execute("""
        SELECT (SELECT COUNT(*) FROM sales_clean), (SELECT COUNT(*) FROM product_class),
               (SELECT COUNT(*) FROM product_class JOIN product_features USING (product))""").fetchone()
    if not clean == classed == with_features:
        raise SystemExit(f"CHECK FAILED: {clean} clean, {classed} classed, {with_features} with features")
    print(f"CHECK OK: {clean} products, each with one class and one row of features")

    for name in QUERIES:
        cur = con.execute((ROOT / "sql" / f"{name}.sql").read_text(encoding="utf-8"))
        rows = [[d[0] for d in cur.description], *cur.fetchall()]
        with open(ROOT / "output" / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)
        print(f"\n{name}")
        for row in rows:
            print("  " + " | ".join(str(v) for v in row))


if __name__ == "__main__":
    main()
