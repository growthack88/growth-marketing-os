> DEMO DATA — fictional, for learning. Output of: `python3 skills/offer-lab/scripts/offer_calc.py experiment --file skills/offer-lab/examples/cod-store-offers.json --offer-index 3 --daily-visitors 800`

### EXP-[number] · Offer test: Prepaid 5% off vs today

**Before**
- Stage: post-launch
- Riskiest assumption this tests: the return / RTO rate really moves from 20.00% to 8.00% with 'Prepaid 5% off'
- Hypothesis: We believe 'Prepaid 5% off' keeps conversion at or above 1.81% (today 2.00%) while raising money per order, because [reason].
- Test: A/B on the same traffic. A = today's offer, B = 'Prepaid 5% off'. One change only.
- Primary metric (one only): contribution per 100 visits (EGP), read as CVR against the break-even line
- Guardrail metric: delivery / return rate (today 20.00% returned) and AOV (today 300.00 EGP)
- Sample needed: run `python3 skills/experiment-coach/scripts/exp_calc.py ab --baseline 0.02 --mde 0.0019108 --daily-visitors 800`
- Decision rule:
  - Pass: if B's CVR ≥ 1.81% at the full sample AND the return rate does not rise → roll out 'Prepaid 5% off'
  - Fail: if B's CVR < 1.81% → keep today's offer
  - In between (interval crosses the line): one change, rerun once
- Where the lines came from: offer_calc.py — break-even CVR = 2.00% × 117.72 ÷ 130.16 = 1.81%

Prompt for Experiment Coach:
  "Plan an A/B test: today's CVR 2.00%, offer 'Prepaid 5% off' needs 1.81% to break even (margin per order 117.72 → 130.16 EGP). Size the sample, set the decision rule and the return-rate guardrail."
