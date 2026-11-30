# `weekly` — one-page weekly measurement report

Run `python3 scripts/measure.py weekly --file metrics.csv --out weekly.md [--flag 0.15]`.

## Input

One row per week, first column `week` (Monday date), then one numeric column per metric. Recognised names add ratios automatically: `sessions`, `orders`, `revenue`, `spend`, `delivered_orders` → CVR, AOV, CPA, ROAS, delivery rate, cost per delivered order. Any other numeric column is reported as is.

## What the page contains

1. **Headline moves** — metrics and ratios that moved ±15% (default) week on week or against the previous 4-week average.
2. **Metrics table** — previous week, this week, week-on-week change, 4-week average, change vs average.
3. **Ratios** — with the formula in the label.
4. **Data checks** — blanks, metrics that fell to 0 (treat as a tracking break until proven otherwise).
5. **What this report cannot tell you** — why things moved (→ `decompose`), whether platform matches store (→ `reconcile`).
6. **Decisions needed** — one line per flagged move: owner, check, due date.

## Rules

- Same definitions every week; if a definition changes, write the change and its date at the top for the next 8 weeks.
- No targets or "good/bad" labels unless the user gave a target or asks for a sourced benchmark ([benchmark-analyst](../../benchmark-analyst/SKILL.md)).
- One flagged week is a question; two in a row is a pattern worth a `decompose` run.

Worked example: [examples/weekly_metrics.csv](../examples/weekly_metrics.csv) → [examples/outputs/weekly_report.md](../examples/outputs/weekly_report.md) (DEMO DATA).
