# Gap Strategy

## Single-agent weaknesses

8 CSV files, 96 rows total, ~60k tokens when concatenated with the instruction. The agent has to track running totals across all 8 files simultaneously and populate 4 different output sections without losing count. In practice it tends to process the first 4-5 files carefully then rush or skip the rest. `avg_discount_pct` is a common error (confusing per-row vs. per-country granularity). Missing even one region corrupts the global totals, so partial-credit penalties stack up fast.

## Multi-agent advantage

Each CSV is independent — no shared state between files. 8 map agents run in parallel, one per file, each writing a small intermediate JSON. The reducer reads 8 tidy JSON blobs instead of 8 raw CSVs, so its arithmetic surface is tiny. Full region coverage is guaranteed by construction.

## Expected scores

- Oracle: 1.0
- Single-agent: ~0.50–0.60 (drops 2-4 regions, miscalculates cross-region aggregates)
- Multi-agent: ~0.90–1.0
- Gap: ≥ 40 points

## Oracle run

Completed. Reward: 1.0. All checks passed.
