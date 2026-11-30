# `apply` — from evidence to a change in the offer, the ad and the page

Goal: one decision, fully traced. The output has six links, in this order, and each link points to the one before it.

| # | Link | Must contain |
|---|---|---|
| 1 | **Evidence** | The evidence table (script counts + corrected counts), denominator, sources |
| 2 | **Objection** | The top objection after correction, every supporting quote ID, 2–3 verbatim quotes with IDs, the most affected segment, label |
| 3 | **Selling angle** | One sentence that answers the objection for that segment, in the customer's words (IDs) |
| 4 | **Ad copy** | Primary text + headline in the user's dialect (and English if asked), only claims that are true today. Creative depth: [mena-ads](../../mena-ads/SKILL.md) `copy` / `creative` |
| 5 | **Page edit** | Exact before/after text for the product page section that should answer the objection. Full audit: [cro-audit](../../cro-audit/SKILL.md) |
| 6 | **Test card** | Hypothesis, primary metric, guardrail, decision rule, sample size and duration from `exp_calc.py ab` ([experiment-coach](../../experiment-coach/SKILL.md)) |

## Rules

- **One change.** Pick the single change that answers the top objection. List others as "next", don't bundle them into the test.
- **Offer changes cost money.** Open-box delivery, free returns, a longer guarantee: mark **proposal — confirm cost and feasibility with operations** and add the cost line as `[needs data]`.
- **No claims that aren't true yet.** If the ad promises "open it before you pay", the courier must allow it before the ad runs. Write the dependency next to the copy.
- **COD metric honesty.** For cash-on-delivery stores the primary metric is **delivered orders per session** (or per visitor), not placed orders; a page that adds orders that get refused at the door is not a win. Placed-order rate and refusal rate are secondary or guardrails.
- **Sample size is computed, not guessed.** Run `python3 skills/experiment-coach/scripts/exp_calc.py ab --baseline <rate> --mde <relative %> --relative --daily-visitors <n>` and paste the command and output. Baseline comes from the user's numbers; if missing, write `[needs data]` and list the three numbers needed.
- **The decision rule is written before the test:**
  > If [primary] ≥ [pass] after [n per arm] and [guardrail] holds → keep. If < [fail] → revert. In between → one change, rerun once.

## Template

```
## Link 1 — Evidence
<evidence table>
## Link 2 — Objection
<tag> — <n> of <N> rows (<share>) — IDs … — label
Quotes: R-… «…» · R-… «…»
Most affected segment: …
## Link 3 — Selling angle
…
## Link 4 — Ad copy
AR (dialect) … / EN …  · depends on: …
## Link 5 — Page edit
Section: … · Before: «…» · After: «…»
## Link 6 — Test card
Hypothesis · Primary metric · Guardrail · Decision rule · Sample size (command + output) · Duration
```
