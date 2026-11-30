# Store example — second order and win-back plan

> **DEMO DATA — fictional, for learning.** A made-up Egyptian cash-on-delivery skincare store. 1,200 customers, 1,695 delivered orders, January to June 2026, values in EGP. The margin, message cost and discount below are demo inputs, not benchmarks.

Files:

- [`orders.csv`](orders.csv) — input (`customer_id,order_date,value`)
- [`repeat-output.txt`](repeat-output.txt) — real output of `retention.py repeat`
- [`winback-output.txt`](winback-output.txt) — real output of `retention.py winback`, three scenarios

## 1 · What the data says (`repeat`)

| Finding | Number | Label |
|---|---|---|
| Customers who ordered twice or more | 336 ÷ 1,200 = 28.0% (all time) | confirmed by data |
| Days from 1st to 2nd order | p25 21 · median 31 · p75 44 · p90 58 (n = 336) | confirmed by data |
| Fair cohort comparison (repeat within 58 days, only customers ≥ 58 days old) | Jan 27.1% · Feb 36.2% · Mar 38.0% · Apr 29.7% · May 43.5% (only 23 eligible) | confirmed by data; May is too small to read |
| Came back between day 44 and day 74 with no special send | 65 ÷ 481 = 13.51% | supported (partial data) — assumes no win-back sends ran in this history |
| One-time buyers in the win-back window today (day 44–57) | 69 | confirmed by data |
| One-time buyers past day 58 ("lapsed") | 482 | confirmed by data |

Read: the all-time column makes January look worse than March only because of the window. On the fair column, February and March beat January and April. Why is a **hypothesis — verify with** the order source and product mix of each cohort (a promotion month often brings one-time bargain buyers).

## 2 · Send windows (starting hypothesis)

Derived from the gap percentiles, not from a benchmark:

| Day after 1st order | Touch | Channel (see [channels](../../references/channels.md)) | Content |
|---|---|---|---|
| 31 (median) | Nudge | WhatsApp, utility tone | "How is the serum working? Reply 1 to reorder the same size." No discount. |
| 44 (p75) | Win-back | WhatsApp + email | Usage tip + a reorder link. Discount only in the test arm that tests the discount (section 4). |
| 58 (p90) | Last call | Email only | Short "should we stop reminding you?" message. Then stop. |

WhatsApp wording: start from [COD WhatsApp Script Bank](../../../../swipe-files/whatsapp/cod-whatsapp-script-bank.md). Email: [Win-Back & Reactivation prompt](../../../../prompts/email/winback-reactivation-sequence.md) and [subject lines](../../../../swipe-files/subject-lines/bilingual-subject-line-bank.md).

## 3 · Is it worth it? (`winback`)

Inputs: about 130 one-time buyers reach day 44 each month (counted from this file: 111 to 219 per month from April to July), so three months ≈ 400 people. Baseline return 13.51% (from section 1). Expected lift +25% relative is an **assumption**. Margin per order 140 EGP after product cost and delivery, WhatsApp cost 0.5 EGP per contact (demo inputs).

| Scenario | Incremental orders | Incremental profit | Break-even lift |
|---|---|---|---|
| With a 30 EGP discount | 54.0 − 43.2 = 10.8 | 10.8 × 140 − 160 − 1,621.2 = **−268.1 EGP** | 30.6% |
| No discount, message only | 10.8 | 10.8 × 140 − 160 = **1,353.1 EGP** | 2.6% |

The discount loses money at a 25% lift because it is paid on all 54 returning orders, including the 43.2 that would have come back anyway. The message-only version breaks even at a 2.6% relative lift.

**Can a holdout prove the lift at this size?** No. Detecting +25% on a 13.51% base needs 1,773 people per arm (3,546 total at 50/50). Three months gives 400, and a full year ≈ 1,500. So:

## 4 · The plan

1. **Ship the message-only flow** (day 31 / 44 / 58) as always-on. Reason: it is cheap and breaks even at a 2.6% lift, so the downside is small even if the lift is unproven.
2. **Keep a 20% random holdout from day one** (customer ID ends in 0 or 1, decided before launch). Read it every quarter as **directional** until about 3,500 people have passed through. Then read it with `exp_calc.py significance`.
3. **Do not add the 30 EGP discount** until the holdout shows the message-only lift. Then test the discount against message-only, not against nothing.
4. **Impact metric:** second-order rate within 30 days of day 44, treated vs holdout, read by assignment, so everyone counts even if the message did not arrive. Guardrails: WhatsApp blocks/opt-outs per 100 sent, and the return rate of second orders.
5. **Decision rule (written before launch):**
   > If treated − holdout ≥ 2.6% relative after 3,500 people → keep and test the discount next. If treated ≤ holdout → stop the day-44 touch and keep only day 31. In between → change the day-44 message once, rerun.

Owner: CRM lead · first directional read: 2026-09-30 · log entry: [experiment log](../../../experiment-coach/references/experiment-log.md) format.
