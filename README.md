# Wine Sales 2026: Where the Bottles Go, and What It Does to Profit

**Author:** Asaf Lakunishok · **Tools:** SQL (SQLite) · Python (pandas, matplotlib) · Tableau Public

**[▶ Interactive dashboard on Tableau Public](https://public.tableau.com/views/WineSales2026WheretheProfitIs/WineSales2026)**

A sales-team manager at a wine distributor felt his team was "selling too many cheap bottles".
I took his 2026 sales export from Qlik, turned that feeling into measurable questions, and
delivered a management deck with three concrete actions and a way to measure them.

> **Data note:** real sales data, shared with the manager's permission. Brand and product
> names are replaced (Brand A, P001...), and bottle volumes are multiplied by a constant factor.
> Prices and every percentage are unchanged.

**This repo has two parts:**

| | Question | Outcome |
|---|---|---|
| **Part 1** (below) | Where do the bottles sell, and what does it do to profit? | A management deck with three actions |
| **[Part 2: ABC analysis and upgrade map](#part-2-abc-analysis-and-upgrade-map)** | Which products matter, and what can we offer one step up? | Three products approved by the manager for a pilot. [▶ Dashboard](https://public.tableau.com/app/profile/asaf.lakunishok/viz/WinecatlogABC2026/WineCatalogABC2026) |

![Bottles vs revenue by price band](charts/4_bottles_vs_revenue.png)

---

## Business questions

1. Which price band do the bottles actually sell in?
2. How much of the volume do the leading brands hold?
3. How do bottles under 40 ILS compare with bottles at 40 ILS and up, in volume, revenue and profit?
4. Where is the realistic lever to raise gross profit?

## Data

One annual export, 372 rows, 4 columns: brand family, product, quantity (bottles), net average price
(already after the standard 30% list discount).

**Cleaning decisions** (each agreed with the manager and logged in a decision log):

| Decision | Why | Effect |
|---|---|---|
| Removed rows with qty ≤ 0 or price ≤ 0 | Returns and credits, not sales | 50 rows out |
| Removed vermouth (2 families) | Out of scope, not wine | 4 more rows out |
| Merged "Brand A" and "Brand A Line 2" | Same brand split across two families in the system | 39 families → 32 brands |
| Price band = product's **net average price** | It is the price the customer actually paid | 6 bands: under 20, 20-30 ... 60+ |
| Shares measured in **bottles** | Confirmed with the manager | — |

Result: 372 → 318 clean rows, 32 brands. Every query is checked to add up to the clean bottle total.

## Approach

```
Qlik export → load_to_sqlite.py → SQLite (sales_raw)
            → 01_clean.sql (VIEW sales_clean)
            → 02-05 analysis queries → output/*.csv
            → make_charts.py → charts/*.png
            → margin_scenario.py → profit estimate + upgrade scenario
            → Tableau Public dashboard
```

SQL techniques used: a cleaning `VIEW`, `CASE WHEN` banding, conditional aggregation
(`SUM(CASE WHEN ...)`), CTEs, and window functions (`ROW_NUMBER() OVER`, `SUM() OVER ()`) to rank
brands and group the long tail as "Others" in a single query ([03_brands.sql](sql/03_brands.sql)).

## Findings

| Price band (ILS) | % of bottles | % of revenue | Products |
|---|---:|---:|---:|
| Under 20 | 23.9% | 15.9% | 48 |
| **20-30** | **57.6%** | **51.3%** | 114 |
| 30-40 | 4.4% | 5.5% | 43 |
| 40-50 | 8.7% | 15.6% | 34 |
| 50-60 | 3.7% | 7.2% | 23 |
| 60+ | 1.6% | 4.5% | 56 |

1. **86% of bottles sell under 40 ILS, and 58% in a single band, 20-30 ILS.**
2. **The 14% of bottles at 40 ILS and up bring 27% of revenue.** Average price 52.0 vs 22.6 ILS (×2.3).
3. **The 30-40 band is almost empty: 4% of bottles despite 43 products.** It is the natural first step up, and nobody is selling it.
4. **Brand A is 31% of all bottles and 46.5% of the 20-30 band**, but only about 1% of its bottles are at 40 ILS and up.
5. **Volume is concentrated:** the top 7 brands are 81% of bottles; 25 brands share the other 19%.
6. **The catalog already holds the upgrade path:** 100 products sit at 30-60 ILS. More products are not needed.

## Profit (estimate)

The export has no cost data. The manager estimates a ~30% margin in every band, so I modelled
gross profit as 30% of revenue and labelled it as an estimate everywhere.

- Profit per bottle: **6.8 ILS under 40 vs 15.6 ILS at 40+.**
- Because the margin % is the same across bands, profit grows in shekels only when the customer picks a pricier bottle.
- **Scenario:** if 5% of the 20-30 bottles are sold one step up, gross profit rises by about **+1.0%** (to 30-40) or **+2.6%** (to 40-50), with no new customers and no new products.
- Assumption stated in the deck: the customer buys the same number of bottles.

## Recommendations delivered

| # | Data point | Action |
|---|---|---|
| 1 | Brand A = 46.5% of the 20-30 band | Start with Brand A customers: offer them Brand A's pricier lines. The manager described the brand choice as "convenience and quality", which makes it the easiest upgrade. |
| 2 | 30-40 band = 4% of bottles, 43 products | Focus the sales reps on a ladder: 20-30 → 30-40 → 40-50, one step at a time. |
| 3 | +7.1 ILS profit per bottle moved to 40-50 | Pay bonuses only on sales above a baseline, not on every premium bottle (otherwise the bonus pays for sales that happen anyway). |

**Metric:** share of bottles at 40 ILS and up, from 14% to ~17%.
**Guardrail:** counts as success only if total gross profit and total bottles do not fall, so the
target cannot be "met" just by selling fewer cheap bottles.

## Tableau dashboard

[![Tableau dashboard](charts/tableau_dashboard.png)](https://public.tableau.com/views/WineSales2026WheretheProfitIs/WineSales2026)

Four views on one page: share of bottles and share of revenue by price band, estimated profit
per bottle (under 40 vs 40+ ILS), and the top 10 brands. The brand shares use a
`{FIXED : SUM([Bottles])}` LOD expression, because a Top N filter runs before table
calculations and would otherwise compute each share out of the top 10 only.

The workbook itself is in [tableau/wine_sales_2026_dashboard.twbx](tableau/wine_sales_2026_dashboard.twbx).

## Limitations

- One year only: no trend and no seasonality (no monthly breakdown in the export).
- No cost per product: profit is an estimate from the manager's 30% figure.
- No customer or sales-rep columns: results are at product level only.

## Part 2: ABC analysis and upgrade map

**[▶ Interactive dashboard on Tableau Public](https://public.tableau.com/app/profile/asaf.lakunishok/viz/WinecatlogABC2026/WineCatalogABC2026)**

Part 1 showed that 58% of the bottles sell at 20-30 ILS and only 4% at 30-40 ILS. The next question from the
sales floor is practical: *which products matter most, and what exactly should a rep offer one step up?*

**Outcome:** I recommended three products at 30-40 ILS, one for each of the three largest categories: dry white,
dry red and dry sparkling white. The manager approved all three for a pilot.

| Category | Share of 20-30 ILS bottles | Customers who have not bought this category at 30-40 ILS |
|---|---:|---:|
| Dry white | 24.6% | 73% |
| Dry red | 20.9% | 57% |
| Dry sparkling white | 18.2% | 96% |

The last column shows how many customers can be approached. It does not prove demand.

### 1. A quarter of the catalog brings 80% of the bottles

![Pareto](charts/5_pareto.png)

| Class | Products | % of products | % of bottles | % of revenue |
|---|---:|---:|---:|---:|
| A | 75 | 23.6% | 80.2% | 76.0% |
| B | 74 | 23.3% | 14.8% | 15.9% |
| C | 169 | 53.1% | 4.9% | 8.0% |

- **Rule:** a product is A if the cumulative share *before* it is below 80%, B if below 95%, otherwise C. These are the common cut-offs, and I did not tune them.
- **C is not a delete list.** 31 of the 43 products at 30-40 ILS and 53 of the 56 at 60+ ILS are in C. Cutting C would remove most of the price ladder that the reps need.
- **Bottles or revenue?** Ranked by revenue, 38 products change class and 34 of them move up. Expensive wines look weak when we only count bottles.

### 2. White and sparkling lead, also at the same price

The export has no column for color or sweetness, so I extracted them from the Hebrew product names with regex.

| | % of A products | % of C products |
|---|---:|---:|
| White | 52% | 26% |
| Red | 31% | 50% |
| Sparkling (any color) | 16% | 8% |

To check that this is not only a price effect, I compared products inside one price band:

![Best sellers by color](charts/6_best_sellers_by_color.png)

This shows what sells, not why. Reps may simply offer white wine more often.

**How the extraction works** (invented names, see [extract_features_demo.py](scripts/extract_features_demo.py)):

| Product name (translated) | Color | Sweetness | Sparkling | Why |
|---|---|---|---|---|
| Demo Winery white dry | white | dry | no | Written in the name |
| Demo Winery red semi-dry | red | semi-dry | no | "Semi" is checked before "dry" |
| Demo Winery rosé semi-sweet | rosé | semi-sweet | no | Written in the name |
| Example Vineyard Chardonnay dry | white | dry | no | Grape with one color |
| Example Vineyard Cabernet Sauvignon | red | unknown | no | Sweetness is not in the name |
| Example Vineyard Cabernet Sauvignon rosé dry | rosé | dry | no | A written color wins over the grape |
| Test Bubbles Prosecco white brut | white | dry | yes | Brut means dry |
| Test Bubbles rosé sparkling semi-d | rosé | semi-dry | yes | The system cuts long names |
| Demo Winery red barrel aged dr | red | dry | no | The system cuts long names |
| Demo Winery house series | unknown | unknown | no | No guessing |

- **Accuracy:** I checked a random sample of 50 names by hand, and all 50 were correct.
- **Coverage:** color was found for 94% of the products (98% of the bottles), sweetness for 72% (78%).

### 3. The upgrade map

![Upgrade map](charts/7_upgrade_map.png)

For every wine type sold at 20-30 ILS, the map looks for a product of the same type at 30-40 ILS that is still being
sold, has real volume, and earns more per bottle ([12_upgrade_map.sql](sql/12_upgrade_map.sql)).

- **75% of the 20-30 ILS bottles have a step up.**
- **The other 25% do not.** All of them are semi-dry, semi-sweet or sweet types, so there is nothing to offer those customers at 30-40 ILS today.

### Limitations of Part 2

- If the name gives no sweetness, the wine is counted as dry in the map. Such a wine is never recommended unless its sweetness was checked separately.
- The map uses a later, customer-level export of 2026 sales, which is not public. The SQL is here for reading, and its result is in [output/upgrade_map.csv](output/upgrade_map.csv).
- One year of data. The analysis does not explain why 40-50 ILS sells more bottles than 30-40 ILS.
- The pilot result is not part of this project.
- Part 1 assumes the same ~30% margin in every price band. I am still checking that assumption with the manager, so Part 2 does not publish any profit figure.

## Repository

```
data/       sales_2026_anonymized.csv   (input)
            product_features.csv        (Part 2: color, sweetness, sparkling per product code)
sql/        01_clean.sql ... 05_brand_a_by_band.sql          (Part 1)
            06_abc_class.sql ... 11_color_same_price.sql     (Part 2)
            12_upgrade_map.sql                               (Part 2, for reading only)
scripts/    load_to_sqlite.py · run_analysis.py · make_charts.py · margin_scenario.py      (Part 1)
            run_abc.py · make_charts_abc.py · extract_features_demo.py                     (Part 2)
output/     query results (CSV)
charts/     PNG charts
tableau/    wine_sales_2026_clean.csv   (product-level data for both dashboards)
            upgrade_map_public.csv      (Part 2 dashboard)
            wine_sales_2026_dashboard.twbx (Part 1 workbook - opens in the free Tableau Public)
```

## How to run

```bash
pip install -r requirements.txt

# Part 1
python scripts/load_to_sqlite.py
python scripts/run_analysis.py
python scripts/make_charts.py
python scripts/margin_scenario.py 30 5   # margin %, % of 20-30 bottles that move up

# Part 2
python scripts/run_abc.py
python scripts/make_charts_abc.py
python scripts/extract_features_demo.py
```

**Interactive dashboard:** [Wine Sales 2026 on Tableau Public](https://public.tableau.com/views/WineSales2026WheretheProfitIs/WineSales2026)

| | |
|---|---|
| ![Price bands](charts/1_price_bands.png) | ![Brands](charts/2_brands.png) |
