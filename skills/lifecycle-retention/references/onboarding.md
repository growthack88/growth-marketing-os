# Onboarding review and the activation event (`onboarding`)

## 1 · Review the path to first value

Write the steps from sign-up (or first order) to the first moment the customer gets what they came for. For each step note: what the user must do, what can stop them, how many people reach it (if tracked).

| Check | Question |
|---|---|
| First value named | What is the outcome the customer bought? (an invoice sent, a first lesson finished, a product used) |
| Steps before value | Which steps are required for value, and which are only nice for us (profile, survey, tour)? Move the second kind after value. |
| Time to value | Median and p75 days from sign-up to first value (`ttv`). Most value usually lands in the first days; check where the curve flattens. |
| Stalled users | Who signed up but has not reached value by the p75 day? What do they have in common (source, plan, device)? |
| Messages | Which message goes out at each step, on which channel (see [channels](channels.md))? Does it stop once value is reached? |

Deep dive on screens, checklists and empty states: [Onboarding CRO](../../community/onboarding/SKILL.md) (community, MIT).

## 2 · Define a candidate activation event

A good candidate is:
- **a behaviour**, not a page view (sent, created, invited, used twice),
- **early** (most users who will do it do it within the first days),
- **tied to the value the customer pays for**,
- **countable from your own data** with a date.

Write it as: *"[action] [count] within [N] days of sign-up"*. N comes from the time-to-value distribution (around the p75–p90 day), not from a benchmark.

## 3 · Validate it — two steps, in this order

**Step A — correlation check (cheap, uses existing data).** Run `retention.py activation` and compare D30 retention (or the retention metric in `growth-context.md`) for activated vs not activated. A large gap makes the event a *candidate*. It does not prove the event causes retention.

> Correlation: activated users retain [x] vs [y]. Likely confounder: intent — people who came with a real job to do both activate and stay. Test that would prove cause: a randomised onboarding change that pushes users to the event, D30 read by assignment.

Compare a few candidates the same way. Prefer the one with the clearest gap **and** a size you can move.

**Step B — causal test (holdout).** Randomly assign new sign-ups to the current onboarding or to a change designed to push them to the event. Read retention by **assignment** (everyone in the treated arm counts, activated or not). The `activation` command sizes it:

- per arm n = (z₁₋α/₂·√(2p̄(1−p̄)) + z₁₋β·√(p1(1−p1)+p2(1−p2)))² ÷ (p2−p1)²
- with holdout share h: total N = n × (1/h + 1/(1−h)) ÷ 2
- upper bound on the lift you can expect: activation lift × observed gap (only if the whole gap were causal)

If the test is out of reach at your volume, say so plainly and use the cheaper route: interviews with retained vs churned users about week one, a test on the activation rate itself (leading metric) with retention as a guardrail, and a directional holdout kept running.

## 4 · Output

Event definition · numbers table with labels · the correlation box · test size and weeks · the decision rule · the messages that change. Worked example: [subscription example](../examples/subscription/README.md).
