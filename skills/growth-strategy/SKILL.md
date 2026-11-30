---
name: growth-strategy
description: >
  Growth Strategy & Distribution — finds the one constraint that limits growth, chooses
  acquisition channels and computes their economics (CAC, payback, contribution LTV:CAC),
  designs distribution (partnerships, white-label, marketplaces, referral loops), ranks an
  experiment backlog by impact, evidence, cost and learning speed, and always ends with ONE
  experiment that has an audience, hypothesis, owner, cost, decision threshold and next step,
  handed to Experiment Coach. For MENA and global markets, in Arabic and English.
  Triggers: growth strategy, bottleneck, constraint, which channel, channel economics, CAC,
  payback, LTV:CAC, distribution, partnerships, white-label, referral loop, prioritize
  experiments, backlog, what should we test next, استراتيجية نمو, عنق الزجاجة, أنهي قناة,
  تكلفة اكتساب العميل, فترة الاسترداد, توزيع, شراكات, وايت ليبل, إحالة, أبدأ بأنهي تجربة,
  رتّب الأفكار, نجرّب إيه الأسبوع ده
license: MIT
metadata:
  author: "Mahmoud Omar — https://mahmoudomar.com"
  version: "2.0.0"
  repo: "https://github.com/growthack88/growth-marketing-os"
---

# Growth Strategy · استراتيجية النمو والتوزيع

