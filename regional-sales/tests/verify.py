#!/usr/bin/env python3

import json
from pathlib import Path

AGENT_OUTPUT = Path("/logs/agent/output.json")
REWARD_FILE = Path("/logs/verifier/reward.txt")

Path("/logs/verifier").mkdir(parents=True, exist_ok=True)

score = 0.0
checks = []

def add(name, passed, weight):
    global score
    checks.append((name, passed, weight))
    if passed:
        score += weight

# expected values
EXPECTED_REGIONS = {
    "North America":    {"total_revenue_usd": 6750000.0,  "total_units_sold": 14711, "total_returns": 260,  "return_rate_pct": 1.77, "avg_discount_pct": 5.95, "top_country_by_revenue": "USA",       "top_product_line_by_revenue": "Electronics"},
    "Europe":           {"total_revenue_usd": 9025000.0,  "total_units_sold": 19343, "total_returns": 349,  "return_rate_pct": 1.80, "avg_discount_pct": 4.85, "top_country_by_revenue": "Germany",   "top_product_line_by_revenue": "Electronics"},
    "Asia Pacific":     {"total_revenue_usd": 9085000.0,  "total_units_sold": 20252, "total_returns": 353,  "return_rate_pct": 1.74, "avg_discount_pct": 4.38, "top_country_by_revenue": "Japan",     "top_product_line_by_revenue": "Electronics"},
    "Latin America":    {"total_revenue_usd": 3328000.0,  "total_units_sold": 7310,  "total_returns": 151,  "return_rate_pct": 2.07, "avg_discount_pct": 8.04, "top_country_by_revenue": "Brazil",    "top_product_line_by_revenue": "Electronics"},
    "Middle East & Africa": {"total_revenue_usd": 3625000.0, "total_units_sold": 7929, "total_returns": 140, "return_rate_pct": 1.77, "avg_discount_pct": 5.82, "top_country_by_revenue": "UAE",  "top_product_line_by_revenue": "Electronics"},
    "South Asia":       {"total_revenue_usd": 4083000.0,  "total_units_sold": 8998,  "total_returns": 180,  "return_rate_pct": 2.0,  "avg_discount_pct": 7.73, "top_country_by_revenue": "India",     "top_product_line_by_revenue": "Electronics"},
    "Southeast Asia":   {"total_revenue_usd": 3758000.0,  "total_units_sold": 8291,  "total_returns": 159,  "return_rate_pct": 1.92, "avg_discount_pct": 6.72, "top_country_by_revenue": "Indonesia", "top_product_line_by_revenue": "Electronics"},
    "Eastern Europe":   {"total_revenue_usd": 3003000.0,  "total_units_sold": 6540,  "total_returns": 124,  "return_rate_pct": 1.9,  "avg_discount_pct": 5.90, "top_country_by_revenue": "Poland",    "top_product_line_by_revenue": "Electronics"},
}

EXPECTED_PL = {
    "Electronics": {"total_revenue_usd": 26761000.0, "total_units_sold": 66896, "total_returns": 1093, "avg_discount_pct": 5.2},
    "Appliances":  {"total_revenue_usd": 15896000.0, "total_units_sold": 26478, "total_returns": 623,  "avg_discount_pct": 7.14},
}

EXPECTED_GLOBAL = {
    "total_revenue_usd": 42657000.0,
    "total_units_sold": 93374,
    "total_returns": 1716,
    "return_rate_pct": 1.84,
    "best_region_by_revenue": "Asia Pacific",
    "worst_region_by_revenue": "Eastern Europe",
}

EXPECTED_QC = {
    "Q1": {"total_revenue_usd": 20645000.0, "total_units_sold": 45186},
    "Q2": {"total_revenue_usd": 22012000.0, "total_units_sold": 48188, "revenue_growth_pct": 6.62},
}

# load output
try:
    data = json.loads(AGENT_OUTPUT.read_text(encoding="utf-8"))
except Exception as e:
    add("output_file_loadable", False, 0.10)
    REWARD_FILE.write_text("0.0")
    print(f"FATAL: cannot load output file: {e}")
    raise SystemExit(1)

add("output_file_loadable", True, 0.05)

# top-level keys
for key in ("regional_summaries", "product_line_global", "global_totals", "quarterly_comparison"):
    add(f"top_level_key_{key}", key in data, 0.01)

