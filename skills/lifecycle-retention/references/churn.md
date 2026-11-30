# Diagnose churn (`churn`)

## 1 · Split before you diagnose

| Split | Why |
|---|---|
| **Voluntary vs involuntary** (failed payment, expired card, COD refusal) | Different fixes. Involuntary churn is a payments problem: retries, card updater, dunning emails — see [Churn Prevention](../../community/churn-prevention/SKILL.md) and its dunning playbook. |
| **When** — tenure at churn (month 1, 2, 3, later) | Month-1 churn is usually onboarding or a promise mismatch; later churn is value fading or price. |
| **Who** — acquisition source, plan, first use case, country | A blended rate hides one bad segment. |
| **Activity before churn** | Did they stop using it weeks before cancelling? Then the "at risk" signal exists and can trigger a message. |

For stores, "churn" is a customer passing the p90 gap with no new order ([repeat](repeat.md)); the same splits apply (first product, source, discount use, delivery problems).

## 2 · Formulas

- Monthly churn rate = customers lost in month ÷ customers at the start of the month (new customers that month excluded).
- Revenue churn = MRR lost from cancellations and downgrades ÷ MRR at the start of the month.
- Cohort retention curve = share of each sign-up month still active at month 1, 2, 3… A curve that flattens means a core of retained users; one that keeps falling means no product–market fit for that segment yet.

## 3 · Reasons

Use cancel-reason fields and exit surveys, but code them and keep row IDs (`R-014`). Stated reasons ("too expensive") often hide "didn't get enough value". Check reasons against behaviour: did the "too expensive" group use the product?

## 4 · From diagnosis to tests

For each finding, state the label (**confirmed by data** / **supported** / **hypothesis — verify with X**) and the first test:

| Finding | First test |
|---|---|
| Month-1 churn concentrated in users who never reached first value | onboarding change with a holdout ([onboarding](onboarding.md)) |
| One acquisition source churns far more | check the ad promise vs the product; pause or re-message that source |
| High involuntary share | dunning sequence and payment retries (measure recovered MRR vs a holdout period) |
| Users go quiet before cancelling | at-risk trigger + message, read against a holdout |
| Cancellations cluster at renewal or price change | save offer or pause option in the cancel flow ([Churn Prevention](../../community/churn-prevention/SKILL.md)) |

**Correlation warning:** "users who used feature X churn less" is a correlation. Heavy users use every feature. Name the test that would prove cause before building on it.
