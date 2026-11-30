# Failed experiments bank · بنك التجارب الفاشلة

A public, searchable collection of growth experiments that **didn't work**, written up so the next team doesn't have to pay for the same lesson. Every case follows one template: the hypothesis, what changed, the metric and the rule set before the test, the result, what else could explain it, how strong the evidence is, and what the next test inherits.

**Browse it:** open [index.html](index.html) in a browser (works offline, straight from the file). Filter by area, market and evidence level.

## Why failures matter

- **Survivorship bias.** Case studies show winners. The tests that failed quietly, often the majority, teach just as much and are almost never published.
- **They save money.** A failed test with clear numbers tells you what not to repeat, or what to change before you try it.
- **They keep us honest.** A bank of failures with real numbers is the opposite of "this one trick doubled our sales". It shows what evidence actually looks like.
- **A failure is a result, not a mistake.** A test that ran to its pre-written rule and failed did its job: it stopped a bad idea cheaply.

## Evidence-sufficiency scale

Every case carries a level. It says how much weight the result can bear, not whether the team did a good job.

| Level | Name | What it means | Example |
|---|---|---|---|
| **E0** | Anecdote | A story or a single observation; no counts, or no comparison | "We tried TikTok and it didn't sell" |
| **E1** | Directional | Counts exist but the sample is small, the period short, or there was no rule written before | 3 days of a new offer, 40 orders, no baseline |
| **E2** | Before/after with a written rule | Pre/post comparison on the right metric with a decision rule written in advance, but no control group | 4 weeks before vs 4 weeks after a price change |
| **E3** | Controlled test | Randomized A/B or holdout, pre-set sample reached, traffic split checked (SRM) | 50/50 split of checkout traffic for 3 weeks |
| **E4** | Replicated | An E3 result that held in a second run, another segment or another market | The same split repeated next quarter with the same outcome |

Lower levels are welcome: an honest E1 is more useful than a polished story. Say what kept it from the next level.

## The cases

| File | Kind |
|---|---|
| [cases/edu-001-free-shipping-threshold-cod.md](cases/edu-001-free-shipping-threshold-cod.md) | **Educational** (`educational: true`, fictional) — shows the template and an E2 case |

**Real cases: pending owner data.** The first real case will come from Growth Marketing OS's own experiments once publishable, verifiable numbers are ready. What's needed for it:

1. One experiment that failed against a rule written before it ran (or honestly marked as having no rule).
2. Its real numbers: baseline and test values, sample size, period, cost, with units — from the store, CRM or analytics export, not from memory.
3. Permission to publish them (rounded or indexed if needed, and labelled as such).
4. A link or file that backs the numbers (screenshot of the export, a public post, or the issue itself) for `evidence_link`.

No real case is invented to fill the bank. Until a real one is published, the only case here is the educational one above.

## How to contribute

**Option 1 — GitHub issue form (no Git needed).** Open a new issue and pick **"Failed experiment"**. The form has every template field and asks you to confirm the numbers are real and publishable. A maintainer turns it into a case file.

**Option 2 — Pull request.**

1. Copy [CASE_TEMPLATE.md](CASE_TEMPLATE.md) to `cases/<id>-<short-name>.md` and fill every field.
2. Run `python3 scripts/build_failed_index.py` from the repo root to regenerate `cases.js` (the data behind the index page).
3. Run `python3 -m unittest tests/test_failed_bank.py`. It checks that `cases.js` is in sync, every case has all fields, and educational cases are tagged.
4. Open the PR and link the evidence.

**What gets accepted:** real numbers you have the right to share, a clear metric definition, at least one alternative explanation, and an honest evidence level. **What doesn't:** invented or "illustrative" numbers presented as real, client names without permission, promotional write-ups, or cases with no metric.

## Related

- [Experiment Coach](../skills/experiment-coach/SKILL.md) — `postmortem` writes most of a case for you; `readout` checks the result against the rule.
- [Growth Strategy](../skills/growth-strategy/SKILL.md) — every experiment it designs ends with a stop line; a stopped test can come here.

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
