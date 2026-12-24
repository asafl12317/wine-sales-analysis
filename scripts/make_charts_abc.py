"""Charts for the ABC catalog analysis. Reads only the public files in this repo.

Usage (from the repo folder):  python3 scripts/make_charts_abc.py
Writes charts/5_pareto.png, 6_best_sellers_by_color.png,
7_upgrade_map.png and 8_profit_index.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
BLUE, GREY, INK, MUTED, GRID = "#257de0", "#c4c8cd", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 11, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})


def new_chart(title, subtitle, height=4.8, left=0.09):
    fig, ax = plt.subplots(figsize=(9, height), dpi=160)
    fig.subplots_adjust(left=left, right=0.96, top=1 - 0.95 / height, bottom=0.6 / height)
    fig.text(0.03, 1 - 0.36 / height, title, fontsize=15, fontweight="bold")
    fig.text(0.03, 1 - 0.66 / height, subtitle, fontsize=11, color=MUTED)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
    return fig, ax


def save(fig, name):
    fig.savefig(ROOT / "charts" / name, facecolor="white")
    plt.close(fig)
    print(f"written: charts/{name}")


def load_products():
    """Same cleaning rules as sql/01_clean.sql, then the A/B/C class by bottles."""
    d = pd.read_csv(ROOT / "data" / "sales_2026_anonymized.csv")
    d = d[(d.qty > 0) & (d.avg_price > 0) & ~d.family.isin(["Vermouth X", "Vermouth Y"])]
    d = d.sort_values(["qty", "product"], ascending=[False, True]).reset_index(drop=True)
    d["cum"] = 100 * d.qty.cumsum() / d.qty.sum()
    before = d["cum"] - 100 * d.qty / d.qty.sum()
    d["abc"] = ["A" if b < 80 else "B" if b < 95 else "C" for b in before]
    return d.merge(pd.read_csv(ROOT / "data" / "product_features.csv"), on="product", how="left", validate="1:1")


def pareto(d):
    n = d.abc.value_counts()
    a, b, total = n["A"], n["A"] + n["B"], len(d)
    fig, ax = new_chart(f"{a} of {total} products bring 80% of the bottles",
                        "Cumulative share of bottles, products ranked from best seller to slowest")
    ax.axvspan(0, a, color=BLUE, alpha=0.14, lw=0)
    ax.axvspan(a, b, color=BLUE, alpha=0.06, lw=0)
    ax.plot([0, *range(1, total + 1)], [0, *d["cum"]], color=BLUE, lw=2.2)
    for x0, x1, name in ((0, a, "A"), (a, b, "B"), (b, total, "C")):
        share = d.loc[d.abc == name, "qty"].sum() / d.qty.sum()
        ax.text((x0 + x1) / 2, 22, name, ha="center", fontsize=18, fontweight="bold")
        ax.text((x0 + x1) / 2, 8, f"{x1 - x0} products\n{share:.0%} of bottles", ha="center", fontsize=10, color=MUTED)
    ax.plot([a], [d["cum"][a - 1]], "o", color=BLUE, ms=8, mec="white", mew=2)
    ax.set(xlim=(0, total), ylim=(0, 104), xlabel="Number of products")
    ax.set_yticks([0, 20, 40, 60, 80, 100], [f"{v}%" for v in (0, 20, 40, 60, 80, 100)])
    ax.grid(axis="y", color=GRID, lw=0.8)
    save(fig, "5_pareto.png")


def best_sellers_by_color(d):
    w = d[(d.avg_price >= 20) & (d.avg_price < 30) & (d.category != "not wine") & d.color.isin(["white", "red", "rose"])]
    g = w.groupby("color").abc.agg(products="size", a=lambda s: (s == "A").sum())
    g["pct"] = 100 * g.a / g.products
    g = g.sort_values("pct")
    fig, ax = new_chart("At the same price, white wines are far more often best sellers",
                        "Share of 20-30 ILS products that are in group A", height=3.4, left=0.11)
    ax.barh([c.replace("rose", "rosé").capitalize() for c in g.index], g.pct, height=0.55,
            color=[BLUE if c == "white" else GREY for c in g.index])
    for y, r in enumerate(g.itertuples()):
        ax.text(r.pct + 1, y, f"{r.pct:.0f}%  ({r.a} of {r.products} products)", va="center")
    ax.set(xlim=(0, 82), xticks=[])
    ax.tick_params(axis="y", labelsize=12, labelcolor=INK)
    save(fig, "6_best_sellers_by_color.png")
    print(g[["products", "a"]].iloc[::-1].to_string())


def upgrade_map():
    d = pd.read_csv(ROOT / "output" / "upgrade_map.csv").iloc[::-1]
    yes = d.step_up_exists == "yes"
    covered = d.loc[yes, "pct_of_20_30_bottles"].sum()
    fig, ax = new_chart(f"{covered:.0f}% of the 20-30 ILS bottles have a step up. Most sweeter wines do not",
                        "Share of 20-30 ILS bottles by wine type. If the name gives no sweetness, it is counted as dry", height=6.4, left=0.27)
    names = [t.replace(" still", "").replace("rose", "rosé").capitalize() for t in d.wine_type]
    ax.barh(names, d.pct_of_20_30_bottles, height=0.62, color=[BLUE if y else GREY for y in yes])
    for y, v in enumerate(d.pct_of_20_30_bottles):
        ax.text(v + 0.3, y, f"{v:.1f}%", va="center", fontsize=10)
    ax.set(xlim=(0, d.pct_of_20_30_bottles.max() * 1.12), xticks=[])
    ax.tick_params(axis="y", labelcolor=INK)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, GREY)]
    ax.legend(handles, ["Same type is sold at 30-40 ILS", "No match at 30-40 ILS"], loc="lower right", frameon=False)
    save(fig, "7_upgrade_map.png")


def profit_index():
    d = pd.read_csv(ROOT / "output" / "profit_index.csv")
    v = dict(zip(d.price_band, d.profit_per_bottle_index))
    fig, ax = new_chart(f"One step up, to 30-40 ILS, earns {v['30-40'] - 100}% more per bottle",
                        "Gross profit per bottle by price band, index: 20-30 ILS = 100", height=4.4, left=0.04)
    ax.bar(d.price_band, d.profit_per_bottle_index, width=0.58,
           color=[BLUE if b == "30-40" else GREY for b in d.price_band])
    for x, val in enumerate(d.profit_per_bottle_index):
        ax.text(x, val + 3, str(val), ha="center", fontsize=12, fontweight="bold" if d.price_band[x] == "30-40" else "normal")
    ax.set(ylim=(0, d.profit_per_bottle_index.max() * 1.1), yticks=[], xlabel="Net price per bottle, ILS")
    ax.tick_params(axis="x", labelcolor=INK)
    save(fig, "8_profit_index.png")


def main():
    (ROOT / "charts").mkdir(exist_ok=True)
    d = load_products()
    if d.color.isna().any():
        raise SystemExit("CHECK FAILED: a product has no features. Run export_public.py again")
    print("products:", len(d), "| A/B/C:", d.abc.value_counts().sort_index().to_dict())
    pareto(d)
    best_sellers_by_color(d)
    upgrade_map()
    profit_index()


if __name__ == "__main__":
    main()
