---
name: offer-lab
description: >
  Offer Lab — compares offers by the money they leave per 100 visits, not by orders:
  discounts (% or amount), free shipping (all orders or over a threshold), bundles,
  prepaid incentives and price changes. COD-aware: delivery / RTO rate, shipping paid on
  returned orders and payment or collection fees all change the margin. Gives the
  break-even CVR (how much conversion must rise for the offer to pay for itself) and,
  for threshold and bundle offers, the break-even AOV. Hands the chosen offer to
  Experiment Coach as a ready A/B card with the exact sample-size command.
  Triggers: offer, discount, free shipping, bundle, BOGO, pricing, price test, AOV,
  break-even, margin, COD, RTO, prepaid discount, which offer is better, عرض, خصم,
  شحن مجاني, باقة, Bundle, اشتري 2, تسعير, هامش الربح, نقطة التعادل, الدفع عند الاستلام,
  المرتجع, خصم ولا شحن مجاني؟, أنهي عرض أكسب؟
license: MIT
metadata:
  author: "Mahmoud Omar — https://mahmoudomar.com"
  version: "2.0.0"
  repo: "https://github.com/growthack88/growth-marketing-os"
---

# Offer Lab · معمل العروض

**By [Mahmoud Omar](https://mahmoudomar.com)** · Before you run a discount, free shipping or a bundle, Offer Lab tells you what it does to the money left per 100 visits, and the exact conversion rate the offer needs to pay for itself. It counts what most offer decisions forget: shipping paid on orders that come back, COD collection fees, and the buyers who would have paid full price anyway. Then it turns the best candidate into an experiment with a written decision rule.

## Read the context first

Look for `growth-context.md` in the project root, then `.claude/`, then `context/` (template: [context/growth-context.template.md](../../context/growth-context.template.md)). Use its currency, prices, product cost, shipping, payment mix (COD share), return/RTO rate and its definition of a conversion (placed order vs delivered order). Ask only for the fields this task needs that are missing, in **one** message, at most 5 questions. If there is no file, work from what the user gave and list your assumptions.

If the user's "conversion" is a platform purchase and the store counts delivered orders, stop and show both definitions side by side; use the one in `growth-context.md`, otherwise ask.

## When to use / when not

Use it to: compare 2–4 offers; check whether a planned sale pays; pick a free-shipping threshold; price a bundle; decide whether a prepaid incentive is worth it in a COD market; turn an offer idea into an A/B test.

Hand off:
- the page that presents the offer → [cro-audit](../cro-audit/SKILL.md) (`page`, `fix`)
- the offer copy and headline → [conversion-copywriter](../conversion-copywriter/SKILL.md)
- running and reading the test → [experiment-coach](../experiment-coach/SKILL.md)
- where the funnel leaks before any offer → [funnel-decomposition](../funnel-decomposition/SKILL.md)
- confirmation calls, RTO causes, courier mix → [cod-operations-analyst](../cod-operations-analyst/SKILL.md)
- framing and anchoring → [community/marketing-psychology](../community/marketing-psychology/SKILL.md)

## Commands / modes

| Command | Arabic triggers | Returns | Load |
|---|---|---|---|
| `compare` | قارن العروض · خصم ولا شحن مجاني · أنهي عرض أكسب | Table per 100 visits, winner at the stated CVRs, break-even CVR and AOV per offer | [formulas](references/formulas.md), run [scripts/offer_calc.py](scripts/offer_calc.py) |
| `design` | صمّم عرض · أعمل Bundle إزاي · أحط حد الشحن المجاني كام | 2–4 candidate offers built from the user's numbers, then `compare` on them | [offer-design](references/offer-design.md), [formulas](references/formulas.md) |
| `threshold` | حد الشحن المجاني | Candidate thresholds from the order-value distribution + break-even AOV for each | [offer-design §3](references/offer-design.md) |
| `cod` | الدفع عند الاستلام · المرتجع بياكل الربح · خصم الدفع المقدم | The same comparison with RTO per offer, prepaid incentive as its own offer | [offer-design §2](references/offer-design.md) |
| `experiment` | جهّز التجربة · اختبر العرض | Experiment Coach card + the exact `exp_calc.py ab` command | run `offer_calc.py experiment`; [experiment-coach](../experiment-coach/SKILL.md) |

Web version for non-technical users: [tools/offer-compare/index.html](../../tools/offer-compare/index.html) («خصم ولا شحن مجاني ولا Bundle؟»), same maths, shareable scenario link.

## Inputs

**Required for `compare`:** price per unit, product cost per unit, shipping cost per order, CVR, and at least one offer.
**Strongly advised:** shipping fee charged to the customer, payment / COD fee %, return / RTO rate and cost per returned order (in COD markets these decide the answer), units per order.
**Optional:** ad cost per visit; per offer: expected CVR, return rate, payment fee.
**Per offer type:** discount → percent or amount; free shipping → threshold + share of orders that reach it (assumption until measured); bundle → units, bundle price, attach rate (assumption until measured).
**For `threshold`:** the order-value distribution (export of order totals), not just AOV.

## How it works

1. **Lock the definitions.** Conversion = placed orders ÷ visits. Return rate = placed orders that never become kept revenue. Say which data each number came from.
2. **Build the offers** in the script's terms (see [formulas §3](references/formulas.md)). Anything the user did not measure (attach rate, qualify share, offer CVR) is labelled `[assumption]`.
3. **Run the maths.** If code can run: `python3 skills/offer-lab/scripts/offer_calc.py compare … --json`. If not, compute by hand with [formulas](references/formulas.md) and show every step.
4. **Read the break-even lines, not just the winner.** At today's CVR a discount always loses; the real question is whether the needed lift is plausible and testable.
5. **Size the test.** `offer_calc.py experiment` prints the card and the `exp_calc.py ab` command. Run it. If the test needs more than ~6 weeks of traffic, say so and propose a cheaper proof (test the riskiest assumption directly: e.g. a prepaid incentive on one channel with RTO tracked per cohort, or a threshold shown to a share of traffic for a fixed period with a holdout).

```bash
python3 skills/offer-lab/scripts/offer_calc.py compare --file skills/offer-lab/examples/cod-store-offers.json
python3 skills/offer-lab/scripts/offer_calc.py compare --price 300 --product-cost 120 --shipping-cost 40 \
  --shipping-fee 30 --payment-fee 2% --return-rate 20% --return-cost 25 --cvr 2% \
  --offer "discount percent=10%" --offer "bundle units=2 price=500 attach=30%" --json
python3 skills/offer-lab/scripts/offer_calc.py experiment --file scenario.json --offer-index 0 --daily-visitors 800
python3 skills/offer-lab/scripts/offer_calc.py selftest
```

## Output contract

1. **Verdict first** (one line): which offer to test, or "don't run an offer; fix X first".
2. **Assumptions box:** every input with its source (user data · computed · `[assumption]`), currency and unit.
3. **Results table per 100 visits:** offer · CVR (assumed or measured) · margin per order · orders · contribution per 100 visits · vs today · break-even CVR · lift needed; break-even AOV for threshold and bundle offers.
4. **Break-even lines in words:** "10% off pays for itself only if CVR reaches 2.50% (today 2.00%)." Offers with no break-even are named as such.
5. **Sensitivity** whenever an assumed share drives the answer (attach rate, qualify share, RTO): show it at the user's low / mid / high guess.
6. **The experiment:** the Experiment Coach card with the decision rule box and the exact `exp_calc.py` command (or why no A/B is feasible and the cheaper proof).
7. **Labels:** each finding is **confirmed by data**, **supported (partial data)** or **hypothesis — verify with X**.

## When to stop and ask for more data

- No product cost or margin → stop; every answer depends on it.
- COD store without a return / RTO rate → ask; meanwhile show results at the user's low and high guess, labelled.
- "Conversion" definition unclear (platform purchase vs placed vs delivered) → stop and show both.
- A threshold decision without the order-value distribution → ask for it; AOV alone hides the shape.
- An offer CVR "from a benchmark" without a named source → refuse the number; use break-even CVR instead.

## Quality check (before replying)

- [ ] Every number has a unit and a source; no invented lifts, attach rates or benchmarks.
- [ ] Return / RTO handled: shipping charged on returned orders, revenue only on delivered.
- [ ] Break-even shown for every offer; "no break-even" stated plainly where margin ≤ 0.
- [ ] Assumed CVRs flagged; the winner is called "at these assumptions" if it rests on one.
- [ ] One experiment proposed with its decision rule and sample size (or why not feasible).
- [ ] Offer is honest: real "was" prices, real deadlines, thresholds visible before checkout.
- [ ] Reply in the user's language and dialect; platform terms in English.

## Example

[examples/cod-store-offers.json](examples/cod-store-offers.json) (DEMO DATA — fictional) → [compare output](examples/cod-store-offers.output.txt) and [experiment card](examples/cod-store-offers.experiment.md). The hand-checked numbers are in [formulas §5](references/formulas.md).

## Companion skills + credits

[Experiment Coach](../experiment-coach/SKILL.md) · [CRO Audit](../cro-audit/SKILL.md) · [Conversion Copywriter](../conversion-copywriter/SKILL.md) · [Funnel Decomposition](../funnel-decomposition/SKILL.md) · [COD Operations Analyst](../cod-operations-analyst/SKILL.md) · [Marketing Psychology](../community/marketing-psychology/SKILL.md) (community, MIT).

Credits: contribution-margin and break-even analysis are standard managerial-accounting methods; the per-100-visits framing and COD handling are written for this repo. MIT.
