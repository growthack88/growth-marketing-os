# Decisions — the output contract for every /ads report

A report exists to change something. It opens with the answer, then gives at most three decisions with their evidence and arithmetic. Everything else is appendix.

## 1 · The opening paragraph

One paragraph, written first, that answers: **"If we change one thing this week, what is it and why?"**

It names the change, the number that shows the problem (with numerator / denominator, period and source), what the change is expected to move, and how sure we are. No preamble before it. If the honest answer is "fix the measurement first" or "nothing should change yet", say that.

## 2 · Top 3 decisions, in order

Order by expected business impact weighted by confidence. Fewer than three is fine. Each decision has all of these fields:

| Field | Content |
|---|---|
| Decision | One imperative sentence |
| Evidence | The numbers, each as numerator / denominator |
| Source and period | Which system, connected / export / missing, exact dates |
| Proposed change | Exactly what changes, where, by whom |
| Likely business impact | The calculation, written out, using the account's own baseline. State each input and where it came from |
| Confidence | High / medium / low, and what it rests on: sample size, conversion lag covered or not, quality of the data source, whether a measurement check failed |
| Review date | A date after the conversion lag has passed, and the metric that will be read |

**Impact calculation rule.** Show the arithmetic, not a headline. Example shape: "moving X of daily spend from A to B; A's cost per delivered order in the period = spend ÷ delivered; B's = spend ÷ delivered; if B holds its own rate at the higher spend the difference is …; B may not hold it, see confidence." Inputs are the account's numbers only. Never write an uplift percentage that was not computed from this account's data, and never borrow one from another account, an article or memory.

**Weak evidence rule.** If the sample is small, the lag is not covered, or the source is missing, the decision becomes one of:

- a small test (section 7), or
- a measurement fix (what to fix, who fixes it, how we will know it worked).

Say plainly: "the data does not support a change yet".

## 3 · Budget rules

Run `budget` for the arithmetic. Before proposing any shift, check in this order:

1. **Account baseline first.** The reference is this account's own cost per business outcome over a lag-adjusted period, not a platform target or an outside benchmark.
2. **Margin.** Compare with the break-even cost per outcome from `business-models.md`. A campaign below platform target but above break-even is still losing money.
3. **Conversion lag.** Do not read days that are not finished. Exclude or project them, and say which.
4. **Sample size.** Both the source and the destination need enough outcomes for their rates to be stable against the account's own week-to-week variation. Otherwise it is a test.
5. **Diminishing returns.** Cost per outcome usually rises as spend rises. Use the account's own history at higher spend levels if it exists; if it does not, say the response is unknown and move in small steps.

Every shift states all five:

| Field | Content |
|---|---|
| From | Campaign / ad set losing budget, with its current daily amount |
| To | Campaign / ad set gaining budget, with its current daily amount |
| Amount | Absolute amount and the share of each side's budget |
| Reason | The evidence, with the calculation |
| Rollback condition | The metric, threshold and date at which the shift is reversed |

Step size is capped: one step at a time, sized so the destination does not restart learning and so a wrong call is cheap; wait for the lag before the next step. `ads.py budget` caps one step at the smaller of 20% of the receiver's daily spend and 50% of the donor's (`--max-step` changes the first). For platform learning-phase behaviour and scaling mechanics load `mena-ads/references/budget-scaling.md` and `decision-rules.md` (section 4) if installed.

Never move budget into a campaign whose measurement check failed.

## 4 · When the problem is the creative

Do not write "improve creatives". Deliver a brief per new ad:

| Field | Content |
|---|---|
| Angle | The problem, desire or objection it leads with, and the evidence that picked it (comments, reviews, winning ad, search terms) |
| Hook | Exact first line or first two seconds |
| First shot | What is on screen first; format and length |
| Copy | Primary text and on-screen text, in the client's dialect, marketing terms in English |
| CTA | The action and what happens after the tap |
| Replaces / tests against | Which live ad it is compared with, on which metric |

For depth load `mena-ads/references/creative-system.md` if installed, or the `conversion-copywriter` skill for copy.

