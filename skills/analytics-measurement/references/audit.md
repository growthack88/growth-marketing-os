# `audit` — review a GA4 / GTM setup from what the user can export

No live access is assumed. Work from: GA4 Admin screenshots (property settings, data streams, key events, data retention, Google Ads links), a GTM container export (`Admin → Export container` → JSON), a recent event export (GA4 BigQuery or an Explore table exported to CSV), and the ad platforms' event manager screenshots.

## Order of checks (most damaging first)

| # | Check | Evidence to ask for | What "broken" looks like | Impact to state |
|---|---|---|---|---|
| 1 | Purchase fires once per order | Event export with `transaction_id` | Same id twice; purchase on page view of a reloadable thank-you page | Exact inflated count and revenue (`measure.py purchases`) |
| 2 | Purchase carries `transaction_id`, `value`, `currency` | Event export, GTM tag fields | Empty / `(not set)` ids, value 0, currency missing | Rows that can't be de-duplicated or joined |
| 3 | Property timezone and currency = business | Admin → Property settings | Property in UTC, business in Cairo/Riyadh | Orders moved across days (`--tz`) |
| 4 | One tag per platform per event | GTM export: tags with the same trigger | GA4 config twice, gtag hard-coded **and** GTM | Duplicate sessions/events |
| 5 | Consent behaviour | Consent banner settings, GTM consent mode | Tags blocked until consent with no modelling note | Under-counted sessions; say it, don't "correct" it |
| 6 | Cross-domain / payment redirects | Data stream settings, referral list | Payment gateway (Paymob, Fawry, Tabby, Tamara, Stripe) shows as a referral source | Purchases credited to the gateway, broken sessions |
| 7 | Key events = business events | Admin → Key events | Page views or button clicks marked as key events | Inflated "conversions" in GA4 and Google Ads imports |
| 8 | Tag health over time | Daily sessions vs daily store orders | Days where sessions collapse and orders continue | A tracking gap (`measure.py report` finds it) |
| 9 | Internal / test traffic | Data filters, test order ids | `TEST-`, staff IPs, preview traffic | Small but real inflation |
| 10 | Server-side / CAPI dedup | Event IDs on browser + server events | Same purchase sent twice without a shared `event_id` | Platform over-count |

## GTM export: what to read in the JSON

- `containerVersion.tag[]` → `type` (`gaawe` = GA4 event, `googtag` = Google tag), `firingTriggerId`, parameters. Two tags of the same type on the same trigger = likely duplicate.
- `containerVersion.trigger[]` → page-view triggers on `/thank-you` or `/checkout/success` fire again on reload; prefer a dataLayer `purchase` event pushed once by the store.
- `containerVersion.variable[]` → where `transaction_id` and `value` come from; a DOM-scrape variable is fragile.

## Output

Findings table: `#` · check · result (PASS / WARN / FAIL / NOT CHECKED) · evidence (file, row, tag name) · impact (number) · fix · owner. End with "Not checked, and why" (e.g. "consent mode — no banner config shared") and the cheapest way to check each.
