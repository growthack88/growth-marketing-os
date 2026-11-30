---
name: partner-map
description: >
  Partner Map «مين عنده عميلي بالفعل؟» — finds who already reaches your customer and turns
  them into a distribution channel. From your product, ICP, market and resources it returns
  three partner types, why each already reaches the customer, the mutual benefit, an offer
  that fits, a first message in Arabic and English, and the smallest pilot that tests the
  channel with a written decision rule. Covers referral partners, co-marketing, bundles,
  white-label and resellers, communities, institutions and marketplaces, for MENA and global
  markets. No invented conversion rates: partner results stay hypotheses until a pilot shows them.
  Triggers: partners, partnerships, who already has my customer, white-label, reseller,
  affiliate, co-marketing, distribution partner, partner outreach, partner pilot, مين عنده
  عميلي بالفعل, شراكات, شريك توزيع, وايت ليبل, موزع, أفلييت, تسويق مشترك, رسالة لشريك,
  أجرّب شراكة
license: MIT
metadata:
  author: "Mahmoud Omar — https://mahmoudomar.com"
  version: "2.0.0"
  repo: "https://github.com/growthack88/growth-marketing-os"
---

# Partner Map · مين عنده عميلي بالفعل؟

**By [Mahmoud Omar](https://mahmoudomar.com)** · Somebody already talks to your customer every week: a supplier, a tool, a community, a consultant, a school. This skill finds three kinds of them, explains why they would care, writes the offer and the first message, and designs the smallest pilot that tells you whether the channel works — with the pass and stop lines written before anyone signs anything.

## Read the context first

Look for `growth-context.md` in the project root, then `.claude/`, then `context/`. Use its product, ICP, market, price, margin and existing partners. Ask only for what's missing, in **one** message, at most 5 questions. If there is no file, work from what the user gave and list your assumptions at the top. Template: [context/growth-context.template.md](../../context/growth-context.template.md).

## When to use / when not

Use it when the user wants distribution through others: "who could sell this for us?", "should we white-label?", "write to this partner", "test a partnership".

| The user really needs | Hand to |
|---|---|
| Whether partnerships beat ads for the current constraint at all | [growth-strategy](../growth-strategy/SKILL.md) `distribution` / `channels` |
| Sample size, pass line maths, reading the pilot result | [experiment-coach](../experiment-coach/SKILL.md) `calc`, `readout` |
| Customer-to-customer referrals (not businesses) | [growth-strategy](../growth-strategy/SKILL.md) `distribution` §2 and the [referral program designer prompt](../../prompts/growth/referral-program-designer.md) |
| Arabic copy polish for a market or dialect | [arabic-copy-localizer](../arabic-copy-localizer/SKILL.md) |

## Modes

| Mode | AR triggers | Returns | Load |
|---|---|---|---|
| `map` (default) | مين عنده عميلي بالفعل · شراكات · وايت ليبل | 3 partner types, each with: why they reach the customer, mutual benefit, offer, first message AR + EN, and one pilot with a decision rule; then the one pilot to start | [partner-types](references/partner-types.md), [outreach](references/outreach.md) |
| `message` | اكتب رسالة لشريك · متابعة | First message + 2 follow-ups for one named partner type, AR + EN, in the user's dialect | [outreach](references/outreach.md) |
| `pilot` | أجرّب الشراكة · قاعدة القرار | Pilot design: scope, tracking, cost cap, success and stop lines, deadline | [partner-types §4](references/partner-types.md) + experiment-coach `calc` |

## Inputs

| | Required | Optional |
|---|---|---|
| All modes | **Product** (what it does, price, model) · **ICP** (who buys, who uses, country, language) · **Market** (country/city, not just "MENA") · **Resources** (what you can give a partner: margin %, free seats, content, data, team hours) | Existing partners or warm contacts, past partner attempts, brand rules |
| `pilot` | The chosen partner type and offer | Partner's audience size (as they state it — label `[partner-stated]`) |

## How it works

1. **Start from the customer's week.** List who the ICP pays, trusts, or asks for advice before, during and after the moment they need the product. Each of those is a candidate ([partner-types §1](references/partner-types.md)).
2. **Pick three different types,** not three of the same: usually one quick (referral/affiliate or community), one deeper (bundle, integration, white-label), one institutional or marketplace. Score fit on: reaches the ICP directly · has trust at the right moment · gains something real · can be tracked.
3. **Mutual benefit first.** For each, name what the partner gets that they care about (revenue share, a better offer for *their* customers, retention, content, a gap in their service). If the only benefit is "help us", drop it.
4. **Offer.** Pick an offer structure from [partner-types §3](references/partner-types.md) that the user's resources can pay for. Compute the partner economics from the user's margin; label partner volume `[assumption]`.
5. **First message.** Write it in Arabic (the user's dialect, or White Arabic for formal B2B) and English, using [outreach](references/outreach.md): who you are in one line, why them, the benefit for them, one small ask. No invented claims, customers, numbers or logos.
6. **Smallest pilot.** One partner, one offer, one tracking method (code, link, form field), a time box, a cost cap, and a decision rule written before it starts ([partner-types §4](references/partner-types.md)). Pass lines come from the user's economics (Experiment Coach `calc passline`), never from "typical" partner conversion.
7. **Pick one.** End with the single pilot to start this week and its owner.

## Output contract

```markdown
**Start here:** [the one pilot] — owner [name], first step [this week]

## Partner type 1 · [name]
- Who exactly (examples to look for, not invented names):
- Why they already reach the customer:
- Mutual benefit (them · us):
- Offer:
- First message — العربية:
- First message — English:
- Smallest pilot: [scope, tracking, cost cap, deadline]
- Decision rule: If [metric] ≥ [line] by [date] → [expand]. If < [line] → stop. In between → [one change], rerun once.

## Partner type 2 · …
## Partner type 3 · …

**Assumptions and what's missing:** [each with `[assumption]` / `[needs data]`]
```

Every partner result (sign-ups, sales, conversion) is a **hypothesis — verify with the pilot** until real numbers exist. Real company names appear only if the user gave them or asked for them; otherwise describe the type ("a Cairo co-working space with a founder community").

## When to stop and ask for more data

- No price or margin → the offer can't be priced; ask, or give the offer as a structure with `[needs data]` percentages.
- ICP is vague ("SMEs in MENA") → ask for country, size, who pays, and one recent customer example before mapping.
- Resources are zero (no margin to share, no hours) → say which partner types are then impossible (paid reseller, white-label) and focus on co-marketing or a value swap.
- The user asks for a named list of companies with contacts → you can suggest what to search and where; don't invent names, emails or numbers.
- A partner already sent results → read them with Experiment Coach `readout` against the rule, or label them exploratory if there was no rule.

## Quality check (run before replying)

- [ ] Three **different** partner types, each with why-they-reach, mutual benefit, offer, AR + EN message, pilot and decision rule.
- [ ] No invented partner names, audience sizes, conversion rates, testimonials or success stories. Partner-stated numbers are labelled.
- [ ] Offer economics use the user's margin or are marked `[needs data]`.
- [ ] Messages are short, specific to the partner type, honest, with one small ask, and in the right dialect; English terms not transliterated.
- [ ] The pilot is the smallest that answers "does this channel bring paying customers?", with tracking and a cost cap.
- [ ] Ends with exactly one pilot to start and its owner.

## Example

[examples/startupkit-studios-whitelabel.md](examples/startupkit-studios-whitelabel.md) — an **illustrative** map for StartupKit (a bilingual Arabic/English startup OS) with venture studios, incubators and white-label partners. No sales or conversion results are claimed; every result line is marked as needing real evidence.

## Companion skills and credits

- [Growth Strategy](../growth-strategy/SKILL.md) — decides whether distribution through partners fits the constraint; its card format is the one used here.
- [Experiment Coach](../experiment-coach/SKILL.md) — pass lines, sample and the pilot readout.
- [Arabic Copy Localizer](../arabic-copy-localizer/SKILL.md) — dialect polish for messages.

**Credits (ideas, not text):** the "who already has my customer" question follows the partner and channel thinking in Gabriel Weinberg and Justin Mares, *Traction* (business development and affiliate chapters), and the ecosystem view of partnerships in Crossbeam/Partnership Leaders writing on account mapping. No text is copied.
