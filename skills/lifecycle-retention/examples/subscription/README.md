# Subscription example — activation event and how to prove it

> **DEMO DATA — fictional, for learning.** A made-up Arabic invoicing SaaS. 240 sign-ups from August to late November 2026 (about 15 a week). The activation event is "created and sent a first invoice within 7 days". `retained_d30` is blank for users younger than 30 days.

Files:

- [`users.csv`](users.csv) — input (`user_id,signup_date,first_value_date,activated,retained_d30`)
- [`activation-output.txt`](activation-output.txt) — real output of `retention.py activation` and of Experiment Coach's `exp_calc.py ab`

## 1 · What the data says (`activation`)

| Finding | Number | Label |
|---|---|---|
| Reached first value (sent an invoice) | 137 of 240 | confirmed by data |
| Days to first value, for those who got there | p25 0 · median 1 · p75 3 · p90 5 | confirmed by data |
| Reached value within 1 day / 3 days / 7 days | 37.0% · 46.4% · 55.4% of users old enough | confirmed by data |
| D30 retention, activated vs not | 56.5% of 69 vs 25.8% of 120 → gap 30.7 pts (95% CI 16.6 to 44.8) | confirmed by data — **correlation** |

Read: most people who get value get it in the first 3 days. After day 7 almost nobody new arrives (55.4% → 57.7% at day 14). So the onboarding window that matters is days 0–3.

## 2 · Correlation is not cause

Activated users retain 30.7 points better. That does **not** prove sending a first invoice *causes* retention. People who came with an urgent invoice to send are both more likely to activate and more likely to stay. If you force everyone through "send an invoice", part of the gap will not move.

What would prove it: randomly give half of new sign-ups an onboarding change that pushes them to the first invoice (for example a pre-filled sample invoice and a "send it to yourself" step), keep the other half on today's flow, and compare **D30 retention by assignment**, not by who activated.

## 3 · Can we afford that test? (holdout size)

If the change adds 10 points of activation **and** the whole 30.7-point gap were causal, D30 retention would rise by at most 10 × 30.7% = 3.07 points (an upper bound). Detecting +3.07 points on a 37.0% base needs 3,949 users per arm, 7,898 in total. At 15 sign-ups a week that is about 527 weeks. Not possible.

Even the first link (activation rate, 38.1% of users at least 7 days old → +10 points) needs 384 per arm, 768 in total: about 53 weeks at this volume.

## 4 · The plan

1. **Validate the event before scaling anything on it** (cheap, no test needed): call 8–10 retained and 8–10 churned users from the last 60 days. Ask what they were trying to do in week one. If retained users describe "I had invoices to send" and churned ones "I was just looking", the event mostly measures intent. Then work on getting *intent* earlier (sign-up question, use-case templates), not just the click. Script: [Experiment Coach interviews](../../../experiment-coach/references/interviews.md).
2. **Ship the onboarding change with a 50/50 holdout anyway**, and read the **activation rate** (the leading metric) as directional each month, with D30 retention as a guardrail. Decision rule written before launch:
   > If activation (treated) − activation (holdout) ≥ 10 pts after 768 users → keep the change and read D30 by assignment. If ≤ 0 → remove it. In between → one copy change, rerun once.
3. **Meanwhile, the measurement fix**: log `first_value_date` from the server (invoice sent event), not the client, and add a sign-up question "what brings you here today?" so intent can be controlled for in the next readout.
4. **Channels by stage** ([channels](../../references/channels.md)): day 0 in-app checklist + one email; day 1 WhatsApp only if the user opted in and has not sent an invoice; day 3 email with a template that matches their answer to the sign-up question. Stop onboarding messages once the first invoice is sent.

Owner: product lead · decision rule logged before launch · first directional read: 2026-12-31.
