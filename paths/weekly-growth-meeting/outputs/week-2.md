# Weekly growth meeting · اجتماع الجروث الأسبوعي — week 2 (ending 2026-11-29)

> DEMO DATA — fictional, for learning.

> **Goal:** `delivered_orders` to 300 a week by 2026-12-31 · owner Mona (growth lead)
> This week 276 → gap 24 · 5 weeks left → needs about +4.8 a week (gap ÷ weeks left)

## 1 · What changed · إيه اللي اتغير

Flag = moved ≥ 10% week on week (meeting setting). ✅ better · 🔻 worse.

| Metric | Last week | This week | Change | Owner |
|---|---|---|---|---|
| sessions (visits) | 18,400 ¹ | 19,100 | +700 (+3.8%) ✅ | Karim |
| orders_placed (orders) | 520 ¹ | 548 | +28 (+5.4%) ✅ | Karim |
| confirmation_rate (share of placed orders) | 81.0% ¹ | 84.0% | +3.0 pts (+3.7%) ✅ | Mona |
| delivery_rate (share of confirmed orders) | 56.0% ¹ | 60.0% | +4.0 pts (+7.1%) ✅ | Hany |
| delivered_orders (orders) | 236 ¹ | 276 | +40 (+16.9%) ✅ **flag** | Mona |
| cpa_delivered (EGP per delivered order) | 142 ¹ | 131 | −11 (-7.7%) ✅ | Karim |
| second_order_rate_60d (share of first-time buyers) | 29.0% ¹ | 29.0% | +0.0 pts (+0.0%) | Mona |

¹ Last week's number read from the carry-over file.

Biggest moves: `delivered_orders` +16.9%. A move is a correlation in time, not a cause: name the test before acting on a story.

## 2 · What we learned · اتعلمنا إيه

| Exp | Rule written before | Result | Verdict | Learning |
|---|---|---|---|---|
| EXP-05 Trust badges above the COD button | pass >= 3.1 · fail < 2.8 | 2.7 on 9300/9000 | **fail ⚠ team decision differs** → Remove the badges | Badges did not move placed orders |

## 3 · Decisions · القرارات

| ID | Decision | Owner | Due | From |
|---|---|---|---|---|
| D-2-1 | EXP-05 fail: Remove the badges | Karim | 2026-12-06 | EXP-05 rule |
| D-2-2 | EXP-05: the team decision «Keep the badges» differs from the pre-written rule «Remove the badges». Confirm or write down why | Karim | 2026-12-06 | EXP-05 rule check |

## 4 · Next experiment · التجربة الجاية

**EXP-11 · Bundle: cleanser + serum at 599 EGP** — owner **Hany**, due **2026-12-13**

- Hypothesis: We believe a bundle will raise AOV because buyers ask which products go together
- Primary metric: AOV (EGP) · guardrail: delivery_rate
- Rule: pass >= 420 → Make the bundle permanent · fail < 400 → Remove the bundle · in between → Change the bundle price
- Sample: 600

Running now: EXP-08b (310/800, ends 2026-12-07, Hany); EXP-09 (520/700, ends 2026-12-08, Mona); EXP-10 (150/400, ends 2026-12-06, Karim)

## 5 · Carried over · من الأسبوع اللي فات

**Still open:**
- D-1-3 Find the cause of `cpa_delivered` +10.9% (worse) and report next week · Karim · due 2026-11-29

**Closed since last week:** D-1-1 done (v2 live on all orders since 2026-11-24); D-1-2 done (rerun started as EXP-08b)

**Experiments running last week:** EXP-05 5200→9300/9000 (finished); EXP-09 300→520/700 (running)

**Last week's next experiment:** EXP-10 UGC video hook: before/after in 3 seconds (Karim) — started ✅
