---
name: customer-research
description: >
  Customer & Market Research — turns reviews, comments, WhatsApp chats, courier notes,
  survey answers and interviews into evidence a marketer can act on. Every conclusion
  links back to the original quote ID. Modes: voc (voice of customer with a quote-linked
  evidence table), motives (purchase drivers, objections, alternatives, Jobs to Be Done),
  segments (segmentation and an ICP usable for targeting and messaging), competitors
  (compare offers, positioning and pricing assumptions), apply (the top objection, the
  affected segment and a suggested change to the offer, ad and page). Ships voc_tag.py,
  a bilingual keyword tagger (English, Egyptian and Gulf Arabic) for a first pass over a
  CSV. For COD stores, SaaS and services in MENA.
  Triggers: voice of customer, VOC, reviews analysis, objections, why don't they buy,
  JTBD, ICP, segments, competitor offers, customer research, صوت العميل, حلل الريفيوهات,
  الكومنتات, اعتراضات العملاء, ليه مش بيشتروا, دوافع الشراء, شرائح العملاء, العميل
  المثالي, المنافسين, أبحاث العملاء
license: MIT
metadata:
  author: "Mahmoud Omar — https://mahmoudomar.com"
  version: "2.0.0"
  repo: "https://github.com/growthack88/growth-marketing-os"
---

# Customer Research · أبحاث العملاء والسوق