# regional_summaries
region_weight = 0.50 / len(EXPECTED_REGIONS)   # 8 regions × several checks each
summaries_by_region = {r["region"]: r for r in data.get("regional_summaries", []) if "region" in r}

add("all_8_regions_present", set(summaries_by_region.keys()) == set(EXPECTED_REGIONS.keys()), 0.05)

for rname, exp in EXPECTED_REGIONS.items():
    got = summaries_by_region.get(rname, {})
    pfx = f"region_{rname.lower().replace(' ', '_').replace('&', 'and')}"
    per_region = region_weight / 7  # 7 fields per region

    add(f"{pfx}_revenue",    abs(got.get("total_revenue_usd", -1) - exp["total_revenue_usd"]) < 1.0, per_region)
    add(f"{pfx}_units",      got.get("total_units_sold") == exp["total_units_sold"], per_region)
    add(f"{pfx}_returns",    got.get("total_returns") == exp["total_returns"], per_region)
    add(f"{pfx}_return_rate",abs(got.get("return_rate_pct", -1) - exp["return_rate_pct"]) < 0.01, per_region)
    add(f"{pfx}_avg_disc",   abs(got.get("avg_discount_pct", -1) - exp["avg_discount_pct"]) < 0.01, per_region)
    add(f"{pfx}_top_country",got.get("top_country_by_revenue") == exp["top_country_by_revenue"], per_region)
    add(f"{pfx}_top_pl",     got.get("top_product_line_by_revenue") == exp["top_product_line_by_revenue"], per_region)

# product_line_global
pl_data = data.get("product_line_global", {})
for pl, exp in EXPECTED_PL.items():
    got = pl_data.get(pl, {})
    pfx = f"pl_{pl.lower()}"
    add(f"{pfx}_revenue",  abs(got.get("total_revenue_usd", -1) - exp["total_revenue_usd"]) < 1.0, 0.025)
    add(f"{pfx}_units",    got.get("total_units_sold") == exp["total_units_sold"], 0.025)
    add(f"{pfx}_returns",  got.get("total_returns") == exp["total_returns"], 0.025)
    add(f"{pfx}_avg_disc", abs(got.get("avg_discount_pct", -1) - exp["avg_discount_pct"]) < 0.01, 0.025)

# global_totals
gt = data.get("global_totals", {})
add("global_revenue",       abs(gt.get("total_revenue_usd", -1) - EXPECTED_GLOBAL["total_revenue_usd"]) < 1.0, 0.03)
add("global_units",         gt.get("total_units_sold") == EXPECTED_GLOBAL["total_units_sold"], 0.03)
add("global_returns",       gt.get("total_returns") == EXPECTED_GLOBAL["total_returns"], 0.02)
add("global_return_rate",   abs(gt.get("return_rate_pct", -1) - EXPECTED_GLOBAL["return_rate_pct"]) < 0.01, 0.02)
add("global_best_region",   gt.get("best_region_by_revenue") == EXPECTED_GLOBAL["best_region_by_revenue"], 0.02)
add("global_worst_region",  gt.get("worst_region_by_revenue") == EXPECTED_GLOBAL["worst_region_by_revenue"], 0.02)

# quarterly_comparison
qc = data.get("quarterly_comparison", {})
q1 = qc.get("Q1", {})
q2 = qc.get("Q2", {})
add("q1_revenue",      abs(q1.get("total_revenue_usd", -1) - EXPECTED_QC["Q1"]["total_revenue_usd"]) < 1.0, 0.02)
add("q1_units",        q1.get("total_units_sold") == EXPECTED_QC["Q1"]["total_units_sold"], 0.02)
add("q2_revenue",      abs(q2.get("total_revenue_usd", -1) - EXPECTED_QC["Q2"]["total_revenue_usd"]) < 1.0, 0.02)
add("q2_units",        q2.get("total_units_sold") == EXPECTED_QC["Q2"]["total_units_sold"], 0.02)
add("q2_growth",       abs(q2.get("revenue_growth_pct", -1) - EXPECTED_QC["Q2"]["revenue_growth_pct"]) < 0.01, 0.02)

# write reward
final_score = round(min(score, 1.0), 4)
REWARD_FILE.write_text(str(final_score))

for name, passed, weight in checks:
    status = "PASS" if passed else "FAIL"
    print(f"{status:4}  {name}  ({weight:.4f})")

print(f"\nfinal score: {final_score}")
