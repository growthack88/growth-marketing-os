# Claim check report — LinkedIn post (Egyptian)

> DEMO DATA — fictional, for learning. Both tables below are the real, unedited output of `scripts/claim_check.py` (run from this folder).

## Run 1 — draft v1

```bash
python3 ../scripts/claim_check.py linkedin-post.eg.draft.md --source founder-notes.eg.md
# exit code 1 (one claim UNVERIFIED)
```

### Claim check — linkedin-post.eg.draft.md

Sources: founder-notes.eg.md

| # | Type | Claim | Status | Source (file:line) | Draft line | Note |
|---|---|---|---|---|---|---|
| 1 | number | 14 | **TRACED** | founder-notes.eg.md:8 | 2 |  |
| 2 | date | 2026 | **TRACED** | founder-notes.eg.md:8 | 2 |  |
| 3 | experience | عملت | **TRACED** | founder-notes.eg.md:8 | 2 | 100% word match: read the source line to confirm the story |
| 4 | number | 9 | **TRACED** | founder-notes.eg.md:9 | 7 |  |
| 5 | number | 14 | **TRACED** | founder-notes.eg.md:9 | 7 |  |
| 6 | testimonial | قالتلي | **TRACED** | founder-notes.eg.md:18 | 8 | 92% word match: read the source line to confirm the story |
| 7 | quote | مكسوفة أكلم الزبون في الفلوس، الرسالة بتتكلم بدالي | **TRACED** | founder-notes.eg.md:18 | 9 | verbatim |
| 8 | number | 38 | **TRACED** | founder-notes.eg.md:10 | 11 |  |
| 9 | number | 30 | **TRACED** | founder-notes.eg.md:10 | 11 |  |
| 10 | experience | فجربنا | **TRACED** | founder-notes.eg.md:10 | 11 | 60% word match: read the source line to confirm the story |
| 11 | percent | 40% | **UNVERIFIED** | — | 13 | no source line has this figure |

**Summary:** 11 claims · 10 traced · 0 partial · 0 marked · 0 cited · 1 unverified → **FAIL**

Fix each UNVERIFIED claim: add it to a source with where it came from, mark it [needs data], show the formula with [computed: …], or cut it.
- #11 line 13: والتحصيل زاد 40% في أول شهر.

**What happened:** the draft says «والتحصيل زاد 40% في أول شهر». The notes say the opposite: «أنا لسه مش عارف هل التحصيل زاد ولا لأ — ماقسناش ده» (founder-notes.eg.md:13). The 40% was invented while drafting. The checker caught it because no source line has the figure.

**The fix:** cut the 40%, use the number the notes do have (11 of the 38 pilot shops paid, line 10), and say honestly that collections were not measured yet. That honesty becomes the hook for the next post.

## Run 2 — fixed version (`linkedin-post.eg.md`)

```bash
python3 ../scripts/claim_check.py linkedin-post.eg.md --source founder-notes.eg.md
# exit code 0
```

### Claim check — linkedin-post.eg.md

Sources: founder-notes.eg.md

| # | Type | Claim | Status | Source (file:line) | Draft line | Note |
|---|---|---|---|---|---|---|
| 1 | number | 14 | **TRACED** | founder-notes.eg.md:8 | 2 |  |
| 2 | date | 2026 | **TRACED** | founder-notes.eg.md:8 | 2 |  |
| 3 | experience | عملت | **TRACED** | founder-notes.eg.md:8 | 2 | 100% word match: read the source line to confirm the story |
| 4 | number | 9 | **TRACED** | founder-notes.eg.md:9 | 7 |  |
| 5 | number | 14 | **TRACED** | founder-notes.eg.md:9 | 7 |  |
| 6 | testimonial | قالتلي | **TRACED** | founder-notes.eg.md:18 | 8 | 92% word match: read the source line to confirm the story |
| 7 | quote | مكسوفة أكلم الزبون في الفلوس، الرسالة بتتكلم بدالي | **TRACED** | founder-notes.eg.md:18 | 9 | verbatim |
| 8 | number | 38 | **TRACED** | founder-notes.eg.md:10 | 11 |  |
| 9 | number | 30 | **TRACED** | founder-notes.eg.md:10 | 11 |  |
| 10 | experience | فجربنا | **TRACED** | founder-notes.eg.md:10 | 11 | 60% word match: read the source line to confirm the story |
| 11 | number | 11 | **TRACED** | founder-notes.eg.md:10 | 13 |  |
| 12 | number | 30 | **TRACED** | founder-notes.eg.md:10 | 13 |  |

**Summary:** 12 claims · 12 traced · 0 partial · 0 marked · 0 cited · 0 unverified → **PASS**

## The other examples

- `newsletter-section.white-ar.md`: 8 claims, 8 traced → PASS (same command).
- `seo-page-outline.en.md`: translated quotes and figures carry `[source: ID, translated]`, so the checker lists them as CITED for a person to compare with the Arabic original. The outline's format limits (≤60 chars, 40–60 words) show as UNVERIFIED numbers: run the checker on the written page, not the outline.
- `video-script-60s.eg.md` and `repurpose-matrix.md` are working documents (timings, hook numbers, table order). Run the checker on the final spoken text or caption, not on the planning table.

## What the checker does not do

- TRACED for a story or testimonial means a source line uses most of the same words. A person still reads that line (the report gives file:line) before publishing.
- It reads text only. A voice note has to be transcribed first (see SKILL.md, mode `ideas`).
- It cannot tell whether the source itself is true. Founder notes are the founder's claim; label them as such when it matters.
