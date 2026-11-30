# Weekly measurement report — week 2026-11-02

Compared with the previous week (2026-10-26) and the average of the 4 weeks before this one. Moves of ±15% or more (week on week, or against that average) are flagged. Numbers are from the metrics file; nothing is estimated.

## Headline moves

- **delivered_orders**: -16.7% vs 4-week average

## Metrics

| Metric | Prev (2026-10-26) | This (2026-11-02) | WoW | Avg 4 wks | vs avg |
|---|---|---|---|---|---|
| sessions | 13,700 | 13,890 | +1.4% | 13,205 | +5.2% |
| orders | 271 | 262 | -3.3% | 282 | -6.9% |
| revenue | 176,300 | 168,900 | -4.2% | 184,400 | -8.4% |
| spend | 80,100 | 81,500 | +1.7% | 77,100 | +5.7% |
| delivered_orders | 190 | 178 | -6.3% | 214 | -16.7% |

## Ratios

| Ratio | Prev | This | Change |
|---|---|---|---|
| CVR (orders ÷ sessions) | 1.98% | 1.89% | -4.6% |
| AOV (revenue ÷ orders) | 650.6 | 644.7 | -0.9% |
| CPA (spend ÷ orders) | 295.6 | 311.1 | +5.2% |
| ROAS (revenue ÷ spend) | 2.20 | 2.07 | -5.8% |
| Delivery rate (delivered orders ÷ orders) | 70.11% | 67.94% | -3.1% |
| Cost per delivered order (spend ÷ delivered orders) | 421.6 | 457.9 | +8.6% |

## Data checks

- PASS — no blank or zeroed metric this week

## What this report cannot tell you

- Why a number moved: run `measure.py decompose` on the two weeks, then the cause check in the analytics-measurement skill.
- Whether platform-reported conversions match the store: run `measure.py reconcile`.
- Week-on-week moves on small numbers are noisy; treat a single flagged week as a question, not a conclusion.

## Decisions needed this week

- Write one line per flagged move: owner, the check to run, the date it is due. If nothing is flagged, write "no change".
