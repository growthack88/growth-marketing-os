# `plan` — tracking plan and event dictionary

Start from decisions, not from events. A tracking plan that can't name the decision each event serves becomes noise.

## Steps

1. **Business questions (3–5).** E.g. "Which channel brings orders that get delivered?", "Where do mobile visitors drop before checkout?", "Do first-time buyers come back within 60 days?"
2. **Metric per question** with its definition and source of truth (store, GA4, CRM, courier). Delivered orders come from the store/courier, never from GA4.
3. **Events and parameters** that the metric needs. Use GA4 recommended e-commerce names where they fit (`view_item`, `add_to_cart`, `begin_checkout`, `add_payment_info`, `purchase`) so reports work out of the box.
4. **Join keys.** `transaction_id` on `purchase` = the store `order_id`, same format. Pass a hashed customer id only where policy and consent allow.
5. **Owner and QA** for each event: who implements, how it is tested (GTM preview, DebugView, a test order with a `TEST-` id), how it is monitored (daily sessions-vs-orders check).

## Event dictionary columns

| event_name | fires when (exact) | parameters (name · type · example) | source (dataLayer / server) | dedup rule | owner | question it serves | status |
|---|---|---|---|---|---|---|---|

Example row: `purchase` · store pushes `dataLayer` once after the order is saved (not on thank-you page view) · `transaction_id` string `ORD-1004`, `value` number `1250`, `currency` `EGP`, `items[]` · dataLayer · one per `transaction_id` · dev · "which channel brings delivered orders" · live.

## MENA notes

- COD: the GA4 `purchase` is an **order placed**. Delivered/returned comes later from the store or courier. Send it back as an offline conversion or join it in the warehouse; never call GA4 revenue "sales".
- Payment gateways and WhatsApp checkout break sessions: list them as unwanted referrals and pass the order id through the redirect.
- Arabic and English URLs for the same page: normalise page paths in the plan so reports don't split one page in two.
