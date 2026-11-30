# `attribution` — why the numbers differ, and what stays unexplained

## 1 · Put the definitions side by side first

| Field | Ads platform (e.g. Meta) | GA4 | Store / courier |
|---|---|---|---|
| What is counted | Purchase event attributed to an ad | `purchase` event (session-scoped attribution) | Order placed / confirmed / delivered |
| Window | Click and view windows set in the ad account (e.g. 7-day click, 1-day view) | Lookback set in GA4 Admin (attribution settings) | n/a |
| Model | Platform's own (credits its ads) | Data-driven or last click (property setting) | Usually "source/channel" field = last touch at order |
| Date basis | Impression/click date or conversion date (report setting) | Event date in property timezone | Order date in store timezone |
| Dedup | Browser pixel + server CAPI via `event_id` | `transaction_id` | `order_id` |
| Includes modelled conversions | Often yes | Sometimes (consent mode) | No |

Fill this table with the user's actual settings. If a cell is unknown, write `[needs data]` and ask for the screenshot that answers it.

## 2 · Explain each difference with a number, or don't

For each row where definitions differ, say what direction it pushes and, **only if the data allows**, how much:

- **Windows/view-through:** push platform above store. Size only with the platform's breakdown by window (e.g. "7-day click" vs "1-day view" columns) — that is the platform's own split, label it so.
- **Multiple platforms crediting the same order:** sum of platform purchases > store orders. Size = sum of platforms − store orders (an upper bound on overlap, not the overlap itself).
- **Date basis:** shifts orders between days/weeks; disappears over a long enough period.
- **Placed vs delivered:** platform/GA4 count placed orders; COD revenue is delivered. Size = placed − delivered from the store.
- **Tracking loss (consent, blockers, broken tag):** pushes GA4 below store. Size = only-in-store orders from `reconcile`.

## 3 · The unexplained remainder

`unexplained = total gap − sum of the sized parts`. Show it as a number and a share of the gap. Do not distribute it. Say what would explain it (order-level platform data, a holdout, a consistent date basis).

## 4 · What to trust for which decision

- Budget between channels → incrementality (holdout / geo test via [experiment-coach](../../experiment-coach/SKILL.md)); platform numbers are a direction, not proof.
- Revenue and profit → store/courier, delivered orders.
- Funnel behaviour on site → GA4, after `purchases` QA.
