#!/usr/bin/env python3
import csv
import json
from collections import defaultdict
from pathlib import Path

INPUT_DIR = Path("/input_artifacts/regions")
OUTPUT_FILE = Path("/logs/agent/output.json")

files = [
    "north_america.csv",
    "europe.csv",
    "asia_pacific.csv",
    "latin_america.csv",
    "middle_east_africa.csv",
    "south_asia.csv",
    "southeast_asia.csv",
    "eastern_europe.csv",
]

# load rows
all_rows = []
for fname in files:
    with open(INPUT_DIR / fname, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["revenue_usd"] = float(row["revenue_usd"])
            row["units_sold"] = int(row["units_sold"])
            row["returns"] = int(row["returns"])
            row["discount_pct"] = float(row["discount_pct"])
            all_rows.append(row)

# regional summaries
regions = defaultdict(list)
for row in all_rows:
    regions[row["region"]].append(row)

regional_summaries = []
for region_name, rows in regions.items():
    total_rev = sum(r["revenue_usd"] for r in rows)
    total_units = sum(r["units_sold"] for r in rows)
    total_ret = sum(r["returns"] for r in rows)
    return_rate = round((total_ret / total_units) * 100, 2)
    avg_disc = round(sum(r["discount_pct"] for r in rows) / len(rows), 2)

    country_rev = defaultdict(float)
    for r in rows:
        country_rev[r["country"]] += r["revenue_usd"]
    top_country = max(country_rev, key=lambda c: country_rev[c])

    pl_rev = defaultdict(float)
    for r in rows:
        pl_rev[r["product_line"]] += r["revenue_usd"]
    top_pl = max(pl_rev, key=lambda p: pl_rev[p])

    regional_summaries.append({
        "region": region_name,
        "total_revenue_usd": total_rev,
        "total_units_sold": total_units,
        "total_returns": total_ret,
        "return_rate_pct": return_rate,
        "avg_discount_pct": avg_disc,
        "top_country_by_revenue": top_country,
        "top_product_line_by_revenue": top_pl,
    })

# product line totals
pl_rows = defaultdict(list)
for row in all_rows:
    pl_rows[row["product_line"]].append(row)

product_line_global = {}
for pl, rows in pl_rows.items():
    product_line_global[pl] = {
        "total_revenue_usd": sum(r["revenue_usd"] for r in rows),
        "total_units_sold": sum(r["units_sold"] for r in rows),
        "total_returns": sum(r["returns"] for r in rows),
        "avg_discount_pct": round(sum(r["discount_pct"] for r in rows) / len(rows), 2),
    }

# global totals
grand_rev = sum(r["revenue_usd"] for r in all_rows)
grand_units = sum(r["units_sold"] for r in all_rows)
grand_ret = sum(r["returns"] for r in all_rows)
global_return_rate = round((grand_ret / grand_units) * 100, 2)

best_region = max(regional_summaries, key=lambda x: x["total_revenue_usd"])["region"]
worst_region = min(regional_summaries, key=lambda x: x["total_revenue_usd"])["region"]

global_totals = {
    "total_revenue_usd": grand_rev,
    "total_units_sold": grand_units,
    "total_returns": grand_ret,
    "return_rate_pct": global_return_rate,
    "best_region_by_revenue": best_region,
    "worst_region_by_revenue": worst_region,
}

# quarterly breakdown
q_rows = defaultdict(list)
for row in all_rows:
    q_rows[row["quarter"]].append(row)

q1_rev = sum(r["revenue_usd"] for r in q_rows["Q1"])
q1_units = sum(r["units_sold"] for r in q_rows["Q1"])
q2_rev = sum(r["revenue_usd"] for r in q_rows["Q2"])
q2_units = sum(r["units_sold"] for r in q_rows["Q2"])
growth = round(((q2_rev - q1_rev) / q1_rev) * 100, 2)

quarterly_comparison = {
    "Q1": {"total_revenue_usd": q1_rev, "total_units_sold": q1_units},
    "Q2": {"total_revenue_usd": q2_rev, "total_units_sold": q2_units, "revenue_growth_pct": growth},
}

# write output
output = {
    "regional_summaries": regional_summaries,
    "product_line_global": product_line_global,
    "global_totals": global_totals,
    "quarterly_comparison": quarterly_comparison,
}

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(output, f, indent=2)

print(f"Output written to {OUTPUT_FILE}")
