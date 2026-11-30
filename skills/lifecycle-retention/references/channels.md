# Channels by journey stage (`channels`)

Review what goes out by **email, WhatsApp and push** at each stage, so every message has a job, a trigger, a stop condition and consent.

## 1 · Build the map

| Stage | Trigger | Channel | Job of the message | Stops when | Source to write it |
|---|---|---|---|---|---|
| Welcome / first order | sign-up or order placed | email (+ WhatsApp for COD confirmation) | confirm, set expectations, one next step | first value reached / order delivered | [welcome sequence](../../../prompts/email/welcome-sequence-builder.md), [COD WhatsApp scripts](../../../swipe-files/whatsapp/cod-whatsapp-script-bank.md) |
| Onboarding | no first value by the p50 TTV day | in-app/push, then email | one action that leads to value | first value reached | [onboarding](onboarding.md) |
| Abandoned cart / checkout | cart left for X hours | email, WhatsApp if opted in | finish the order | order placed | [abandoned cart](../../../prompts/email/abandoned-cart-recovery-sequence.md) |
| Second order | median gap day | WhatsApp or email | helpful reminder, reorder link | second order | [repeat](repeat.md) |
| At risk | activity drop vs the user's own normal | email, push | bring back to the core use | activity resumes | [churn](churn.md) |
| Win-back | p75 / p90 gap, or N days inactive | email, WhatsApp | reason to return, then a clean goodbye | return or last call sent | [winback](winback.md), [win-back sequence](../../../prompts/email/winback-reactivation-sequence.md) |

Subject lines for any email: [bilingual subject-line bank](../../../swipe-files/subject-lines/bilingual-subject-line-bank.md).

## 2 · Rules per channel

- **Email:** the long-form and default channel. Watch unsubscribe and spam-complaint rates per message; remove people who never open from win-back after the last call (protects deliverability).
- **WhatsApp:** only with recorded opt-in. Business-initiated messages outside the 24-hour customer window must use pre-approved templates and are paid to Meta (the rate depends on country and message category; check Meta's current WhatsApp Business pricing) — put that cost in `--cost-per-contact`. Keep it to utility and high-value moments; blocks and reports hurt the number's quality rating.
- **Push:** only users who granted permission; short, one action, deep-linked. Watch the opt-out rate.
- **Frequency:** one owner sets a cap per person per week across all channels; a lifecycle message pauses promotional sends that week.
- **Arabic:** write in the customer's dialect; keep product terms in English where your customers use them; Western digits for prices and codes.

## 3 · What to measure per message

Delivered → opened/read → clicked/replied → the stage goal (first value, second order, return). Plus guardrails: unsubscribes, blocks, complaints. Message-level click rates are diagnostics; the impact metric is the **stage goal vs a holdout**, because people who click are the ones who would have come back anyway more often (correlation).

## 4 · Output

The filled map, the gaps (stages with no message, messages with no stop condition, sends without consent), the three fixes in order of impact, and the holdout each one gets.
