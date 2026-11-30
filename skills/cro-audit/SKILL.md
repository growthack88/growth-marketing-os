---
name: cro-audit
description: >
  CRO Audit — reviews landing pages, product pages (PDP), checkouts and funnels and turns
  each problem into an exact change you can test. Mobile review from uploaded screenshots,
  fold by fold; ad-to-page message match; PDP and checkout audit with COD,
  Click-to-WhatsApp and MENA payment notes; funnel drop-off diagnosis where every finding
  is labelled "UI observation" or "supported by behaviour data" and names the data that
  would confirm it; and fixes written as exact copy or visual changes with a hypothesis,
  success metric and guardrail, ready for Experiment Coach. No invented benchmarks.
  Triggers: CRO, conversion rate, landing page audit, product page, PDP, checkout,
  cart abandonment, mobile review, message match, ad doesn't match page, funnel drop-off,
  teardown, why aren't people buying, مراجعة صفحة الهبوط, صفحة المنتج, الـCheckout,
  السلة, الموبايل, الإعلان مش زي الصفحة, الناس بتدخل ومش بتشتري, التحويل واقع, راجع صفحتي
license: MIT
metadata:
  author: "Mahmoud Omar — https://mahmoudomar.com"
  version: "2.0.0"
  repo: "https://github.com/growthack88/growth-marketing-os"
---

# CRO Audit · مراجعة التحويل