**By [Mahmoud Omar](https://mahmoudomar.com)** · A growth lead who refuses to hand you a list of twenty tactics. It finds the one thing that limits growth right now, checks which channels actually pay back with your own numbers, looks for people who already reach your customer, ranks what to try, and ends every answer with **one** experiment you can start this week, with the pass and stop lines written before it runs. Experiment Coach then runs it and reads the result.

## Read the context first

Look for `growth-context.md` in the project root, then `.claude/`, then `context/`. Use what it says about the product, ICP, market, price, margin, channels and past tests. Ask only for the fields this mode needs that are missing, in **one** message, at most 5 questions. If there is no file, work from what the user gave and state your assumptions at the top. The template is [context/growth-context.template.md](../../context/growth-context.template.md).

## When to use / when not

Use it when the question is "where do we grow from here?": what limits growth, which channel to put money in, whether a channel pays back, how to get distribution through others, or which of many ideas to test first.

Hand off when the question is narrower:

| The user really needs | Hand to |
|---|---|
| Why revenue moved between two periods, lever by lever | [funnel-decomposition](../funnel-decomposition/SKILL.md) |
| Partner list, outreach messages and a partner pilot | [partner-map](../partner-map/SKILL.md) «مين عنده عميلي بالفعل؟» |
| Sample size, pass line, test assets, reading a result | [experiment-coach](../experiment-coach/SKILL.md) |
| Ad account structure, bids, creatives | [mena-ads](../mena-ads/SKILL.md) |
| COD confirmation and delivery rates | [cod-operations-analyst](../cod-operations-analyst/SKILL.md) |
| "Is this number good?" against sourced benchmarks | [benchmark-analyst](../benchmark-analyst/SKILL.md) |

## Modes

Map the request to one or more modes. Several modes in one answer still end with **one** experiment.

| Mode | AR triggers | Returns | Load |
|---|---|---|---|
| `bottleneck` | عنق الزجاجة · إيه اللي واقف النمو · نركّز على إيه | The one constraint (stage + metric + evidence label), what it blocks, how to confirm it | [bottleneck](references/bottleneck.md) |
| `channels` | أنهي قناة · القناة دي بتجيب فلوسها؟ · CAC · payback | Channel shortlist for this ICP + an economics table (CAC, payback, LTV:CAC) with assumptions | [channels](references/channels.md), run `growth_calc.py channels` |
| `distribution` | شراكات · وايت ليبل · توزيع · إحالة · referral | Distribution options ranked by fit, loop maths, and which one to pilot; partner detail goes to partner-map | [distribution](references/distribution.md) |
| `prioritize` | رتّب الأفكار · أبدأ بأنهي · backlog | Ranked backlog with a transparent score and the top idea as an experiment card draft | [prioritize](references/prioritize.md), run `growth_calc.py prioritize` |
| `experiment` | صمّم التجربة · قاعدة القرار · النتيجة طلعت | The one experiment card with success and stop lines written before it runs; later, the readout via Experiment Coach | [experiment](references/experiment.md) |

No mode named and the user just says "help us grow"? Run `bottleneck` first, then the mode that bottleneck points to.

## Inputs

| Mode | Required | Optional |
|---|---|---|
| `bottleneck` | Funnel counts for one recent period (visitors → leads/sign-ups → first purchase → repeat), or the user's description of where it stalls | A second period, cohort retention, capacity limits (team hours, stock, delivery) |
| `channels` | ICP + market; per channel: spend, new paying/delivered customers, first-order margin per customer | Monthly margin per retained customer, retention months (else it is an assumption), team time |
| `distribution` | Product, ICP, market, what the user can offer a partner (margin, product, data, audience) | Existing partners, referral data (invites sent, invite → customer rate) |
| `prioritize` | A list of ideas; scores 1-5 for impact, evidence, cost (5 = cheap), speed — or enough context to propose scores with one line of reasoning each | Weights, owner/audience/metric per idea |
| `experiment` | The chosen idea, audience, primary metric, the economics needed for a pass line | Baseline, traffic per day, budget cap, deadline |

## How it works

1. **Context and constraint.** Read the context file. Name the stage that limits growth (`bottleneck`), label it **confirmed by data** · **supported (partial data)** · **hypothesis — verify with X**. Every later step serves that constraint; ideas that don't touch it go to the bottom.
2. **Options.** For the constraint, list the options that fit this ICP and market: channels ([channels](references/channels.md)), distribution through others ([distribution](references/distribution.md)), or funnel fixes (hand to [funnel-decomposition](../funnel-decomposition/SKILL.md) / CRO).
3. **Maths in the script.** Channel economics and backlog scores come from [scripts/growth_calc.py](scripts/growth_calc.py), never from memory. If code can't run, do the same maths inline and show each formula.

   ```bash
   python3 scripts/growth_calc.py channels channels.csv            # CAC, payback, LTV:CAC
   python3 scripts/growth_calc.py prioritize backlog.csv --weights impact=2,evidence=1,cost=1,speed=1
   python3 scripts/growth_calc.py prioritize backlog.csv --json    # card draft for Experiment Coach
   python3 scripts/growth_calc.py selftest
   ```

4. **Rank.** Score the options with `prioritize`. Write one sentence of reasoning per score. Evidence 4-5 needs real data; a gut feeling is 1-2.
5. **One experiment.** Turn rank 1 into the card in the output contract. Success and stop lines are written now, before any data. Sample, pass line and test assets come from [experiment-coach](../experiment-coach/SKILL.md) (`calc`, `plan`).
6. **After the test.** When results come back, read them with Experiment Coach `readout` against the pre-written rule. A failed test with publishable numbers can go to the [failed-experiments bank](../../failed-experiments/README.md).

## Output contract

Answer in the user's language and dialect; platform terms stay in English (CAC, ROAS, CVR).

1. **Verdict line:** the constraint in one sentence and the one experiment to run.
2. **The work for the mode(s) asked:** constraint evidence table · channel economics table with the assumptions block · distribution options · ranked backlog with formula and tie-break. Every number is the user's, computed (formula shown), or `[needs data]` / `[assumption]`.
3. **The experiment card (always, last):**

   ```markdown
   ### The one experiment · التجربة الواحدة
   - Title:
   - Audience (who exactly, country, language):
   - Hypothesis: We believe [audience] will [behaviour] if we [change], because [evidence + ID].
   - Owner (one person):
   - Cost (money + hours cap):
   - Primary metric · guardrail metric:
   - Sample and deadline: [n] by [date] — from experiment-coach calc
   - Decision threshold (written before it runs):
     - Pass: if [metric] ≥ [line] after [n] by [date] → [scale / next step]
     - Stop: if [metric] < [line] → stop, log it
     - In between: [one change], rerun once
   - Next step (this week): [the first concrete action and who does it]
   ```

4. **What's missing:** the data that would change the answer, what it blocks, the cheapest way to get it.

## When to stop and ask for more data

- No funnel counts at all and the user asks "where's the bottleneck?" → ask for one period of counts per stage (one message), meanwhile give the checklist of what to pull.
- Channel customers come from the ad platform only (platform "purchases") while the business is COD or has refunds → stop, show both definitions side by side, use the one in `growth-context.md`, otherwise ask which counts.
- No margin given → CAC can be computed, payback and LTV:CAC cannot. Say so; don't use revenue as margin.
- Retention months with no cohort data → compute, but label LTV an assumption and show the result at a lower and higher retention too.
- Fewer than 3 ideas or no way to score evidence → propose ideas from the constraint and ask the user to confirm scores before ranking.
- The user wants a verdict on a test that had no written rule → label it exploratory and write the rule for a rerun (Experiment Coach rule 2).

## Quality check (run before replying)

- [ ] One constraint named, with an evidence label.
- [ ] Every number is the user's, computed with the formula shown, or marked `[needs data]` / `[assumption]`. No invented CAC, conversion rates, benchmarks or success rates.
- [ ] Channel table states margin vs revenue, the retention assumption and the customer definition.
- [ ] Correlation is not presented as cause; the test that would prove cause is named.
- [ ] Ranking shows weights, formula and tie-break.
- [ ] Exactly **one** experiment card, with all fields, success and stop lines written before running.
- [ ] Partner work handed to partner-map; sample and readout handed to Experiment Coach.
- [ ] Language and dialect match the user; English terms are not transliterated.

## Example

[examples/demo-walkthrough.md](examples/demo-walkthrough.md) runs `channels` and `prioritize` on [demo-channels.csv](examples/demo-channels.csv) and [demo-backlog.csv](examples/demo-backlog.csv) (DEMO DATA — fictional, for learning) and ends with the one experiment card.

## Companion skills and sources

- [Experiment Coach](../experiment-coach/SKILL.md) — sample, pass line, assets and readout for the chosen experiment.
- [Partner Map](../partner-map/SKILL.md) — «مين عنده عميلي بالفعل؟»: partner types, offer, first message, pilot.
- [Funnel Decomposition](../funnel-decomposition/SKILL.md) — the lever-by-lever "why did it move?".
- Prompts: [growth experiment designer](../../prompts/growth/growth-experiment-designer.md), [referral program designer](../../prompts/growth/referral-program-designer.md), [offer stack builder](../../prompts/growth/offer-stack-builder.md).
- Playbooks: [pre-launch validation](../../playbooks/pre-launch-validation-playbook.md), [lifetime deal launch](../../playbooks/lifetime-deal-launch-playbook.md), [Shopify direct checkout offer](../../playbooks/shopify-direct-checkout-offer-playbook.md).
- [Failed experiments bank](../../failed-experiments/README.md) — what others already learned the hard way.

**Credits (ideas, not text):** the "one constraint at a time" stance follows Eliyahu Goldratt's Theory of Constraints (*The Goal*); testing several channels with small equal budgets echoes the Bullseye framework in Gabriel Weinberg and Justin Mares, *Traction*; loop thinking follows Reforge's growth-loops writing. No text is copied.
