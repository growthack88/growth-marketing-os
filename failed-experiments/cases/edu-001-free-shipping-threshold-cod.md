---
id: edu-001
title: Free-shipping threshold raised order value but cut delivered orders (COD store)
area: monetization
market: Egypt
business_type: e-commerce (COD)
evidence_level: E2
educational: true
date: 2026-11
contributor: Growth Marketing OS (educational example)
evidence_link: 
---

> DEMO DATA — fictional, for learning. This case was written to teach the template and the evidence scale. No real store ran it and none of its numbers are results anyone achieved.

## Hypothesis
We believe first-time buyers in Cairo and Giza will add a second item to reach a free-shipping threshold of 600 EGP, because order notes and support chats (fictional IDs CH-12, CH-31) asked "how much more for free delivery?". We expected higher order value without fewer orders.

## Change
A banner and a cart progress bar: "Free delivery on orders over 600 EGP". Before the change, delivery cost the customer a flat 50 EGP on every order. Ran for 4 weeks, all traffic, same ads and same prices. Compared with the 4 weeks before (pre/post, no control group).

## Metric
Primary: delivered orders per 1,000 sessions (store data, not platform purchases). Guardrail: contribution margin per delivered order.
Decision rule written before the test: pass if delivered orders per 1,000 sessions do not fall by more than 5% AND margin per delivered order rises; fail if delivered orders fall by more than 5%.

## Result
DEMO DATA. Before: 40,000 sessions, 720 placed orders, 504 delivered → 12.6 delivered orders per 1,000 sessions; average delivered order 420 EGP.
After: 41,000 sessions, 690 placed orders, 455 delivered → 11.1 delivered orders per 1,000 sessions (−11.9%); average delivered order 515 EGP.
Margin per delivered order rose, but the fall in delivered orders was beyond the −5% line, so the test **failed** its pre-written rule. Delivery refusals rose more among orders just above 600 EGP.

## Alternative explanations
- Seasonality: the "after" weeks were the end of the month, when COD refusals often rise for cash reasons. Not ruled out: no control group.
- Traffic mix: sessions were similar, but the share from a new TikTok campaign grew. Partly checked: the delivered-order drop also showed in Meta traffic alone.
- Bigger baskets are refused more often in COD (more cash at the door). Consistent with the refusal pattern, but not proven.
- Sample: one 4-week period each side; a few hundred orders. A real difference is likely but its size is uncertain.

## Evidence sufficiency
E2 — before/after with a decision rule written in advance, store-side delivered orders, and the same prices and ads. It is not E3 because there was no randomized control or holdout, so seasonality and traffic mix can't be fully separated from the change.

## What the next test inherits
In COD, judge basket-size offers on **delivered** orders and margin together, never on order value alone. Next test: a randomized 50/50 split on the threshold (or a lower threshold such as 500 EGP), run across a full month, with refusal rate by basket size as a guardrail.