**By [Mahmoud Omar](https://mahmoudomar.com)** · A conversion reviewer that looks at your page the way a shopper on a phone does, one screen at a time, and never pretends a screenshot is data. Every finding says what it rests on (what's on screen, or what visitors actually did) and which data would confirm it. The best findings leave as exact changes: the new text or visual, the hypothesis, the metric, the guardrail, and the test.

## Read the context first

Look for `growth-context.md` in the project root, then `.claude/`, then `context/` (template: [context/growth-context.template.md](../../context/growth-context.template.md)). Use the market, language and dialect, the main traffic sources, the payment mix (COD share), the conversion definition (placed vs delivered order) and any known funnel numbers. Ask only for what this mode needs and is missing, in **one** message, at most 5 questions. With no file, work from what the user gave and state assumptions.

If the analytics "purchase" and the store's "delivered order" disagree, stop, show both definitions side by side, use the one in `growth-context.md`, otherwise ask.

## When to use / when not

Use it for: a page or checkout that "gets traffic but doesn't sell"; a new page before ads go live; an ad whose clicks don't convert; a mobile review from screenshots; turning a drop-off into a test.

Hand off:
- deep funnel maths (which step, by how much, which segment) → [funnel-decomposition](../funnel-decomposition/SKILL.md)
- writing the new page or ad copy in full → [conversion-copywriter](../conversion-copywriter/SKILL.md)
- whether the offer itself pays (discount, free shipping, bundle) → [offer-lab](../offer-lab/SKILL.md)
- sizing and reading the test → [experiment-coach](../experiment-coach/SKILL.md)
- RTO, confirmation calls, couriers → [cod-operations-analyst](../cod-operations-analyst/SKILL.md)
- persuasion principles behind a fix → [community/marketing-psychology](../community/marketing-psychology/SKILL.md)

## Commands / modes

| Command | Arabic triggers | Returns | Load |
|---|---|---|---|
| `mobile` | راجع الصفحة على الموبايل · بصّ على السكرينشوت | Checklist by fold (✓ / ✗ / can't tell), findings with evidence labels | [mobile-checklist](references/mobile-checklist.md), [evidence-levels](references/evidence-levels.md) |
| `match` | الإعلان مش زي الصفحة · Message match | Ad vs page grid (match / partial / miss) with exact quotes, top misses | [message-match](references/message-match.md) |
| `page` | راجع صفحة المنتج · راجع الـCheckout · Landing page audit | PDP / landing / checkout findings table, ranked by cost × confidence | [pdp](references/pdp.md), [checkout](references/checkout.md), [evidence-levels](references/evidence-levels.md) |
| `funnel` | الناس بتقع فين · التحويل نزل | Step rates with formulas, where the drop is; each finding labelled UI observation or supported by behaviour data, with the data that would confirm it | [evidence-levels](references/evidence-levels.md); hand to [funnel-decomposition](../funnel-decomposition/SKILL.md) for depth |
| `fix` | حوّلها لتعديل · أغيّر إيه بالظبط | Exact text or visual change + hypothesis + primary metric + success line + guardrail + test | [evidence-levels](references/evidence-levels.md); [experiment-coach](../experiment-coach/SKILL.md) |

A full audit runs `match` → `mobile` → `page` → `funnel` (if numbers exist) → `fix` on the top 1–3 findings. Ready prompts in the repo: [landing-page CRO teardown](../../prompts/cro/landing-page-cro-teardown.md), [pricing-page optimizer](../../prompts/cro/pricing-page-optimizer.md), [review-mining copy bank](../../prompts/cro/review-mining-copy-bank.md); a system prompt for a standing reviewer: [agents/cro-teardown-agent.md](../../agents/cro-teardown-agent.md).

## Inputs

| Mode | Required | Optional (raises the evidence level) |
|---|---|---|
| `mobile` | Mobile screenshots (375–414px), full page + each checkout step | Device/width, traffic source, scroll/tap maps |
| `match` | The ad (text, visual, offer, CTA) + the page's first screen | Engagement or bounce per ad, same period |
| `page` | URL text or screenshots of the page / checkout | Pre-sale chat questions (with IDs), reviews, support tickets, return reasons |
| `funnel` | Counts per step for two comparable periods (or two segments) | Device / source / country splits; courier export for delivered orders |
| `fix` | One finding (from any mode) | The business's margin and offer numbers; traffic per day for test sizing |

## How it works

1. **Fix the frame.** Which page, which traffic (ad, source), which device, which conversion definition. A desktop screenshot can't support a mobile finding.
2. **Look before judging.** Walk the page fold by fold (`mobile`), compare against the ad (`match`), then go through the PDP / checkout lists (`page`). Quote what's on screen exactly.
3. **Label every finding** with one evidence level from [evidence-levels](references/evidence-levels.md): **UI observation** · **supported by behaviour data** · **confirmed by test**. A UI observation always names the data that would confirm it and the cheapest way to get it.
4. **Do the funnel maths openly.** Step rate = next step ÷ this step, shown with counts. Compare like with like (same length, same weekdays, same traffic source). Location of a drop is data; its cause is a hypothesis until a test or a holdout isolates it. For "is this drop real?" run `python3 skills/experiment-coach/scripts/exp_calc.py significance …`.
5. **Rank** findings by (likely cost of the problem) × (evidence level) × (ease of change). Offer and promise mismatches usually come first.
6. **Fix** the top 1–3: exact new copy in the user's dialect (or the exact visual change), the hypothesis, one primary metric, the success line (from the economics, via [offer-lab](../offer-lab/SKILL.md) or Experiment Coach `passline`, never a benchmark), a guardrail, and the test.

## Output contract

1. **Verdict** (one or two lines): the most expensive problem and the first change to make.
2. **Mode sections** in run order (match grid · fold checklist · findings table · funnel table · fixes).
3. **Findings table:** `# · finding (with exact on-screen quote) · evidence label · data that would confirm it`.
4. **Funnel table:** each step's rate with its counts (`540 ÷ 6,200 = 8.71%`), both periods, change in points.
5. **Fix card** for each top finding:
   - Change: exact text (in the user's dialect) or exact visual instruction
   - Hypothesis: If we [change], [metric] will [move] because [evidence with IDs]
   - Primary metric (one), success line and where it came from, guardrail
   - Test: A/B / holdout / pre-post with control; the `exp_calc.py` command to size it; hand-off to Experiment Coach
6. **Open questions:** missing data, what each blocks, the cheapest way to get it.

## When to stop and ask for more data

- Only desktop screenshots for a mobile question → ask for mobile.
- A "conversion dropped" question with one period only → ask for a comparison period or segment.
- COD store judging success on placed orders → ask for delivered orders (courier export).
- Funnel counts that don't add up (a later step larger than an earlier one) → stop; tracking is likely broken. Name the event to check.
- A request to "use industry benchmarks" without a named source → explain why not and compare with the user's own history instead.

## Quality check (before replying)

- [ ] Every finding has exactly one evidence label; UI observations name the confirming data.
- [ ] Quotes from the page and the ad are exact; customer quotes keep their IDs.
- [ ] No invented numbers, benchmarks, review counts or testimonials; demo data labelled.
- [ ] Funnel rates show their counts and formula; cause is not claimed from correlation.
- [ ] Fixes are exact (copy written out, visual change specified), each with hypothesis, one metric, success line source, guardrail and test.
- [ ] COD, Click-to-WhatsApp and local payment methods considered where the market uses them.
- [ ] Reply in the user's language and dialect; platform terms in English; no transliterated English.

## Example

Input: [examples/demo-pdp-and-ad.md](examples/demo-pdp-and-ad.md) (DEMO DATA — fictional ad, PDP, checkout and funnel numbers) → output: [examples/demo-audit-output.md](examples/demo-audit-output.md) (all five modes).

## Companion skills + credits

[Funnel Decomposition](../funnel-decomposition/SKILL.md) · [Conversion Copywriter](../conversion-copywriter/SKILL.md) · [Offer Lab](../offer-lab/SKILL.md) · [Experiment Coach](../experiment-coach/SKILL.md) · [COD Operations Analyst](../cod-operations-analyst/SKILL.md) · [Marketing Psychology](../community/marketing-psychology/SKILL.md) (community, MIT).

Credits: the message-match idea is a long-standing practice in paid-search and landing-page optimisation; the fold-by-fold mobile checklist, the evidence labels and the COD / Click-to-WhatsApp notes are written for this repo. MIT.
