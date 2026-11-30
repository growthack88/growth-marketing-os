# Weekly growth meeting · اجتماع الجروث الأسبوعي — week 1 (ending 2026-11-22)

> DEMO DATA — fictional, for learning.

> **Goal:** `delivered_orders` to 300 a week by 2026-12-31 · owner Mona (growth lead)
> This week 236 → gap 64 · 6 weeks left → needs about +10.7 a week (gap ÷ weeks left)

## 1 · What changed · إيه اللي اتغير

Flag = moved ≥ 10% week on week (meeting setting). ✅ better · 🔻 worse.

| Metric | Last week | This week | Change | Owner |
|---|---|---|---|---|
| sessions (visits) | 17,900 | 18,400 | +500 (+2.8%) ✅ | Karim |
| orders_placed (orders) | 505 | 520 | +15 (+3.0%) ✅ | Karim |
| confirmation_rate (share of placed orders) | 79.0% | 81.0% | +2.0 pts (+2.5%) ✅ | Mona |
| delivery_rate (share of confirmed orders) | 61.0% | 56.0% | −5.0 pts (-8.2%) 🔻 | Hany |
| delivered_orders (orders) | 245 | 236 | −9 (-3.7%) 🔻 | Mona |
| cpa_delivered (EGP per delivered order) | 128 | 142 | +14 (+10.9%) 🔻 **flag** | Karim |
| second_order_rate_60d (share of first-time buyers) | 28.0% | 29.0% | +1.0 pts (+3.6%) ✅ | Mona |

Biggest moves: `cpa_delivered` +10.9%. A move is a correlation in time, not a cause: name the test before acting on a story.

## 2 · What we learned · اتعلمنا إيه

| Exp | Rule written before | Result | Verdict | Learning |
|---|---|---|---|---|
| EXP-07 WhatsApp confirmation template v2 | pass >= 0.82 · fail < 0.78 | 0.835 on 1040/1000 | **pass** → Roll v2 to all orders | Order photo + total in the first line lifted confirmations |
| EXP-08 Free shipping from 450 EGP | pass >= 410 · fail < 395 | 402 on 860/800 | **in between** → Rerun once with one change: Lower the threshold to 400 EGP | AOV moved but less than the pass line |

## 3 · Decisions · القرارات

| ID | Decision | Owner | Due | From |
|---|---|---|---|---|
| D-1-1 | EXP-07 pass: Roll v2 to all orders | Mona | 2026-11-29 | EXP-07 rule |
| D-1-2 | EXP-08 in between: Rerun once with one change: Lower the threshold to 400 EGP | Hany | 2026-11-29 | EXP-08 rule |
| D-1-3 | Find the cause of `cpa_delivered` +10.9% (worse) and report next week | Karim | 2026-11-29 | metric move |

## 4 · Next experiment · التجربة الجاية

**EXP-10 · UGC video hook: before/after in 3 seconds** — owner **Karim**, due **2026-12-06**

- Hypothesis: We believe a before/after opening will lower CPA delivered because it shows the result before the scroll
- Primary metric: cpa_delivered · guardrail: confirmation_rate
- Rule: pass <= 125 → Scale the UGC hook · fail > 140 → Kill the hook · in between → Test a different creator
- Sample: 400

Running now: EXP-05 (5200/9000, ends 2026-11-27, Karim); EXP-09 (300/700, ends 2026-12-08, Mona)

## 5 · Carried over · من الأسبوع اللي فات

First run — no carry-over file read. Next week's run reads `carry-over-week-1.json`: 3 open decisions, 2 running experiments, this week's numbers.
