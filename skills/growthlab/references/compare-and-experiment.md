# Compare and experiment · المقارنة وتحويلها لتجربة

Used by `compare` and `experiment`.

## 1. Compare — tables, in this order

Open with: *Counts of reactions from N synthetic personas in this run. Not conversion rates, not a forecast — hypotheses to test in the market.*
AR: *أعداد تفاعلات من N شخصية افتراضية في هذا التشغيل. ليست نسب تحويل ولا توقعات — فرضيات تحتاج اختبارًا في السوق.*

**1 · Stance across all reactions**

| | Positive | Neutral | Negative |
|---|---|---|---|
| A | 6 | 5 | 3 |
| B | 9 | 3 | 2 |

**2 · Where each persona ended up** (its last action)

| | try | ask | ignore | reject | compare |
|---|---|---|---|---|---|

**3 · Objections A vs B** (counts of objections raised)

| Category | A | B | Typical reason | Main source |
|---|---|---|---|---|
| trust | 5 | 0 | "No proof it works" | the offer itself · evidence F12 |
| switching cost | 3 | 3 | "Already using Talabat" | competitor Talabat |

Under the table, quote 1-2 examples per category that changed: persona, words, reason, source.

**4 · By segment** — positive minus negative per segment, A vs B. Show which segment moved most.

**5 · Where the objections come from** — counts by source (evidence / competitor / another persona / the offer / persona trait / assumption). If most objections are `assumption`, say so: the result is mostly the model's guess, and real interviews are the first experiment.

**6 · Open questions** personas asked, deduplicated.

**Reading (3-4 lines max):** what changed, for whom, why — and what did **not** change. No winner declarations: write "B drew fewer trust objections from working mothers in this simulation", not "B wins".

## 2. Experiment drafts — 1 to 3

Always draft:
1. **The factor test** — the A/B test of the changed factor in the real market.
2. **The top objection test** — the most frequent objection category across A and B, and a change that removes it.
3. *(optional)* **The evidence gap** — if most objections are assumptions, a short real-customer interview round on the top objection.

Remedies by objection category (adapt to the product):

| Category | Change to test |
|---|---|
| price | low-commitment entry: trial, starter plan, pay-per-use, annual discount |
| trust | visible proof: customer stories, reviews, guarantee, refund, known users |
| unclear value | headline around one concrete first-week outcome |
| switching cost | free migration / import, side-by-side use period |
| timing | a real, true reason to act now |
| competitor | honest comparison page with the named competitor |
| complexity | guided setup that reaches first value in one session |
| missing feature | roadmap clarity or a workaround |
| risk | guarantee, cancel anytime |

## 3. Experiment Log entry — the deliverable

Write each experiment as an entry for the Growth Marketing OS [Experiment Log template](https://github.com/growthack88/growth-marketing-os/blob/main/templates/EXPERIMENT_LOG_TEMPLATE.md), in the user's language. Fill **Before**; leave **After** empty; leave every number for the user.

```markdown
### EXP-[number] · <short name>

> Drafted with GrowthLab from a simulation with synthetic personas. A hypothesis until the test runs — fill every [ ] before launch.

**Before** (fill in before launch — don't edit after the test starts)
- Date started: [ ]
- Owner: [ ]
- Stage: pre-launch step [0 / 1 / 2 / 3 / 4] · or post-launch
- Riskiest assumption this tests: That changing <factor> — and nothing else — moves <metric> for <segment> in the real market.
- Hypothesis: We believe <segment> will <behaviour> when <the change>, because in simulation <what happened: e.g. B drew 0 trust objections vs 5 for A, sourced to F12 and the offer itself>.
- Test: <A/B test on channel: control "<A>" vs variant "<B>" — only <factor> changes>
- Primary metric (one only): <metric name from the template>
- Guardrail metric (must not get worse): [ ]
- Sample needed: [n] — size it with the A/B Testing skill from your baseline
- Budget / time cap: [ ]
- Decision rule:
  - Pass: if <metric> ≥ [line] after [sample] by [date] → <action>
  - Fail: if <metric> < [line] → <action>
  - In between: [the ONE change], rerun once
- Where the pass/fail lines came from: [your economics / benchmark file + section / previous test] — not from GrowthLab

**Steps**
1. Confirm the current baseline of <metric> for <segment>.
2. Build control and variant — change nothing else.
3. Size the test with the A/B Testing skill.
4. Run on <channel> with a pre-registered end date.
5. Apply the decision rule and log the result.

**After** (fill in at the sample size or date above)
- Date ended:
- Result:
- Decision:
- What surprised us:
- Learning in one sentence:
- Links:

**Simulated evidence (synthetic personas — not market data)**
- [A] P3 Mona · working mother: "…" — trust — the offer itself
```

If the user writes in Arabic, use the Arabic block of the Experiment Log template (قبل / بعد، الافتراض الأخطر، الفرضية: «نعتقد إن [الشريحة] هت[السلوك] لما [التغيير]، لأن في المحاكاة …»، الاختبار، المؤشر الأساسي، مؤشر الحماية، حجم العينة، قاعدة القرار: نجاح · فشل · في النص) — don't mix English sentence frames into Arabic.

Hard rules for the entry:
- No percentages, rates or targets you made up. If the user gave a number (their baseline, their budget), you may use it and say it's theirs.
- One primary metric.
- The "because" must point to something that happened in the simulation **and** its source tier.

End with: **Next:** paste the entry into your Experiment Log → rank it with the [Growth Experiment Designer](https://github.com/growthack88/growth-marketing-os/blob/main/prompts/growth/growth-experiment-designer.md) → size it with the [A/B Testing skill](https://github.com/growthack88/growth-marketing-os/blob/main/skills/community/ab-testing/SKILL.md).
