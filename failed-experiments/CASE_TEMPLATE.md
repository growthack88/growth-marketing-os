# Case template — one failed experiment

Copy this file to `failed-experiments/cases/<id>-<short-name>.md`, fill every field, then run `python3 scripts/build_failed_index.py`. The same fields are in the GitHub issue form ([failed-experiment.yml](../.github/ISSUE_TEMPLATE/failed-experiment.yml)), so a maintainer can turn an issue into a case file.

Rules: real numbers only, from your own data, that you have the right to publish. No client names without written permission. Round or index numbers if you must (say so). Fictional teaching cases set `educational: true` and start the body with `> DEMO DATA — fictional, for learning.`

Front matter (between the `---` lines):

| Field | What to write |
|---|---|
| `id` | `fx-<number>` for real cases (a maintainer assigns it), `edu-<number>` for educational ones |
| `title` | The change and the market, in a few words |
| `area` | one of: acquisition, activation, conversion, retention, monetization, pricing, referral, content, other |
| `market` | Country (or countries), not just "MENA" |
| `business_type` | e.g. e-commerce (COD), SaaS, course, agency, B2B services |
| `evidence_level` | E0-E4 from the [evidence-sufficiency scale](README.md#evidence-sufficiency-scale) |
| `educational` | `true` for fictional teaching cases, `false` for real ones |
| `date` | When the test ran (YYYY-MM) |
| `contributor` | Name or handle, or "anonymous" |
| `evidence_link` | Issue, PR or public source for real cases; may be empty for educational ones |

```markdown
---
id: fx-000
title: 
area: 
market: 
business_type: 
evidence_level: 
educational: false
date: 
contributor: 
evidence_link: 
---

## Hypothesis
We believe [audience] will [behaviour] if we [change], because [evidence we had then].

## Change
What exactly changed, where, for whom, and for how long. What stayed the same.

## Metric
The one primary metric (with its definition), the guardrail metric, and the decision rule written BEFORE the test (pass / fail / in between). If there was no written rule, say so.

## Result
The numbers: baseline vs test, sample size, period, cost. Units on every number.

## Alternative explanations
What else could explain the result: seasonality, budget or traffic-mix changes, tracking changes, a competitor, stock-outs, a small sample. Which ones you could rule out and how.

## Evidence sufficiency
The level (E0-E4) and one or two sentences on why: what made it that strong, what kept it from the next level.

## What the next test inherits
What the next person should keep, avoid, or test differently. One sentence that would have saved you this test.
```
