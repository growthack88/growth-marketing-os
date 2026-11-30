# Authoring contract — Growth Marketing OS v2

Every builder (human or agent) follows this file. It fixes names, folders and rules so the 7 plugins, 3 paths and 6 tools fit together.

## 1. Names (fixed — link to these paths)

| Plugin (marketplace name) | Area | Its own skills (folder under `skills/`) | Reused skills |
|---|---|---|---|
| `growth-strategist` | Entry point | `growth-strategist`, `growth-context` | — |
| `customer-research` | A. Customer & Market Research | `customer-research` | `community/voice-of-customer-synthesis`, `community/icp-research`, `community/battlecards`, `community/win-loss`, `community/positioning-messaging-framework` |
| `content-studio` | B. Content Studio | `content-studio` | `arabic-copy-localizer`, `conversion-copywriter`, `community/programmatic-seo` |
| `cro-offers` | C. CRO & Offers | `cro-audit`, `offer-lab` | `funnel-decomposition`, `conversion-copywriter`, `community/marketing-psychology` |
| `mena-ads` (name kept) | D. Paid Media & Creative | `mena-ads` (extended) | `cod-operations-analyst`, `arabic-copy-localizer`, `performance-media-buyer`, `benchmark-analyst` |
| `analytics-measurement` | E. Analytics & Measurement | `analytics-measurement` | `funnel-decomposition`, `benchmark-analyst` |
| `lifecycle-retention` | F. Lifecycle & Retention | `lifecycle-retention` | `community/churn-prevention`, `community/onboarding` |
| `growth-strategy` | G. Growth Strategy & Distribution | `growth-strategy`, `partner-map` | `experiment-coach`, `funnel-decomposition` |
| `experiment-coach` (name kept) | legacy install, unchanged | `experiment-coach` | as today |
| `growth-os` | everything in one install | all of the above | — |

Every plugin also ships `growth-context`. Folders:

```
context/growth-context.template.md        shared business context (copy to your project as growth-context.md)
context/examples/*.growth-context.md      COD store, SaaS, agency
skills/<skill>/SKILL.md                   + references/, scripts/, examples/
paths/sales-drop/                         Path 1 «المبيعات نزلت ليه؟»
paths/voc-to-ad-and-page/                 Path 2 «من صوت العميل للإعلان والصفحة»
paths/weekly-growth-meeting/              Path 3 «اجتماع الجروث الأسبوعي»
tools/<tool>/index.html                   static interactive tools (no build, no API)
tools/shared/base.css, share.js           shared look + URL-state helpers
failed-experiments/                       bank of failed experiments
workflows/n8n/agency-report/              n8n workflow + samples
tests/test_*.py, tests/js/*.test.mjs      tests (stdlib unittest, node:test)
```

## 2. SKILL.md shape (every new skill)

Frontmatter: `name` (= folder name, kebab-case), `description` (≤ 1,024 chars, starts with what it does, ends with EN + AR trigger words), `license: MIT`, `metadata: {author: "Mahmoud Omar — https://mahmoudomar.com", version: "2.0.0", repo: "https://github.com/growthack88/growth-marketing-os"}`.

Body sections, in this order:
1. One-paragraph promise.
2. **Read the context first** — look for `growth-context.md` (project root, then `.claude/`, then `context/`); use it; ask only for fields this task needs that are missing (one message, max 5 questions). If no file: work from what the user gave, state assumptions.
3. **When to use / when not** (and which sibling skill to hand off to).
4. **Commands / modes** table: command · AR triggers · returns · load which references.
5. **Inputs** — required vs optional, per mode.
6. **How it works** — steps; deterministic maths goes in `scripts/` (Python 3 stdlib only, `--json` flag, a `selftest` subcommand).
7. **Output contract** — exact output shape.
8. **When to stop and ask for more data** — explicit triggers.
9. **Quality check** — a checklist run before replying.
10. **Example** — link to `examples/` with a real input file and its output.
11. Companion skills + credits.

## 3. Evidence rules (non-negotiable)

- No invented numbers, testimonials, personal stories, benchmarks or success rates. Every figure comes from the user's data, a computed result (show the formula), or a named source. Otherwise mark it `[needs data]` or `[assumption]`.
- Label each finding **confirmed by data** · **supported (partial data)** · **hypothesis — verify with X**.
- Quotes keep an ID back to the source row (`R-014`, `INT-3 @12:40`).
- Sample/demo data is fictional and says so in the file header: `DEMO DATA — fictional, for learning`.
- Separate correlation from causation; name the test that would prove cause (holdout, A/B, pre/post with control).
- Missing data: say what is missing, what it blocks, the cheapest way to get it, and continue with what is possible.
- Conflicting metric definitions (e.g. platform "purchase" vs store "delivered order"): stop, show both definitions side by side, pick the one in `growth-context.md`, otherwise ask.

## 4. Language

Reply in the user's language and dialect: Egyptian Arabic, White (pan-Arab) Arabic, or English. Keep platform terms in English (ROAS, CPA, CVR, AOV). Never transliterate English terms into Arabic letters (write Framework, not فريمورك). Arabic UI is `dir="rtl"`; numbers stay Western digits.

## 5. Web tools

- One folder per tool, `index.html` + one `.js` for pure logic (exported for Node tests via `if (typeof module !== "undefined") module.exports = …`) + optional `app.js` for DOM.
- Link `../shared/base.css` and `../shared/share.js`. Arabic first, an EN toggle is optional.
- Works from `file://` and any static host. No external requests, no analytics, no sign-up.
- Share links carry only the scenario in the URL hash (`#s=` base64url JSON via `GMOS.encodeState`), never store data unless the user typed it, and never the answer.
- Every number shown says its unit (EGP, %, per order) and the tool says the numbers are educational where they are demo data.
- Test: zero, negative, empty and out-of-range inputs return a clear error object, never `NaN`/`Infinity` on screen.

## 6. Tests

- Python: `tests/test_<area>.py`, `unittest`, stdlib only, import scripts by path (`importlib.util`). At least one hand-checked small case whose expected totals are written in a comment.
- JS: `tests/js/<tool>.test.mjs`, `node:test` + `node:assert/strict`, load the logic file with `createRequire`.
- `scripts/run_tests.sh` runs everything plus `scripts/validate_repo.py` (manifests, frontmatter, links, paths).

## 7. Credits

Inspired-by ideas are credited in the skill's Credits section. Copied text keeps its license file and attribution. MIT sources only unless stated.
