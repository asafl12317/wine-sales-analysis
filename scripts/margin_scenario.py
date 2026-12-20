"""Gross-profit estimate and "upgrade" scenario.

There is no cost data in the export. The business owner estimates a ~30% margin
in every price band, so profit per bottle = 30% of its net price. This is an
ESTIMATE, labelled as such everywhere it is used.

Usage: python scripts/margin_scenario.py [margin_%] [shift_%]
  e.g. python scripts/margin_scenario.py 30 5
shift_% = share of the 20-30 band's bottles that a customer buys one step up instead.
Assumes the customer buys the same number of bottles (no cannibalisation).
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
margin = float(sys.argv[1]) / 100 if len(sys.argv) > 1 else 0.30
shift = float(sys.argv[2]) / 100 if len(sys.argv) > 2 else 0.05

rows = list(csv.DictReader(open(ROOT / "output" / "02_price_bands.csv", encoding="utf-8")))
bands = {r["price_band"][3:]: (int(r["bottles"]), float(r["revenue"])) for r in rows}
price = {b: rev / n for b, (n, rev) in bands.items()}
total_gp = sum(rev for _, rev in bands.values()) * margin

low = [b for b in bands if b in ("Under 20", "20-30", "30-40")]
gp_low = sum(bands[b][1] for b in low) * margin
n_low = sum(bands[b][0] for b in low)
n_all = sum(n for n, _ in bands.values())
print(f"Margin assumption: {margin:.0%} in every band (owner's estimate)")
print(f"Profit per bottle  under 40: {gp_low / n_low:.1f} ILS   40+: {(total_gp - gp_low) / (n_all - n_low):.1f} ILS")
print(f"Under 40 = {n_low / n_all:.0%} of bottles, {gp_low / total_gp:.0%} of gross profit\n")

moved = round(bands["20-30"][0] * shift)
for target in ("30-40", "40-50"):
    extra_per_bottle = (price[target] - price["20-30"]) * margin
    extra = moved * extra_per_bottle
    print(f"{shift:.0%} of 20-30 ({moved:,} bottles) -> {target}: "
          f"+{extra_per_bottle:.2f} ILS/bottle, +{extra:,.0f} ILS/yr ({extra / total_gp:+.1%} gross profit)")
