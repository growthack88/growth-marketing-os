# Examples — analytics-measurement

All input files are **DEMO DATA — fictional, for learning** (each says so in its first line). Every output below was produced by `scripts/measure.py` from these files; re-run the commands to reproduce them.

| Input | Command (run from `skills/analytics-measurement/`) | Output |
|---|---|---|
| [ga4_purchases.csv](ga4_purchases.csv) | `python3 scripts/measure.py purchases --file examples/ga4_purchases.csv --currency EGP --tz +2` | [outputs/purchases.txt](outputs/purchases.txt) |
| [store_orders.csv](store_orders.csv) + ga4_purchases.csv + [platform_totals.csv](platform_totals.csv) | `python3 scripts/measure.py reconcile --store examples/store_orders.csv --analytics examples/ga4_purchases.csv --platform examples/platform_totals.csv` | [outputs/reconcile.txt](outputs/reconcile.txt) |
| two period totals (inline) | `python3 scripts/measure.py decompose --a "sessions=28000,orders=560,order_value=364000,delivered_value=273000" --b "sessions=28280,orders=540,order_value=340200,delivered_value=221130"` | [outputs/decompose.txt](outputs/decompose.txt) |
| [cohort_orders.csv](cohort_orders.csv) | `python3 scripts/measure.py cohort --file examples/cohort_orders.csv` | [outputs/cohort.txt](outputs/cohort.txt) |
| [weekly_metrics.csv](weekly_metrics.csv) | `python3 scripts/measure.py weekly --file examples/weekly_metrics.csv --out examples/outputs/weekly_report.md` | [outputs/weekly_report.md](outputs/weekly_report.md) |

## The planted issues in `ga4_purchases.csv`

- **The one known duplicate:** `ORD-1004` is sent twice (16:22:33 and 16:23:41 UTC on 1 Oct, thank-you page reloaded), **value 1,250.00 EGP**. Impact: inflated count +1, inflated revenue +1,250.00 (11.15% of the 11,210.00 reported). `tests/test_measure.py` checks this exact value.
- One row with no `transaction_id` (610.00) — can't be de-duplicated or joined.
- `ORD-1010` sent as 39.00 **USD** while the store charged 1,870 EGP.
- The GA4 property is in UTC, the business in Cairo (UTC+2): `ORD-1006` (560.00) and `ORD-1012` (530.00) land on the previous day in the export.
- `TEST-0001` (1.00) is a test order that exists only in analytics; `ORD-1008`, `ORD-1009`, `ORD-1014` exist only in the store.
