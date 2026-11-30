# Mode `prioritize` — rank the backlog

A backlog ranked by excitement wastes months. This mode ranks ideas by four things that decide whether a test is worth running now, with a score anyone can recompute.

## 1 · Score each idea 1-5

| Criterion | 1 | 3 | 5 |
|---|---|---|---|
| **impact** — effect on the constraint metric if it works | touches a stage that isn't the constraint | moves the constraint a little | goes straight at the constraint |
| **evidence** — what supports the idea today | gut feeling | a few customer quotes or one past signal | the user's own data, repeated quotes with IDs, or a past test |
| **cost** — money + team time (5 = cheap) | weeks of build or a large budget | days, moderate budget | hours, almost no budget |
| **speed** — how fast we learn the answer | months | a few weeks | days |

Write one sentence of reasoning per score. Evidence 4-5 needs something you can point to (row, quote ID, test name). Ideas that don't touch the constraint get impact 1-2 whatever they look like.

## 2 · Run the script

CSV columns: `idea,impact,evidence,cost,speed` and optionally `audience,hypothesis,owner,metric,cost_note`.

```bash
python3 scripts/growth_calc.py prioritize backlog.csv                       # default weights 2,1,1,1
python3 scripts/growth_calc.py prioritize backlog.csv --weights impact=3,evidence=2,cost=1,speed=1
python3 scripts/growth_calc.py prioritize backlog.csv --json                # ranked list + card draft
```

- **Score** = (w_impact × impact + w_evidence × evidence + w_cost × cost + w_speed × speed) ÷ (sum of weights). It stays on the 1-5 scale.
- **Default weights** impact 2, evidence 1, cost 1, speed 1: impact counts double because a cheap test on the wrong stage teaches nothing useful. Change them when the situation calls for it (little cash → raise cost; a launch date → raise speed) and say why.
- **Tie-break (deterministic):** equal scores are compared with exact fractions, then ordered by higher impact, then higher evidence, then higher speed, then cheaper, then the earlier row in the file. Tied rows are marked `=`.

Hand-checked case (weights 2,1,1,1): A = (2×5 + 2 + 2 + 2) ÷ 5 = 3.2, B = (2×3 + 4 + 4 + 4) ÷ 5 = 3.6, C = (2×4 + 3 + 3 + 2) ÷ 5 = 3.2. Order: B, then A (tie with C broken by impact 5 > 4), then C.

## 3 · Why not ICE alone?

ICE (impact, confidence, ease) works, and Experiment Coach uses it for quick backlogs. This mode splits ease into **cost** and **speed** because a cheap test that takes three months to read blocks the next decision, and it renames confidence to **evidence** so the score asks "what do we have?" rather than "how do we feel?". The [growth experiment designer prompt](../../../prompts/growth/growth-experiment-designer.md) gives the same discipline for a chat without the script.

## 4 · Output

The ranked table (score, the four inputs, `=` for ties), the formula and weights, the tie-break line, and the **experiment card draft** for rank 1. The draft has every field Experiment Coach needs: title, audience, hypothesis, owner, cost, primary metric, guardrail metric, sample, deadline, decision threshold (pass / fail / in between), next step, and why this one. Fields the backlog didn't give stay as `[brackets]` — fill them, don't invent them. Then continue in [experiment](experiment.md).
