# Decision rules — scale / hold / investigate / stop

Used by the `decide` command and `scripts/ads_calc.py decide`. One call per campaign or ad set, with the reason, the evidence needed to confirm it, and the next creative brief. These are practitioner heuristics (the same bands as [budget-scaling.md §3](budget-scaling.md)), not platform law: recalibrate them on the account's own 90-day baseline.

## 1 · The four calls

| Call | Means | Budget action |
|---|---|---|
| **scale** | Profitable on delivered orders with enough evidence | +15-20% per step, one step per 72 h, or duplicate into a new campaign/geo |
| **hold** | Keep running, don't touch the budget (on target, too early, or tiring creative to refresh first) | None; refresh or add creative if the reason says so |
| **investigate** | Something is off **or unverified**, and the cause may be fixable or a measurement problem | Cut ~20% if cost is > 25% over target; otherwise none. Find the broken layer before deciding again |
| **stop** | Enough evidence that it loses money | Pause (never delete; keep the learnings and comments) |

### Investigate vs stop

- **Investigate** when the numbers *might* be wrong or the cause *might* be fixable: no delivered-order data, a platform-vs-store gap > 20%, delivered share far below your normal confirmation × delivery rate, cost 25-100% over target, fatigue with a still-good cost, 0 delivered from 10+ purchases (data lag or junk orders).
- **Stop** only when more data will not change the answer: 0 purchases after 3× target CPA spend; cost > 2× target with ≥ 20 conversions or ≥ 3× target spend. Even then, check the store first: if the platform under-counts (Click-to-WhatsApp or phone orders it cannot see), the campaign may be better than it looks.

## 2 · Rules table (first match wins)

`t` = target CPA. On the delivered basis `t` = target per delivered order; on the platform basis `t` = target per platform purchase. `cost` = spend ÷ delivered orders (delivered basis) or spend ÷ platform purchases (platform basis).

| # | Condition | Call |
|---|---|---|
| 1 | 0 purchases and spend ≥ 3 × t | stop |
| 2 | 0 purchases and spend < 3 × t | hold (not enough data) |
| 3 | 0 delivered from ≥ 10 purchases | investigate (delivery lag or junk orders) |
| 4 | spend < 3 × t and < 10 purchases | hold (not enough data; don't edit) |
| 5 | < 7 days since launch / last significant edit | hold (learning), unless platform CPA > 2 × t after ≥ 3 × t spend → stop |
| 6 | cost > 2 × t with ≥ 20 purchases or ≥ 3 × t spend | stop |
| 7 | cost 25-100% over t | investigate (−20% while diagnosing) |
| 8 | cost 15-25% over t | hold + fix the weakest layer, re-check in 3-5 days |
| 9 | cost within ±15% of t | hold, add new angles |
| 10 | cost ≥ 15% better than t but < 30 purchases | hold |
| 11 | … and no delivered-order data | **investigate (scale is capped)** |
| 12 | … and days unknown | hold |
| 13 | … and fatigue (frequency ≥ 3 with CTR or hook rate down ≥ 20%) | hold + refresh creative first |
| 14 | … otherwise | scale |

## 3 · COD: the delivered-order basis

- A COD store is judged on **delivered** orders: `real CPA = spend ÷ delivered`, `real ROAS = delivered revenue ÷ spend`. A platform "purchase" is a placed order, a forecast.
- **No delivered data → the strongest call is investigate.** A scale call made on platform purchases is a guess; ask for delivered (and returned) orders per campaign for the same dates, then run `reconcile`.
- Targets come from economics: `ads_calc.py breakeven` gives break-even per placed and per delivered order; the working target is break-even ÷ 1.2. Pass the same flags to `decide` (`--price --cogs --shipping --fees --other --confirm --deliver --return-cost`) or give `target_cpa` / `target_cpa_delivered` per row.
- **Delivered share** (delivered ÷ platform purchases) below 85% of your normal confirmation × delivery rate flags a delivery/audience problem: the ad may attract the wrong buyer or over-promise. The brief becomes expectation-setting (see [creative-diagnosis.md](creative-diagnosis.md)).
- Delivery lags: in the first week delivered numbers are incomplete, so the learning-phase hold (rule 5) only allows a stop on platform numbers.

## 4 · Respect the learning phase

- No scale or cut in the first 7 days after launch or a significant edit (budget ±20%+, new creative, targeting, bid strategy, optimisation event). Platform event counts: [ads_calc.py learning](../scripts/ads_calc.py) and the platform files.
- One change at a time per campaign. Never +100% / −50% in one step.
- Rollback: real CPA > 20% over target for 3 days after a change → revert.

## 5 · Evidence needed (what confirms each call)

| Call | Confirm with |
|---|---|
| scale | Same result on delivered orders for 7+ days · no edit in 72 h · stock and confirmation-call capacity for +15-20% orders |
| hold | Re-check date on the same basis (3-5 days for "fix", weekly otherwise) |
| investigate | The missing data (delivered orders, order statuses) or the layer check: CPM (auction) → CTR / hook rate (attention) → landing-page CVR (page) → confirmation + delivery (operations) |
| stop | Store orders also show the loss (no under-counting) · the conversion-lag and delivery window passed |

## 6 · The next creative brief

Every call ships a brief kind: `scale` (3 new hooks on the winning angle + 1 reserve angle), `fatigue` (new angle, not a re-edit), `delivery` (qualifying hook, full price incl. delivery, COD terms, the product as it arrives), `cpa` (new angle or offer, check ad-to-page match), `stop` (replace angle or offer), `data` (keep creatives, prepare one angle). Expand it with the brief template in [creative-system.md §4](creative-system.md) and the [Ad Angle Matrix prompt](https://github.com/growthack88/growth-marketing-os/blob/main/prompts/paid-ads/ad-angle-matrix.md).

## 7 · Output shape (per row)

```
[CALL] campaign  (basis: delivered|platform, target X)
  spend · platform CPA · real CPA · real ROAS
  why: …              (first line = the rule that decided it, with the numbers)
  evidence needed: …
  note: …             (what was not checked and why)
  next brief (kind): angle · hook · success metric
```

Worked example on demo data: [decide-output.md](../examples/decide-output.md) and the written memo [decision-memo.md](../examples/decision-memo.md).
