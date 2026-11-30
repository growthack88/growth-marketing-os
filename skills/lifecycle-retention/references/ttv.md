# Time to first value (`ttv`)

For SaaS, apps and subscriptions. How long from sign-up until the customer first gets the outcome they came for, and how that relates to staying.

## 1 · Input

Users CSV: `user_id,signup_date,first_value_date,activated,retained_d30`.
- `first_value_date`: blank if the user has not reached value yet. Log it from the server event (invoice sent, lesson finished), not a page view.
- `activated`: 0/1 by your activation definition (see [onboarding](onboarding.md)).
- `retained_d30`: 0/1, or blank if the user signed up less than 30 days ago (the script excludes blanks and counts them). Use the retention definition in `growth-context.md`; for subscriptions it is often "paid for month 2".

## 2 · What the script computes

```bash
python3 scripts/retention.py activation --users users.csv [--mde 3] [--activation-lift 10] \
    [--holdout-share 0.5] [--weekly-signups 120] [--json]
```

| Output | Formula |
|---|---|
| TTV percentiles | days from sign-up to first value, among users who reached it |
| Reached value within 1/3/7/14 days | reached by day d ÷ users at least d days old |
| D30 retention, activated vs not | retained ÷ users with a known result, per group |
| Gap and 95% CI | (r_act − r_non) ± 1.96 × √(r_act(1−r_act)/n_act + r_non(1−r_non)/n_non) |
| Holdout size | see [onboarding §3](onboarding.md) |

## 3 · Reading it

- **Where the curve flattens** (e.g. 55% by day 7, 58% by day 14) is the real onboarding window. Messages after it rarely add first value; spend effort before it.
- **Users who never reach value** are the biggest pool. Split them by source and the answer to a sign-up question, if you have one.
- **The retention gap is a correlation.** Always add the correlation box from the [SKILL output contract](../SKILL.md#output-contract), name the confounder (intent, company size, source) and the test that would prove cause.
- **Small groups** (< 30 in either): report, but label as hypothesis.

## 4 · What to do with it

1. Remove steps before first value that are not needed for it.
2. Shorten the median TTV with templates, sample data, done-for-you setup.
3. Message stalled users at the p75 TTV day with one concrete next step ([welcome sequence prompt](../../../prompts/email/welcome-sequence-builder.md)).
4. Test the change with a holdout read by assignment; if the size is out of reach, use the leading metric (reached value within N days) as the primary and retention as a guardrail.
