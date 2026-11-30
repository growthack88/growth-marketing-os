# Mode `experiment` — the one experiment, handed to Experiment Coach

Every answer from this skill ends here: **one** experiment, written so that anyone on the team could run it and anyone could judge the result, because the lines were set before the data existed.

## 1 · Fill the card

Start from the `prioritize` card draft (`growth_calc.py prioritize --json` → `experiment_card_draft`) or write it directly.

| Field | Rule |
|---|---|
| Title | The change, in plain words |
| Audience | Who exactly: segment, country, language/dialect, new vs existing |
| Hypothesis | We believe [audience] will [behaviour] if we [change], because [evidence + ID]. No numbers invented into it |
| Owner | One named person, not "the team" |
| Cost | Money cap + hours cap |
| Primary metric | One. A behaviour that pays (delivered orders, paid sign-ups), not a vanity metric |
| Guardrail metric | What must not get worse (margin per order, refund rate, lead quality) |
| Sample and deadline | From Experiment Coach `calc` (`ab`, `precision`, `budget`); the deadline holds whatever the result |
| Decision threshold | Pass / stop / in-between lines, from the user's economics (`calc passline`), written now |
| Next step | The first action this week and who does it |

## 2 · Hand to Experiment Coach

Use [experiment-coach](../../experiment-coach/SKILL.md):

- `calc` for the pass line, sample and budget — show the maths.
- `plan` for the full log entry (the **Before** block), or the GrowthLab JSON if the user wants it.
- `smoke-test`, `fakedoor` or `presale` when the experiment is a pre-launch step; their honest-test rules apply (no fake scarcity, refundable pre-sales).

The decision rule goes in a box:

> If [metric] ≥ [pass] after [n] by [date] → [next step]. If < [stop] → stop and log. In between → [one change], rerun once.

## 3 · Later: read the result

When results arrive, use Experiment Coach `readout` against the pre-written rule (SRM check for A/B, no peeking-and-stopping). Results brought without a written rule are *exploratory* and get a rule for the rerun.

Then decide with the strategy in mind:

- **Pass** → scale in a step and re-run `channels` with the new numbers (marginal CAC can rise with spend).
- **Stop** → log it with Experiment Coach `postmortem`. If the numbers are real and publishable, offer to add it to the [failed-experiments bank](../../../failed-experiments/README.md) so others inherit the learning. Then go back to `prioritize` with the next idea.
- **In between** → one change, one rerun. No third run.
