# Formats — structure templates

Used by modes `outline`, `draft`, `format` and `repurpose`. Each template is a skeleton: fill it only with material from the user's sources. For hooks, use [the Bilingual Hook Bank](../../../swipe-files/hooks/bilingual-hook-bank.md); for a full week of Arabic LinkedIn posts from one idea, use [the Arabic LinkedIn Content Engine](../../../prompts/social/arabic-linkedin-content-engine.md); for direct-response pages and emails, hand off to [conversion-copywriter](../../conversion-copywriter/SKILL.md).

## LinkedIn post (text)

```
Line 1 — hook (≤ 12 words; stands alone above "see more")
Line 2–3 — the turn: what most people think vs what the notes show
Body — 3–6 short paragraphs, one idea each, 1–2 lines per paragraph
Proof — one number or one quote, with its source in the notes (ID kept in the working draft)
Lesson — one line the reader can repeat
CTA — one question or one link (link in the first comment if reach matters)
```
Length: 600–1,300 characters. No hashtag wall (0–3). The voice profile decides line length and emoji.

## Newsletter section

```
Headline — the idea as a claim
Context — 1 paragraph: the situation the reader recognises
What we saw — the evidence (numbers, quotes with IDs)
What we tried / what it means
What we don't know yet — the honest gap
One ask — reply, click, or forward
```
Length: 150–350 words per section. In White Arabic, keep customer quotes in their original dialect and say so once.

## Short vertical video (60 seconds)

| Time | Job | Rule |
|---|---|---|
| 0:00–0:04 | hook | say the turn, not a greeting; on-screen text repeats it |
| 0:04–0:20 | setup | the problem with one number or one scene |
| 0:20–0:40 | turn | the quote or the insight; one visual idea per beat |
| 0:40–0:52 | proof / what we did | only sourced numbers |
| 0:52–0:60 | lesson + CTA | one ask (comment, follow, link in bio) |

Write: spoken line (exactly as said) · on-screen text (RTL for Arabic) · shot. Give 3 alternative hooks. About 130–160 spoken words in Egyptian Arabic fill 60 seconds `[assumption: check by reading aloud with a timer]`.

## SEO page (outline)

```
Target query · secondary queries [needs data: volumes from the user's keyword tool]
Search intent + awareness stage · page type · goal of the page
Title tag (≤ 60 chars) · meta description (≤ 155 chars) · URL
H1
Short answer box (40–60 words, for snippets and AI answers)
H2s that follow the reader's questions in order; H3s for steps
Proof section — only sourced numbers and quotes
Comparison table (if solution-aware) — every row sourced and dated
FAQ (FAQPage schema) · internal links · CTA block
```
For many pages from one template (cities, categories, integrations) hand off to [community/programmatic-seo](../../community/programmatic-seo/SKILL.md).

## Other formats (same rules)

- **X / Threads thread:** hook post, 4–8 posts one idea each, last post = lesson + one link.
- **Carousel:** slide 1 = hook, one idea per slide, last slide = save/share ask. 6–10 slides.
- **Case study:** use [the case-study writer prompt](../../../prompts/content/case-study-writer.md); only with the client's numbers and permission.
- **YouTube long-form:** use [the YouTube script outline prompt](../../../prompts/content/youtube-script-outline.md).
- **Lead magnet:** use [the lead-magnet designer prompt](../../../prompts/content/lead-magnet-designer.md).

## Repurpose matrix

Follow [the content repurposing matrix prompt](../../../prompts/content/content-repurposing-matrix.md) and the language tiers in [the Bilingual Content System](../../../frameworks/bilingual-content-system.md). The matrix this skill returns:

| # | Channel | Format | Language / tier | Angle | Hook | Proof used (source IDs) | CTA | Order | Status |
|---|---|---|---|---|---|---|---|---|---|

Status is one of: done (with link) · to draft · **blocked: [needs data] …**. A piece whose proof is missing stays blocked; it is not written with a placeholder number.
