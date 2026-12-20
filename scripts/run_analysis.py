"""Build the clean view, run every analysis query, save each result to output/*.csv.

Usage: python scripts/run_analysis.py
Checks that every bottle-based result adds up to the cleaned total.
"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SQL, OUT = ROOT / "sql", ROOT / "output"
QUERIES = ["02_price_bands.sql", "03_brands.sql", "04_under_over_40.sql", "05_brand_a_by_band.sql"]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    with sqlite3.connect(ROOT / "wine.db") as con:
        con.executescript((SQL / "01_clean.sql").read_text(encoding="utf-8"))
        rows, brands, total = con.execute(
            "SELECT COUNT(*), COUNT(DISTINCT brand), SUM(qty) FROM sales_clean").fetchone()
        print(f"sales_clean: {rows} rows, {brands} brands, {total:,} bottles")
        for name in QUERIES:
            cur = con.execute((SQL / name).read_text(encoding="utf-8"))
            headers = [d[0] for d in cur.description]
            result = cur.fetchall()
            out = OUT / name.replace(".sql", ".csv")
            with open(out, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows([headers, *result])
            check = ""
            if headers[1] == "bottles":
                s = sum(r[1] for r in result)
                check = "  [OK - adds up]" if s == total else f"  [CHECK: {s:,} != {total:,}]"
            print(f"{out.name}: {len(result)} rows{check}")




def export_for_tableau() -> None:
    """One row per product, with its band, for the Tableau Public dashboard."""
    q = """SELECT brand, product, qty AS bottles, ROUND(avg_price, 2) AS avg_price, ROUND(revenue, 2) AS revenue,
                  CASE WHEN avg_price < 20 THEN '1. Under 20' WHEN avg_price < 30 THEN '2. 20-30'
                       WHEN avg_price < 40 THEN '3. 30-40' WHEN avg_price < 50 THEN '4. 40-50'
                       WHEN avg_price < 60 THEN '5. 50-60' ELSE '6. 60+' END AS price_band,
                  CASE WHEN avg_price < 40 THEN 'Under 40' ELSE '40+' END AS price_group
           FROM sales_clean ORDER BY brand, product"""
    (ROOT / "tableau").mkdir(exist_ok=True)
    with sqlite3.connect(ROOT / "wine.db") as con:
        cur = con.execute(q)
        with open(ROOT / "tableau" / "wine_sales_2026_clean.csv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([[d[0] for d in cur.description], *cur.fetchall()])
    print("tableau/wine_sales_2026_clean.csv written")


if __name__ == "__main__":
    main()
    export_for_tableau()
