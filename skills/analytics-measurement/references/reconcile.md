# `reconcile` — platform vs store vs analytics, only as far as join keys allow

Run `python3 scripts/measure.py reconcile --store orders.csv --analytics purchases.csv [--platform platform.csv] [--statuses delivered,confirmed]`.

## The identity (always exact)

```
analytics_raw − store =  duplicates            (located: ids seen twice in analytics)
                       + only_in_analytics     (located: e.g. test orders, cancelled orders still tracked)
                       + value_diff_on_matched (located: shipping, tax, currency, discounts)
                       − only_in_store         (located: tracking gaps, blocked tags, offline/phone orders)
                       + no_id_rows            (UNEXPLAINED: cannot be joined)
```

"Located by id" means we know **which rows** make up that part, not yet **why**. The no-id part stays unexplained: it might be some of the only-in-store orders, but without a key we can't say which.

## Platform totals

Ad platforms report purchases by their own attribution window and model, on the click/impression date or the conversion date, with no order ids in the export. So:

- show platform vs store per day and in total;
- label the whole difference **"attribution/definition difference — not split by this data"**;
- never divide it into "overlap", "view-through" or "modelled" parts by guesswork. To split it you need order-level data from the platform (e.g. CAPI events with the order id) or a holdout. See [attribution](attribution.md).

## Choosing statuses

Analytics `purchase` usually fires at order placement, so reconcile it against **all placed orders** (default). Reconcile platform or finance numbers against the status their definition uses (delivered for COD revenue). State the statuses in the output.

## Worked example

[examples/store_orders.csv](../examples/store_orders.csv) vs [examples/ga4_purchases.csv](../examples/ga4_purchases.csv) vs [examples/platform_totals.csv](../examples/platform_totals.csv): store 16 orders 13,010.00; analytics 16 rows 11,210.00; matched 13; only in store 3 (1,780.00); only in analytics 1 (`TEST-0001`, 1.00); duplicate 1,250.00; no-id 610.00 (unexplained); value differences −1,881.00 (`ORD-1007` shipping 50, `ORD-1010` sent as 39 USD). Gap −1,800.00 = located −2,410.00 + unexplained 610.00. Platform 13,040.00 vs store 13,010.00: +30.00, not split. Output: [examples/outputs/reconcile.txt](../examples/outputs/reconcile.txt).

## Day-level only (no ids)

If there is no id in one source, reconcile per day: show both series and the difference; check day shifts (timezone) and gaps first. Say plainly that the residual can't be explained without a key, and ask for one.