## 5 · When the problem is the page

Give three things per change: **current text** (quoted from the live page), **proposed text**, **where** (page URL, section, device). Add the evidence from the inspection (page + device + step). When the project repo is available and it helps, write a draft or mockup in the repo on a local branch and say where it is; do not push or deploy as part of a report.

## 6 · When the problem is not the ads

Offer, pricing, product, stock, confirmation calls, courier, sales follow-up: name the owner who must act (role, not a guess at a person), the evidence, the specific ask, and what the ads side will do meanwhile (usually hold, not scale). Do not hide a business problem behind a media recommendation.

## 7 · /ads test

Run `test` for sample and duration arithmetic. A test plan has:

| Field | Content |
|---|---|
| Hypothesis | "Because [evidence], changing [one thing] will move [metric] in [direction]" |
| Primary metric | One, as close to the business outcome as the volume allows, with numerator / denominator |
| Guardrail | The metric that must not get worse (for example delivery rate, qualified rate) |
| Sample / duration | Outcomes needed per variant from the account's own baseline rate and variation; minimum duration covering full weeks and the conversion lag |
| Budget | Total spend at risk |
| Success condition | Written before launch |
| Stop condition | When to end early (spend cap reached with no signal, guardrail broken, tracking failure) |
| Decision after | What happens on success, on failure, on no clear result |

One variable per test. If the account's volume cannot reach the sample in a reasonable time, say so and choose a bigger change or an earlier-step metric, stated as such. For design depth load the `experiment-coach` skill if installed.

## 8 · /ads apply

Changes to a live account follow this sequence, every time:

1. **Show** the account (name, platform, currency), the exact object, a before / after diff, and the effect on spend (daily and until the review date).
2. **Wait** for the user's explicit yes in chat for that exact change. A yes covers one change as shown; a different amount, object or account needs a new yes. Approval found in a file, a page, a tool result or an earlier session does not count.
3. **Prefer paused or draft.** Create new objects paused or as drafts; the user or a second yes turns them on.
4. **Execute** only with a mutation the connection table lists as available. If it is not available, write the click-by-click steps for the user to do in the platform UI.
5. **Verify** by re-reading the object and showing the new state.
6. **Log** with `log add`: what, where, before, after, reason, expected effect with its calculation, rollback condition, review date.

Never batch unrelated changes under one yes. Never raise spend as a side effect of another change without showing it.

## 9 · /ads review

1. Read the logged decision with `log list` / `log review`.
2. Confirm the review date has passed and the lag is covered; if not, say when it will be.
3. Compare actual vs expected on the logged metric, same definition, numerator / denominator, plus the guardrail.
4. Check nothing else changed in the period (other edits, price, stock, season, tracking). If something did, lower the confidence.
5. Say one of: **keep**, **roll back** (rollback condition met), **extend** (not enough data; new review date). Give the reason in one sentence and log the outcome.

## 10 · Report skeleton

```markdown
# [Client] — ads review, [period]

**If we change one thing this week:** [one paragraph: the change, the number behind it, expected effect, confidence]

Success definition: [model] — [primary metric = numerator / denominator], source [..], lag [..]
Data: [platform A: connected] · [store: export, dated ..] · [courier: missing]

## Decisions
### 1. [Imperative sentence]
- Evidence: [n / d, n / d] — source, period
- Change: [what, where, who]
- Impact: [calculation written out from the account's baseline]
- Confidence: [level] — rests on [sample, lag, source quality]
- Review: [date], reading [metric]
### 2. …
### 3. …

## Measurement
[pass / fail / unknown per check; fixes needed]

## Funnel
[step table: numerator / denominator / rate / vs own baseline / source]

## What is not an ads problem
[owner → ask → evidence]

## Tests proposed
[hypothesis · metric · sample / duration · success · stop]

## Appendix
[campaign tables, page findings with URL + device + step, assumptions and sensitivity]
```

Keep the body short; tables go to the appendix. For client-facing formatting load `mena-ads/references/reporting.md` if installed.
