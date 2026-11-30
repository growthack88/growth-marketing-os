# `cohort` — monthly retention table

Run `python3 scripts/measure.py cohort --file orders.csv [--statuses delivered]`. Needs `customer_id` (phone hash, email hash or account id), `date`; `order_id`, `value`, `status` are optional.

## Rule

- Cohort = calendar month of the customer's **first** order in the file.
- M0 = 100% (everyone ordered in their first month).
- Mk = customers of the cohort with at least one order in the k-th calendar month after the first ÷ cohort size.
- Cells after the last month in the file are **empty, not zero** — they are not observable yet.

## Reading it

- Read down a column (same age, different cohorts) to see whether retention is improving.
- Read along a row for how one cohort decays.
- Small cohorts (< ~30 customers) swing by chance; show the size next to every row.
- The first month in the file contains old customers seen for the first time in this file; if history is short, say "first order in this file", not "new customer".

## MENA / COD notes

- Count only delivered orders (`--statuses delivered`) when the question is "who really bought again"; placed-but-refused orders inflate repeat rates.
- One person often uses more than one phone number; a cohort by phone is a lower bound on retention.

Worked example: [examples/cohort_orders.csv](../examples/cohort_orders.csv) → [examples/outputs/cohort.txt](../examples/outputs/cohort.txt) (DEMO DATA).
