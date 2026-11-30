# `purchases` — duplicate, missing, currency, timezone and definition problems

Run `python3 scripts/measure.py purchases --file export.csv --currency EGP --tz +2` (add `--json` for machine output). Columns read: `event_date` (YYYYMMDD or YYYY-MM-DD), `event_timestamp` (GA4 microseconds UTC, or ISO), `event_name` (only `purchase` rows kept if present), `transaction_id`, `value`, `currency`. Lines starting with `#` are skipped.

## Rules (do by hand if code can't run)

1. **Duplicates.** Walk rows in file order; the first row per `transaction_id` is kept; every later row with the same id is a duplicate.
   - inflated count = number of duplicate rows
   - inflated revenue = sum of the duplicate rows' `value`
   - de-duplicated revenue = reported revenue − inflated revenue
2. **Missing ids.** `transaction_id` empty, `(not set)`, `null`, `none`, `-`. These rows can't be de-duplicated or joined; report count and value separately.
3. **Currency.** Rows whose `currency` ≠ the business currency are listed with their value **in their own currency**. They were summed as if they were the business currency. Size the error only with an FX rate the user gives.
4. **Timezone.** local date = UTC timestamp + business offset. A row whose local date ≠ `event_date` sits on the wrong day in daily reports (usually orders between midnight and the offset). Report count and value moved.
5. **Revenue definition.** GA4 `purchase` value = what the tag sent (often excluding shipping, sometimes including tax or before discounts). Compare with the store's definition on matched ids (`reconcile` lists `value_diffs`). Don't "fix" GA4 to store numbers in a report; state which one the report uses.

## Worked example

[examples/ga4_purchases.csv](../examples/ga4_purchases.csv) (DEMO DATA): 16 rows, reported revenue 11,210.00. `ORD-1004` appears twice at 1,250.00 → inflated count +1, inflated revenue **+1,250.00** (11.15% of reported). De-duplicated: 15 purchases, 9,960.00. Also: 1 missing id (610.00), 1 USD row (39.00 USD), 2 rows shifted by UTC+2 (ORD-1006 1 Oct → 2 Oct, ORD-1012 2 Oct → 3 Oct; 1,090.00). Output: [examples/outputs/purchases.txt](../examples/outputs/purchases.txt).

## Usual causes and fixes

| Finding | Usual cause | Fix |
|---|---|---|
| Same id twice minutes apart | Thank-you page reload / back button | Fire from a one-time dataLayer push after order save, or block repeats with a first-party cookie per order id |
| Same id days apart | Order edited or re-paid, tag fires again | Fire on order creation only |
| Missing ids | DOM-scraped variable failed, or a different checkout template | Read the id from the dataLayer; test each checkout path |
| Wrong currency | Multi-currency or international checkout | Send the currency actually charged; report in one currency with a stated rate |
| Day shift | Property timezone ≠ business timezone | Change the property timezone (affects future data only) and note the change date in every report |
