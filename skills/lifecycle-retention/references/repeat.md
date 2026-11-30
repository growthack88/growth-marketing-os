# Time to second purchase (`repeat`)

For stores (COD or prepaid). The second order is where most of a store's lifetime value starts: a customer with two orders behaves differently from a one-time buyer.

## 1 · Input

Orders CSV: `customer_id,order_date,value`. One row per order.
- COD: use **delivered** orders. Refused or returned orders are not purchases.
- The customer key must be stable (customer ID, or a cleaned phone number). Guest checkouts with a new ID every time make everyone look like a one-time buyer.
- Same customer, same date = one order (the script merges them; split carts are common).

## 2 · What the script computes

```bash
python3 scripts/retention.py repeat --orders orders.csv [--window 60] [--as-of 2026-06-30] [--json]
```

| Output | Formula | Use |
|---|---|---|
| All-time repeat rate | customers with ≥ 2 orders ÷ customers | headline only — it favours old cohorts |
| Gap percentiles | days from 1st to 2nd order; p25 / median / p75 / p90 with position = (n − 1) × p | timing of messages |
| Fair cohort repeat rate | repeat within W days ÷ customers whose first order is ≥ W days old | comparing months; W defaults to the p90 gap |
| Baseline return after the win-back day | of customers with no 2nd order by day p75 and watched 30 more days, the share who came back | the `--baseline-return` for `winback` |
| One-time buyers by window | counts of today's one-time buyers by age vs the percentiles | segment sizes |

Hand-checked case (also in the selftest): gaps 10, 20, 30, 40, 50 → p25 20, median 30, p75 40, p90 46.

## 3 · Reading it

- **Cohorts younger than the window** are "too young", never "low".
- **Fewer than 30 repeat buyers:** percentiles move several days with each new customer. Label conclusions as hypotheses.
- **A cohort that repeats worse:** a hypothesis — verify with its order source, first product and discount use. Promotions often bring one-time bargain buyers.
- **The baseline assumes no win-back sends ran** in the history. If they did, the baseline includes their effect; say so.

## 4 · From gaps to send windows (a hypothesis)

| Day | Touch | Why that day |
|---|---|---|
| median gap | nudge (helpful, no discount) | half of repeat buyers have already bought again |
| p75 gap | win-back | three in four repeat buyers have already bought again; the rest are slipping |
| p90 gap | last call, then stop | after this a second order is rare in your own data |

Consumables can add a **replenishment** touch at "product size ÷ daily use" days when you know it; label it an assumption until the data agrees.

These windows are a starting point. Prove them with a holdout (see [winback](winback.md)). Message sources: [COD WhatsApp scripts](../../../swipe-files/whatsapp/cod-whatsapp-script-bank.md), [win-back email prompt](../../../prompts/email/winback-reactivation-sequence.md).

Worked example: [store example](../examples/store/README.md).
