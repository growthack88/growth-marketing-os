# Account review — budget, conversion tracking, search terms, delivered orders, Click-to-WhatsApp

Used by the `reconcile` and `search-terms` commands and as the first pass of `audit` and `decide`. Order matters: **signal → economics → structure → waste → creative**. A finding further down is provisional while one above it is broken.

## 1 · Conversion tracking (signal first)

| Check | Pass | If it fails |
|---|---|---|
| Optimisation event | Each campaign optimises for the event closest to money (Purchase / qualified lead), not a vanity event | Change the event; expect a new learning phase |
| Platform vs store | Platform purchases within ±20% of store **placed** orders, same dates, same campaign (UTM / campaign ID) | Stop judging the campaign; fix the event (duplicate fires, reload fires, missing server events) |
| Server side | CAPI / Events API / Enhanced Conversions live with deduplication | Every result is provisional |
| COD events | Confirmed and delivered orders sent back as offline/server events where the platform allows | Platform optimises for placed orders that never pay |
| Lead quality | Qualified leads sent back (lead-gen) | Platform optimises for junk leads |

Details per platform: [tracking-measurement.md](tracking-measurement.md).

## 2 · Linking platform results to delivered orders and returns

When the store data exists, every judgement uses it. Export per campaign, same date range: placed, confirmed, delivered, returned, delivered revenue. Then:

```bash
python3 scripts/ads_calc.py reconcile --csv store-vs-platform.csv
```

It returns per campaign: tracking gap `(platform − placed) ÷ placed`, confirmation rate, delivery rate, return rate, real CPA `spend ÷ delivered`, real ROAS `delivered revenue ÷ spend`, and gap `(platform purchases − delivered) ÷ platform purchases`. Flags: tracking gap > 20% (signal problem) and > 10% of confirmed orders still in transit (numbers not final). Feed delivered and returned orders into `decide`.

No campaign-level store data? Use the store's overall confirmation × delivery rate as the expected delivered share, say so, and keep scale calls at **investigate** ([decision-rules.md §3](decision-rules.md)). Deep COD operations (call-centre scripts, courier mix, refusal reasons): hand off to `cod-operations-analyst`.

## 3 · Budget review

- Target from economics first: `ads_calc.py breakeven`. No target, no media buying.
- Each ad set can reach its learning threshold: `ads_calc.py learning --platform meta --cpa X`. If not, consolidate.
- Spend pacing ≥ 85% of daily budget; under-delivery means caps too tight or audience too narrow.
- Split by country: Egypt, KSA, UAE and the smaller GCC markets differ by multiples in CPM, AOV and delivery rate.
- VAT on ad spend stated in every plan: `ads_calc.py vat`.
- Allocation and scaling rules: [budget-scaling.md](budget-scaling.md).

## 4 · Search-terms analysis (Google)

Weekly, last 30 days, sorted by cost:

1. Classify each term: **converting** (add as exact/phrase keyword) · **relevant, not yet converting** (keep, watch) · **irrelevant** (negative) · **competitor / brand** (separate campaign or negative by policy) · **wrong intent** (jobs, free, DIY, "how to" → negative).
2. Waste = cost of irrelevant + wrong-intent terms; report it as a number.
3. Arabic: check spelling variants (ة/ه, ى/ي, أ/ا), Arabizi, and English terms typed by Arabic speakers; negatives must cover the variants.
4. PMax: read the search-term insights and add account-level negatives.

Prompt: [Google Ads Search Terms Audit](https://github.com/growthack88/growth-marketing-os/blob/main/prompts/paid-ads/google-ads-search-terms-audit.md). Classes and the impression-share matrix: [google.md §2](google.md).

## 5 · Click-to-WhatsApp (CTWA)

- The platform sees the conversation, not the sale. Judge on **cost per sale** from the WhatsApp/CRM side, and send `Purchase` / `LeadSubmitted` back through the Conversions API for Business Messaging.
- In `reconcile`, CTWA orders often appear in the store but not as platform purchases: a **negative** tracking gap (store > platform) is normal here; do not stop a CTWA campaign on platform CPA alone.
- Reply time < 5 minutes is part of the funnel; check staffing before scaling.
- Setup: [meta.md §8](meta.md) and [tracking-measurement.md §3](tracking-measurement.md).

## 6 · Output

Findings table: check · status (pass / partial / fail) · evidence (numbers) · fix · label (*confirmed by data* / *supported (partial data)* / *hypothesis — verify with X*). Then the scored audit in [audit-checklist.md](audit-checklist.md) if a full audit was asked for.
