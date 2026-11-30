# Reference output — how to read the demo run

DEMO DATA — fictional, for learning. Every number below is copied from [outputs/report.md](outputs/report.md), produced by `bash run.sh` on the files in `data/`. Period A = 1–14 Oct 2026, period B = 15–28 Oct 2026. Currency EGP.

## Verdict

Delivered revenue fell **12.9%** (298,860 → 260,215 EGP). Before explaining it: **four days of traffic data are broken**. On a trustworthy average day the fall is **11.4%**, and most of it comes from the **delivery rate**, concentrated in **TikTok** orders after TikTok's budget was raised. Traffic did not fall.

## 1 · Measurement QA came first, and it changed the answer

- **FAIL — tracking gap, 20–23 Oct.** Sessions were 142–170 a day against a period median of 1,978, while orders kept coming (38–41 a day against a median of 39.5). Orders without visitors are impossible; the analytics tag stopped recording, the store didn't. About 7,264 sessions are missing against the median. *Confirmed by data.*
- Everything else passed: unique order ids, known statuses, no zero values, a traffic row for every day.
- **What the broken days would have told you:** with them left in, sessions look −27.0% and CVR looks +31.6%, so "traffic collapsed, buy more traffic" would have been the conclusion. After removing the four days from **both** sessions and orders, sessions per day moved only −1.1%. The raw reading blamed the wrong lever.

## 2 · Decomposition (average day, gap days removed: A 14 days, B 10 days)

Delivered revenue per day = sessions × CVR × AOV × delivery rate (value-based). LMDI, parts add up exactly to the change.

| Factor | A | B | Change | EGP/day |
|---|---|---|---|---|
| Traffic | 2,010 | 1,988 | −1.1% | −216 |
| Conversion | 2.05% | 2.00% | −2.6% | −536 |
| AOV | 656.9 | 649.5 | −1.1% | −228 |
| Delivery rate | 78.85% | 73.32% | −7.0% | **−1,461** |
| Delivered revenue | 21,347 | 18,906 | −11.4% | −2,441 |

Delivery rate carries 60% of the fall; conversion 22%; traffic and AOV 9% each.

## 3 · Strongest supported explanation

- **Confirmed by data:** the delivery rate is the largest negative factor (−7.0%, −1,461 EGP/day). Across all days, returned orders went from 12.8% to 20.0% of orders placed.
- **Supported (partial data):** the fall sits in **TikTok**. Its delivery rate went 70.2% → 41.4%, its return rate 17.6% → 45.3%, while its spend rose 35,487 → 56,638 EGP (+59.6%). Cost per delivered TikTok order went 582 → 1,111 EGP. The other channels' delivery rates barely moved (Meta 77.5% → 77.4%, organic 84.0% → 84.8%; Google 83.2% → 80.6%). Valued at period-B volume, TikTok's delivery-rate change is −20,373 EGP of the period's loss.
- **Hypothesis — verify:** the small CVR drop (−2.6%) is likely channel mix (more budget to TikTok, fewer Meta sessions), not a site problem. The report does not prove this; split CVR by channel on the valid days to check.
- **Hypothesis — verify:** *why* TikTok orders are refused (audience quality, weak confirmation calls, an offer that over-promises, a courier issue in some areas). The data shows where revenue was lost, not why.

## 4 · Limits

- Period B's traffic and CVR rest on 10 days, not 14.
- 50 orders in B are still `registered` or `confirmed`; their outcome can still move B's delivery rate. Re-run when the courier cycle closes.
- `channel` is the store's last-touch field, not incrementality. "TikTok brings bad orders" is supported; "TikTok spend is wasted" needs a holdout.
- TikTok has 85 and 128 orders in the two periods — enough to see a 29-point drop in delivery rate, too few to split it further by campaign without noise.

## 5 · First check, then first experiment

1. **Check today:** pull return/refusal reason codes for period B by channel and courier, and listen to 10 recorded confirmation calls for refused TikTok orders. Fix the tag (what changed on 20 Oct: deploy, consent banner, theme) and add a daily sessions-vs-orders alert.
2. **Experiment:** a holdout on new TikTok orders — half get a stricter confirmation (call + WhatsApp location check, or a small prepaid deposit), half keep today's flow. Primary metric: delivered value per order placed. Write the decision rule and sample size before it starts with [experiment-coach](../../skills/experiment-coach/SKILL.md); COD operations detail with [cod-operations-analyst](../../skills/cod-operations-analyst/SKILL.md).
3. **Do not** cut TikTok or move budget to "buy traffic" until the check and the holdout are back — the first is not proven, the second was a measurement error.
