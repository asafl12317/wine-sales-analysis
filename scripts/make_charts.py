"""Charts for the README and the deck: three pies (requested by the business owner)
and one bar chart that puts bottles and revenue side by side.

Usage: python scripts/make_charts.py      (run after run_analysis.py)
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "charts"
OUT.mkdir(exist_ok=True)
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]  # fixed order
GRAY, TXT, TXT2 = "#9c9c9c", "#191919", "#666666"
SOURCE = "Source: 2026 sales export, anonymized and cleaned. Band = product's net average price (ILS)."
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})


def read(name):
    with open(ROOT / "output" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def strip(label):
    return label.split(". ", 1)[1]


def pie(labels, values, pcts, colors, title, fname):
    fig, ax = plt.subplots(figsize=(11, 6.8), dpi=150)
    wedges, _ = ax.pie(values, colors=colors, startangle=90, counterclock=False,
                       wedgeprops=dict(edgecolor="white", linewidth=2))
    items = []
    for w, lab, pct in zip(wedges, labels, pcts):
        a = np.deg2rad((w.theta1 + w.theta2) / 2)
        items.append([np.cos(a), np.sin(a), 1.2 * np.sin(a), f"{lab}  {pct:.0f}%"])
    for right in (True, False):  # spread labels so they never overlap
        grp = sorted([i for i in items if (i[0] >= 0) == right], key=lambda i: -i[2])
        for a, b in zip(grp, grp[1:]):
            b[2] = min(b[2], a[2] - 0.15)
    for x, y, ly, txt in items:
        ax.annotate(txt, xy=(0.98 * x, 0.98 * y), xytext=(1.3 if x >= 0 else -1.3, ly),
                    ha="left" if x >= 0 else "right", va="center", fontsize=12, color=TXT,
                    arrowprops=dict(arrowstyle="-", color=TXT2, lw=0.8))
    ax.set_aspect("equal")
    ax.set_xlim(-2.4, 2.4)
    fig.text(0.5, 0.94, title, ha="center", fontsize=16, weight="bold", color=TXT)
    fig.text(0.5, 0.03, SOURCE, ha="center", fontsize=9, color=TXT2)
    fig.savefig(OUT / fname, bbox_inches="tight")
    plt.close(fig)


bands = read("02_price_bands.csv")
p = [float(r["pct_bottles"]) for r in bands]
pie([strip(r["price_band"]) + " ILS" for r in bands], [int(r["bottles"]) for r in bands], p, CAT[:6],
    f"{round(max(p))}% of bottles sell in the 20-30 ILS band", "1_price_bands.png")

brands = read("03_brands.csv")
pie([b["brand_group"] + (" (25 brands)" if b["brand_group"] == "Others" else "") for b in brands],
    [int(b["bottles"]) for b in brands], [float(b["pct_bottles"]) for b in brands],
    [CAT[i] if b["brand_group"] != "Others" else GRAY for i, b in enumerate(brands)],
    f"Brand A alone is {round(float(brands[0]['pct_bottles']))}% of bottles", "2_brands.png")

split = read("04_under_over_40.csv")
pie(["Under 40 ILS", "40+ ILS"], [int(r["bottles"]) for r in split],
    [float(r["pct_bottles"]) for r in split], CAT[:2],
    f"{round(float(split[1]['pct_bottles']))}% of bottles bring {round(float(split[1]['pct_revenue']))}% of revenue",
    "3_under_over_40.png")

# Bar: share of bottles vs share of revenue per band
fig, ax = plt.subplots(figsize=(11, 5.8), dpi=150)
x = np.arange(len(bands))
w = 0.38
b1 = ax.bar(x - w / 2 - 0.01, [float(r["pct_bottles"]) for r in bands], w, color=CAT[0], label="% of bottles")
b2 = ax.bar(x + w / 2 + 0.01, [float(r["pct_revenue"]) for r in bands], w, color=CAT[1], label="% of revenue")
for bars in (b1, b2):
    ax.bar_label(bars, fmt="%.0f%%", padding=3, fontsize=10, color=TXT)
ax.set_xticks(x, [strip(r["price_band"]) for r in bands])
ax.set_xlabel("Price band (ILS, net average price)", color=TXT2)
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.legend(frameon=False, loc="upper right")
ax.set_title("Above 30 ILS, every band earns a bigger share of revenue than of bottles",
             fontsize=14, weight="bold", color=TXT, pad=16)
fig.text(0.5, -0.02, SOURCE, ha="center", fontsize=9, color=TXT2)
fig.savefig(OUT / "4_bottles_vs_revenue.png", bbox_inches="tight")
plt.close(fig)
print("Saved", sorted(f.name for f in OUT.glob("*.png")))
