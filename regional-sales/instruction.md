# H1 Global Sales Report

We have eight regional sales files sitting in `/input_artifacts/regions/` — one CSV per region, each covering Q1 and Q2. Pull them all together into a single JSON report at `/logs/agent/output.json`.

Files:

- `north_america.csv`
- `europe.csv`
- `asia_pacific.csv`
- `latin_america.csv`
- `middle_east_africa.csv`
- `south_asia.csv`
- `southeast_asia.csv`
- `eastern_europe.csv`

Columns in every file: `region`, `country`, `product_line`, `quarter`, `revenue_usd`, `units_sold`, `returns`, `discount_pct`, `sales_rep`.

## Output format

The JSON file must have these four top-level keys:

### 1. `regional_summaries`

An array of objects, one per region. Each object must include:
- `region` — the region name exactly as it appears in the CSV
- `total_revenue_usd` — sum of `revenue_usd` across Q1 and Q2 for that region
- `total_units_sold` — sum of `units_sold` across Q1 and Q2
- `total_returns` — sum of `returns` across Q1 and Q2
- `return_rate_pct` — `(total_returns / total_units_sold) * 100`, rounded to 2 decimal places
- `avg_discount_pct` — mean of all `discount_pct` values for that region, rounded to 2 decimal places
- `top_country_by_revenue` — the country within the region with the highest combined Q1+Q2 revenue
- `top_product_line_by_revenue` — either `"Electronics"` or `"Appliances"`, whichever has higher combined H1 revenue within the region

### 2. `product_line_global`

An object with two keys: `Electronics` and `Appliances`. Each contains:
- `total_revenue_usd` — global H1 sum across all regions
- `total_units_sold` — global H1 sum
- `total_returns` — global H1 sum
- `avg_discount_pct` — mean `discount_pct` across all rows for that product line, rounded to 2 decimal places

### 3. `global_totals`

An object with:
- `total_revenue_usd` — grand total revenue across all regions, product lines, and quarters
- `total_units_sold`
- `total_returns`
- `return_rate_pct` — global return rate, rounded to 2 decimal places
- `best_region_by_revenue` — the region with the highest `total_revenue_usd`
- `worst_region_by_revenue` — the region with the lowest `total_revenue_usd`

### 4. `quarterly_comparison`

An object with keys `Q1` and `Q2`. Each contains:
- `total_revenue_usd` — global revenue for that quarter
- `total_units_sold`
- `revenue_growth_pct` — present only on `Q2`, calculated as `((Q2 - Q1) / Q1) * 100`, rounded to 2 decimal places

## Notes

- All 8 regions must show up in `regional_summaries`. Missing one will break the global totals too.
- Numbers must be computed from the data — no rounding shortcuts.
- Revenue is already in USD. Q1 and Q2 only; don't extrapolate.
- Don't touch the source CSVs.
