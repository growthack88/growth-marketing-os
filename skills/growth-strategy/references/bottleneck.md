# Mode `bottleneck` — find the one constraint

A business grows only as fast as its narrowest stage. Fixing anything else feels productive and changes nothing. This mode names that stage, labels how sure we are, and says how to confirm it.

## 1 · Lay out the stages for this business

| Business type | Stages (count each one for the same period) |
|---|---|
| E-commerce (COD or prepaid) | sessions → add to cart → orders placed → orders confirmed → orders **delivered** → second delivered order within 60/90 days |
| SaaS / app | visitors → sign-ups → activated (did the aha action) → paid → still paying at month 2-3 |
| Digital product / course | visitors → leads → buyers → completed / used → bought again or referred |
| Services / B2B | target accounts → conversations → qualified calls → proposals → won → renewed / expanded |

Use the user's own definitions from `growth-context.md`. If the store says "order" and the ad platform says "purchase", show both side by side and pick the one in the context file (evidence rules).

## 2 · Find the narrowest stage

Work through these checks in order and stop at the first that clearly holds:

1. **Capacity before demand.** Can the business serve more customers this month (stock, delivery, team hours, cash)? If not, the constraint is capacity, and more traffic makes it worse.
2. **Retention before acquisition.** If most customers don't come back or cancel early (compare the user's own cohort numbers to their payback need), acquisition money leaks out. The constraint is retention or activation.
3. **Conversion vs. traffic.** Compare each stage-to-stage rate with the user's **own** earlier period, or with a pass line from their economics (`experiment-coach` `calc passline`). The stage whose rate dropped most, or that sits furthest below the line it needs, is the candidate.
4. **Traffic.** Only when the funnel converts at a rate that pays back and capacity is free is the constraint "not enough of the right people" — then go to `channels` and `distribution`.

Do not compare to "industry average" conversion rates unless a sourced number is available through [benchmark-analyst](../../benchmark-analyst/SKILL.md); even then it is a labelled sanity check, never the verdict.

## 3 · Label and confirm

| Label | When | Confirm with |
|---|---|---|
| **confirmed by data** | Counts for every stage, same period, same definitions, and one stage clearly worse than both the earlier period and the need | — |
| **supported (partial data)** | Some stages missing, or one period only | The missing counts; a second period |
| **hypothesis — verify with X** | User's description only | Name X: an export, 5 customer calls, a session-recording review, a holdout |

A drop that coincides with something else (a price change, an ad budget cut, Ramadan) is correlation. Name the test that would show cause: a holdout, an A/B test, or a pre/post comparison with a control group or market.

## 4 · Output

```markdown
**Constraint:** [stage] — [metric] is [value] vs [earlier value / needed line] ([label])
**What it blocks:** [why fixing anything else won't grow the business now]
**Confirm it by:** [the cheapest check]
**Hand-off:** [funnel-decomposition for the lever split / channels / distribution / CRO]
```

For the lever-by-lever "why did revenue move?", hand to [funnel-decomposition](../../funnel-decomposition/SKILL.md). The answer still ends with the one experiment card (see [experiment](experiment.md)).
