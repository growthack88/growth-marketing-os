# `decompose` — break a metric change into its drivers

## The identity

```
delivered revenue = sessions × CVR × AOV × delivery rate
CVR           = orders placed ÷ sessions
AOV           = order value ÷ orders placed
delivery rate = delivered value ÷ order value     (value-based, so the product is exact)
```

For SaaS use `trials × trial→paid × ARPA × (1 − refund share)`; for lead-gen `sessions × lead rate × qualified share × close rate × deal value`. Same maths.

## Method

**LMDI-I (default).** contribution_k = L(D_B, D_A) × ln(x_k,B ÷ x_k,A), where L(x, y) = (x − y) ÷ (ln x − ln y) (and L = x when x = y). The contributions add up **exactly** to D_B − D_A, with no "interaction" residual and no dependence on the order of factors. Needs every factor > 0 in both periods.

**Sequential substitution (`--method sequential`, or automatic when a factor is 0).** Replace A's factors by B's one at a time in the order sessions → CVR → AOV → delivery rate; each step's revenue change is that factor's contribution. Also sums exactly, but the split depends on the order — always state the order.

Hand check (selftest case): A = 28,000 × 2.00% × 650 × 75% = 273,000; B = 28,280 × 1.909% × 630 × 65% = 221,130; change −51,870. LMDI: sessions +2,449, CVR −11,401, AOV −7,693, delivery −35,225 (sum −51,870). Output: [examples/outputs/decompose.txt](../examples/outputs/decompose.txt).

## Procedure

1. **QA first** (`measure.py report` does all of this): duplicate order ids, unknown statuses, missing days, tracking gaps (a day whose sessions < 50% of its period median while orders ≥ 50% of median).
2. **Exclude broken days from both the numerator and the denominator** and compare **average days** (`--per-day`, `--exclude`) when the periods end up with different numbers of valid days. Report store totals for all days separately — the orders on gap days are real.
3. **Decompose**, then find which **channel** carries the top factor's change: within-channel change valued at period-B volume (e.g. delivery: order value_B × (rate_B − rate_A)).
4. **Label:** the factor split is *confirmed by data*; the channel concentration is *supported*; the reason (audience, courier, offer) is a *hypothesis* until a check or test confirms it.
5. **Limits:** immature orders in the recent period, last-touch channel ≠ incrementality, small channels are noisy.

## Commands

```bash
python3 scripts/measure.py decompose --a "sessions=…,orders=…,order_value=…,delivered_value=…" --b "…"
python3 scripts/measure.py decompose --orders orders.csv --traffic traffic.csv --period-a 2026-10-01:2026-10-14 --period-b 2026-10-15:2026-10-28 --exclude 2026-10-20,2026-10-21 --per-day
python3 scripts/measure.py report --orders orders.csv --traffic traffic.csv --spend channel_spend.csv --period-a … --period-b … --out report.md
```

Full worked run: [paths/sales-drop](../../../paths/sales-drop/README.md).