**By [Mahmoud Omar](https://mahmoudomar.com)** · Reads what customers actually wrote and said, and turns it into decisions: which objection costs you the most orders, which segment it hurts, what they compare you with, and what to change in the offer, the ad and the page. Nothing is concluded without a quote ID behind it (`R-014`, `INT-3 @12:40`), so anyone can open the source row and check.

## Read the context first

Look for `growth-context.md` in the project root, then `.claude/`, then `context/` (template: [growth-context.template.md](../../context/growth-context.template.md)). Use what it says about the product, price, market, payment method (COD or prepaid), segments and competitors. Ask only for fields this task needs that are missing, in **one** message, at most 5 questions. If there is no file, work from what the user gave and state your assumptions at the top.

## When to use / when not

Use it when someone has customer words (reviews, comments, DMs, call notes, survey verbatims, refusal reasons from the courier) and wants to know what they mean for marketing.

| Instead, when… | Hand off to |
|---|---|
| The question is "which funnel step leaks?" with numbers, not words | [funnel-decomposition](../funnel-decomposition/SKILL.md) |
| They want finished ad creative or a media plan | [mena-ads](../mena-ads/SKILL.md) (`creative`, `copy`) |
| They want the product page or checkout audited | [cro-audit](../cro-audit/SKILL.md) |
| They want to test the change this skill recommends | [experiment-coach](../experiment-coach/SKILL.md) |
| B2B positioning and messaging house from the research | [positioning-messaging-framework](../community/positioning-messaging-framework/SKILL.md) |
| Sales-call win/loss analysis across 6 dimensions | [win-loss](../community/win-loss/SKILL.md) |

## Commands / modes

| Command | Arabic triggers | Returns | Load |
|---|---|---|---|
| `voc` | صوت العميل · حلل الريفيوهات · لخّص الكومنتات | Evidence table (tag · count · share · segments · quote IDs · one verbatim quote), the top objection with its IDs, rows to read by hand, the customer's own words worth reusing | [voc](references/voc.md), run [scripts/voc_tag.py](scripts/voc_tag.py) |
| `motives` | ليه بيشتروا · ليه مش بيشتروا · دوافع · اعتراضات · JTBD | Drivers, objections and alternatives ranked by evidence; one Job to Be Done statement per segment, each line with IDs | [motives](references/motives.md) |
| `segments` | شرائح العملاء · العميل المثالي · ICP · نستهدف مين | Segments that differ in need (not only in demographics), an ICP card with targeting and messaging lines, and a negative ICP | [segments](references/segments.md) |
| `competitors` | المنافسين · قارن العروض · التسعير بتاعهم | Offer comparison table, positioning gaps, pricing assumptions to test, all sourced (URL + date or quote ID) | [competitors](references/competitors.md) |
| `apply` | طبّق · أغيّر إيه في العرض · من الريفيوهات للإعلان | Evidence table → top objection → affected segment → one suggested change to the offer, with the ad angle, the page edit and a test card | [apply](references/apply.md) (+ the mode files it needs) |

Users can name a mode or just describe the need; "حلل الريفيوهات دي وقولي أغيّر إيه" is `voc` + `apply`.

### Reused community skills (read them, don't duplicate)

These MIT skills ship in the same plugin. Use them for depth; this skill adds the quote-ID evidence chain, the CSV tagger, Arabic dialects and COD realities.

- [voice-of-customer-synthesis](../community/voice-of-customer-synthesis/SKILL.md): separating customer truth from interpretation; pains, triggers, status quo, exact language. Use its confidence levels alongside ours.
- [icp-research](../community/icp-research/SKILL.md): B2B ICP from a website (firmographics, personas, negative ICP). `segments` uses it for B2B.
- [battlecards](../community/battlecards/SKILL.md): turn `competitors` into a sales battlecard.
- [win-loss](../community/win-loss/SKILL.md): B2B deal-level analysis from call transcripts.
- [positioning-messaging-framework](../community/positioning-messaging-framework/SKILL.md): positioning statement and messaging from the research.

## Inputs

| Mode | Required | Optional (improves the answer) |
|---|---|---|
| `voc` | Customer text with an ID per item (CSV: `id, source, text`), or pasted items you number | `rating`, `segment`, `date` columns; product, price, payment method; a custom tag file |
| `motives` | The same customer text, or `voc` output | Interview transcripts with timestamps, refusal reasons, survey answers |
| `segments` | Customer text or orders with at least one attribute per customer (use case, who it's for, city, channel) | Order value, repeat rate, return rate by segment |
| `competitors` | 2–5 named competitors or alternatives (from the customers' own words when possible) | Their pages, prices, offers with URL + date; reviews of them |
| `apply` | `voc` output (or run it), the current offer, the current ad and product page text | Funnel numbers for the test card (sessions, orders, delivered) |

No IDs in the input? Number the items yourself (`R-001`…) and say so, so later answers stay traceable.

## How it works

1. **Load the text and give every item an ID.** Keep the source (comment, review, WhatsApp, courier note, interview + timestamp).
2. **First pass with the tagger** (when you can run code):
   ```bash
   python3 scripts/voc_tag.py reviews.csv            # Markdown evidence table
   python3 scripts/voc_tag.py reviews.csv --json     # same, as JSON
   python3 scripts/voc_tag.py reviews.csv --add-tags my-product-tags.json   # add product words
   python3 scripts/voc_tag.py selftest
   ```
   It normalises Arabic (أ/إ/آ → ا, ى → ي, ة → ه, tashkeel and tatweel removed, "غاااالي" → "غالي"), strips clitics (و ف ب ل ك ال), tags objections, motives and alternatives from [references/tags.json](references/tags.json), and lists untagged and possible-negation rows. No code? Do the same by hand: one row per item, tags per row, then count.
3. **Read and correct. Keyword tagging is a first pass, not the analysis.** It cannot see sarcasm, negation ("مش غالي" is praise), questions vs complaints ("هي عالية؟" is a worry, not a defect), or words missing from the dictionary. Read every untagged row and every possible-negation row, spot-check the tagged rows, fix the tags, and report the corrected counts next to the script's counts.
4. **Rank by evidence, not by how loud a quote is.** Count rows, not mentions. Show share of all rows, the segments affected, and the average rating with how many rows had a rating.
5. **Interpret in a separate column.** What the customer said (quote + ID) → what it points to → what we infer → what still needs checking.
6. **Label every finding:** **confirmed by data** · **supported (partial data)** · **hypothesis — verify with X**. Patterns in reviews show association, not cause: name the test that would prove cause (usually an A/B test via [experiment-coach](../experiment-coach/SKILL.md)).
7. **For `apply`:** pick the top objection after correction, the segment it hurts most, and propose **one** change to the offer; then the angle, the ad line, the page edit and the test card (see [apply](references/apply.md)).

## Output contract

Reply in the user's language and dialect (Egyptian, Gulf, White Arabic or English); platform terms stay in English (CVR, AOV, COD). Every output starts with one line: what to do next.

**`voc`**
1. Data line: rows, sources, date range, tagged / untagged, dictionary used.
2. Evidence table: `tag · count (script) · count (after reading) · share · segments · quote IDs · one verbatim quote with its ID`.
3. Top objection with all supporting IDs, the most affected segment, and its label (confirmed / supported / hypothesis).
4. "Words to reuse": 5–10 exact customer phrases with IDs (for ads and pages).
5. What I corrected by hand (row ID → old tag → new tag → why) and what is still unclear.

**`motives`**: three ranked lists (drivers, objections, alternatives), each line `finding — IDs — label`; one JTBD per segment: *When [situation], I want to [motivation], so I can [outcome]* — with the IDs it rests on.

**`segments`**: segment table (`segment · defining need · size in rows/orders · top driver · top objection · IDs`), one ICP card (who, trigger moment, where to reach them, message, proof they need, disqualifiers), negative ICP.

**`competitors`**: offer table (`competitor · price · payment/COD · delivery promise · guarantee/returns · claim · source + date`), positioning gaps, and pricing assumptions written as testable statements.

**`apply`**: the six links, in order: evidence → objection (with IDs) → selling angle → ad line → page edit (before/after) → test card (hypothesis, primary metric, guardrail, decision rule, sample size from `exp_calc.py ab`). A suggested offer change that costs money or needs operations (open-box delivery, a longer return window) is marked **proposal — confirm cost and feasibility with operations**.

## When to stop and ask for more data

- Fewer than ~15 items: give the read, but label every finding **hypothesis** and say how many more items are needed and where to get them.
- No IDs and the user wants the result shared: number the items first, or stop.
- All items come from one source (only 5-star site reviews, only angry comments): say the sample is biased and ask for the other source (courier refusal reasons, WhatsApp, 1–3 star reviews).
- The top two objections are tied or within one row after correction: report both, don't pick one by taste.
- Segments are asked for but no item carries any attribute: ask for one attribute (who it's for, use case, city) or tag it from the text and label it **inferred**.
- `competitors` without sources: ask for URLs or screenshots; never fill a price or a promise from memory.
- `apply` with no funnel numbers: give the change and the test card with `[needs data]` for the sample size, and say which three numbers are needed (sessions, orders placed, orders delivered).

## Quality check (run before replying)

- [ ] Every finding has quote IDs, and every ID exists in the input.
- [ ] Every quoted line is verbatim from its row (no "cleaning up" the dialect).
- [ ] Script counts and corrected counts are both shown when the tagger was used; untagged and negation rows were read.
- [ ] Shares are of all rows, with the denominator stated.
- [ ] Each finding is labelled confirmed / supported / hypothesis.
- [ ] No invented numbers, testimonials, benchmarks or competitor prices; demo data says DEMO DATA.
- [ ] Correlation is not presented as cause; the proving test is named.
- [ ] Reply is in the user's dialect; no English terms transliterated into Arabic letters.

## Example

- Input: [examples/reviews-demo.csv](examples/reviews-demo.csv) (40 rows, Egyptian Arabic + English, DEMO DATA — fictional COD pillow).
- Real script output: [examples/voc-tag-output.md](examples/voc-tag-output.md).
- Written `apply` output: [examples/apply-output.md](examples/apply-output.md).
- The full chain to an ad, a page edit and a sized test: [Path 2 «من صوت العميل للإعلان والصفحة»](../../paths/voc-to-ad-and-page/README.md).

## Companion skills + credits

- [mena-ads](../mena-ads/SKILL.md) for the ad creative ([creative-system](../mena-ads/references/creative-system.md)), [cro-audit](../cro-audit/SKILL.md) for the page, [experiment-coach](../experiment-coach/SKILL.md) for the test, [growth-context](../growth-context/SKILL.md) for the shared business context.
- Community skills reused under MIT: `voice-of-customer-synthesis` and `positioning-messaging-framework` by Adam Lagerhausen ([b2b-marketing-skills](https://github.com/adam-lagerhausen/b2b-marketing-skills)); `icp-research`, `win-loss` and `battlecards` from [matteotitta/genesys-skills](https://github.com/matteotitta/genesys-skills) (MIT), listed in [skills/community/README.md](../community/README.md).
- Jobs to Be Done framing after Clayton Christensen and Bob Moesta (credited idea, no copied text).
