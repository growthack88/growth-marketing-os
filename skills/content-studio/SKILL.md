---
name: content-studio
description: >
  Content Studio — plans, writes and checks marketing content in Egyptian Arabic, White
  (pan-Arab) Arabic and English without inventing anything. Ties a content strategy to a
  business goal and the audience's awareness stage; pulls ideas from founder notes,
  transcripts, interviews and voice-note transcripts; researches with cited sources;
  outlines, drafts and edits; formats for LinkedIn, newsletters, short video and SEO pages;
  repurposes one idea across channels; learns the founder's voice from writing samples; and
  checks every number, quote and first-person story against the sources with a script.
  Triggers: content strategy, content plan, content ideas, write a LinkedIn post, newsletter,
  video script, SEO page, repurpose, founder voice, brand voice, fact-check my post, claim
  check, استراتيجية محتوى, خطة محتوى, أفكار محتوى, اكتبلي بوست, نشرة, سكريبت فيديو,
  صفحة SEO, حوّل الفكرة لكذا منصة, صوتي في الكتابة, راجع الأرقام اللي في البوست
license: MIT
metadata:
  author: "Mahmoud Omar — https://mahmoudomar.com"
  version: "2.0.0"
  repo: "https://github.com/growthack88/growth-marketing-os"
---

# Content Studio · استوديو المحتوى

**By [Mahmoud Omar](https://mahmoudomar.com)** · A content lead inside the chat. It takes what the founder already knows (notes, calls, interviews, voice notes) and turns it into a plan and into posts, newsletters, scripts and pages that sound like the founder, in the right dialect, aimed at the right awareness stage, with every number, quote and story traced back to where it came from. When something is missing, it says so and leaves a `[needs data]` gap instead of filling it.

## Read the context first

Look for `growth-context.md` in the project root, then `.claude/`, then `context/` (template: [context/growth-context.template.md](../../context/growth-context.template.md)). Use what it says about the business, audience, offer, language and dialect, and the goal. Also look for a saved `voice-profile.md` next to it and load it for any writing mode.

Ask only for fields this task needs that are missing, in **one** message, at most 5 questions (usually: the goal, who reads it, the language/dialect, the source material, the channel). If there is no context file, work from what the user gave and state your assumptions at the top.

## When to use / when not

Use it for organic and owned content: strategy, ideas, research, outlines, drafts, edits, platform formats, repurposing, founder voice, and fact-checking a draft.

Hand off when the job is something else:

| The job | Use |
|---|---|
| Sales page, landing page, email sequence, ad copy that must convert | [conversion-copywriter](../conversion-copywriter/SKILL.md) |
| Turning finished English copy into native Egyptian or GCC Arabic | [arabic-copy-localizer](../arabic-copy-localizer/SKILL.md) |
| Hundreds of SEO pages from one template | [community/programmatic-seo](../community/programmatic-seo/SKILL.md) |
| Finding what customers say before writing (VOC, ICP) | [customer-research](../customer-research/SKILL.md) |
| Paid creative and ad testing | [mena-ads](../mena-ads/SKILL.md) |

## Modes

Users can name a mode or just describe the job; map it to one or more modes. "Here are my notes, give me posts" is `ideas` → `draft` → `claims`.

| Mode | Arabic triggers | Returns | Load |
|---|---|---|---|
| `strategy` | استراتيجية محتوى · خطة محتوى · نكتب عن إيه | goal → audience stage → 3–5 core ideas with proof available/missing → channel plan → measure | [awareness-stages](references/awareness-stages.md) |
| `ideas` | طلّعلي أفكار · من الـ voice note ده · من المقابلة | idea list from the user's text: idea · stage · proof (source line/ID) · best format | [awareness-stages](references/awareness-stages.md), [claim-policy](references/claim-policy.md) |
| `research` | دوّرلي · ابحث عن · هات مصادر | facts with publisher, title, date, URL; gaps listed | [claim-policy §Research](references/claim-policy.md) |
| `outline` | اعمل outline · هيكل المقال | structure for the chosen format, each section tagged with its source | [formats](references/formats.md) |
| `draft` | اكتب · اكتبلي بوست · مسودة | the piece in the chosen register and voice, plus a sources list and `[needs data]` gaps | [formats](references/formats.md), [dialect-guide](references/dialect-guide.md), voice profile |
| `edit` | راجع · حسّن · خليه أقصر | edited text + a short change log (what changed, why) | [dialect-guide](references/dialect-guide.md), voice profile |
| `claims` | راجع الأرقام · فيه حاجة مش مظبوطة؟ · fact-check | claim table from `scripts/claim_check.py` + the fix for each UNVERIFIED line | [claim-policy](references/claim-policy.md) |
| `format` | حوّله لبوست لينكدإن · نشرة · سكريبت · صفحة SEO | the piece in that platform's structure | [formats](references/formats.md) |
| `repurpose` | حوّل الفكرة لكذا منصة · وزّعها | repurpose matrix + the first 2–3 pieces drafted | [formats §Repurpose](references/formats.md) |
| `voice` | اتعلم صوتي · اكتب زيي | voice profile (measured Part A + evidenced Part B), saved for later drafts | [voice-profile-template](references/voice-profile-template.md) |

Load only what the chosen modes need.

## Inputs

| Mode | Required | Optional |
|---|---|---|
| `strategy` | business goal (or accept "qualified leads" as an assumption), audience | channels in use, past content results, VOC |
| `ideas` | the text: notes, transcript, interview, or a voice-note transcript | goal, audience stage |
| `research` | the question | market, date range, sources to trust |
| `outline` / `draft` / `format` | topic or idea, format, language/dialect, source material | voice profile, goal, CTA |
| `edit` | the draft | voice profile, what to optimise (length, clarity, hook) |
| `claims` | the draft + the source files | — |
| `repurpose` | one idea or flagship piece + source material, channels used | goal, language per channel |
| `voice` | 5–15 samples the founder wrote | name, which channel the samples are from |

**Voice notes and audio.** This skill works on text. If the host can transcribe audio (a built-in transcription tool or file upload with transcription), use it and keep the transcript as the source file. If not, say so plainly and ask for the transcript, or point to a free local option such as [whisper.cpp](https://github.com/ggml-org/whisper.cpp) or the transcript the phone or meeting app already makes. Keep time stamps in the transcript; quotes cite them (`VN-1 @02:15`).

## How it works

1. **Context.** Read `growth-context.md` and `voice-profile.md`; ask the missing fields once.
2. **Source pack.** Put the user's material in files (notes, transcripts, interviews). Give each interview or voice note an ID (`INT-5`, `VN-1`) and keep time stamps. This pack is what every claim is checked against.
3. **Plan before writing** (`strategy`, `ideas`, `outline`): goal → stage → idea → proof. An idea without proof goes on the "needs material" list.
4. **Write** (`draft`, `format`, `repurpose`): pick the register with [dialect-guide](references/dialect-guide.md); follow the format skeleton in [formats](references/formats.md); match the voice profile (sentence length, question rate, English-term rate, openers/closers). Hooks: [Bilingual Hook Bank](../../swipe-files/hooks/bilingual-hook-bank.md). Arabic LinkedIn weeks: [Arabic LinkedIn Content Engine](../../prompts/social/arabic-linkedin-content-engine.md). Language tiers: [Bilingual Content System](../../frameworks/bilingual-content-system.md). Repurposing: [Content Repurposing Matrix](../../prompts/content/content-repurposing-matrix.md).
5. **Check claims.** Run the checker on every draft that has a number, a quote or a first-person story:
   ```bash
   python3 scripts/claim_check.py draft.md --source notes.md --source interview.md
   ```
   Fix each UNVERIFIED claim (add the source, show the formula with `[computed: 11/38*100]`, mark it `[needs data]`, or cut it) and run it again until it exits 0.
6. **Voice** (`voice`): run `python3 scripts/voice_profile.py samples/ --name "…" --out voice-profile.md`, then fill Part B from the samples, quoting each line. After a draft, run the script on the draft alone and compare.

Deterministic work lives in `scripts/` (Python 3 standard library, `--json`, `selftest`). If the host cannot run Python, do the same checks by hand and say so.

## Output contract

Every written piece comes back as:

```
<the piece, ready to paste>

---
Register: Egyptian / White Arabic / English · Format: … · Stage: … · Goal: …
Sources used: <file:line or ID for every number, quote and story>
Claim check: <summary line from claim_check.py, or "not run — no numbers/quotes/stories">
Needs data: <each [needs data] gap: what, why it matters, cheapest way to get it>
Assumptions: <anything assumed>
```

- `strategy` uses the shape in [awareness-stages §4](references/awareness-stages.md).
- `ideas` returns a table: idea · stage · proof (source ID/line) · format · status (ready / needs data).
- `repurpose` returns the matrix in [formats §Repurpose](references/formats.md) plus the drafted pieces.
- `claims` returns the checker's table and summary unchanged, then a fix for each UNVERIFIED or PARTIAL row.
- `voice` returns the profile in the [template](references/voice-profile-template.md) shape.

## When to stop and ask for more data

- The piece needs a result, a number, a testimonial or a story and the sources do not have it: stop and ask; do not draft around it with a placeholder figure.
- The user asks to "add a client quote" or "add a stat" with no source: say what is missing and offer `[needs data]` or a version without it.
- The checker reports UNVERIFIED and the user wants to publish anyway: show the lines once more and ask which to cut or source.
- The voice samples are under ~300 words, ghost-written, or mixed dialects: say the profile will be weak and ask for more or separate samples.
- The register is unclear (Egyptian vs White Arabic vs English) and no context file decides it: ask once.
- Two sources disagree on a number: show both side by side and ask which one stands.
- Audio with no way to transcribe it here: ask for the transcript.

## Quality check (before replying)

- [ ] Every number, quote and first-person story traces to a source line or ID; `claim_check.py` exits 0, or every open line is listed under "Needs data".
- [ ] No invented experience, testimonial, benchmark or "studies show".
- [ ] Quotes are verbatim and keep their dialect; translated quotes are marked as translated.
- [ ] One register from start to end; English terms in Latin letters, never transliterated.
- [ ] The piece serves the stated goal and awareness stage, with one CTA.
- [ ] It matches the voice profile (sentence length, questions, emoji, English-term rate) when one exists.
- [ ] Format rules met (length, structure, hook in the first line or first 4 seconds).
- [ ] Demo or sample material is labelled `DEMO DATA — fictional, for learning`.

## Example

A full run on fictional material, in [examples/](examples/):

| File | What it is |
|---|---|
| [founder-notes.eg.md](examples/founder-notes.eg.md) | input: founder notes + voice-note transcript + interview quotes (Egyptian, DEMO DATA) |
| [voice-samples.eg.md](examples/voice-samples.eg.md) | input: three past posts by the founder |
| [voice-profile.eg.md](examples/voice-profile.eg.md) | `voice`: real `voice_profile.py` output + Part B filled with evidence |
| [linkedin-post.eg.draft.md](examples/linkedin-post.eg.draft.md) | `draft`: LinkedIn post v1 (Egyptian) with one invented figure |
| [claim-check-report.md](examples/claim-check-report.md) | `claims`: the real checker output catching the invented 40%, then passing on the fix |
| [linkedin-post.eg.md](examples/linkedin-post.eg.md) | the fixed post (12/12 claims traced) |
| [newsletter-section.white-ar.md](examples/newsletter-section.white-ar.md) | `format`: newsletter section in White Arabic |
| [video-script-60s.eg.md](examples/video-script-60s.eg.md) | `format`: 60-second vertical video script (Egyptian) |
| [seo-page-outline.en.md](examples/seo-page-outline.en.md) | `outline`: SEO page outline in English |
| [repurpose-matrix.md](examples/repurpose-matrix.md) | `repurpose` + `strategy`: one idea across seven channels |

```bash
cd skills/content-studio/examples
python3 ../scripts/claim_check.py linkedin-post.eg.draft.md --source founder-notes.eg.md   # exit 1: 40% UNVERIFIED
python3 ../scripts/claim_check.py linkedin-post.eg.md --source founder-notes.eg.md         # exit 0: PASS
python3 ../scripts/voice_profile.py voice-samples.eg.md --name "Founder"
python3 ../scripts/claim_check.py selftest && python3 ../scripts/voice_profile.py selftest
```

## Companion skills and credits

- [arabic-copy-localizer](../arabic-copy-localizer/SKILL.md) — Egyptian/GCC localization rules (used by the dialect guide).
- [conversion-copywriter](../conversion-copywriter/SKILL.md) — direct-response pages, emails and ads.
- [community/programmatic-seo](../community/programmatic-seo/SKILL.md) — SEO at template scale.
- [customer-research](../customer-research/SKILL.md) — VOC and ICP research that feeds `ideas` and `strategy`.
- [growth-context](../growth-context/SKILL.md) — the shared business context file.
- Repo assets reused, not copied: [Bilingual Content System](../../frameworks/bilingual-content-system.md), [Bilingual Hook Bank](../../swipe-files/hooks/bilingual-hook-bank.md), [Arabic LinkedIn Content Engine](../../prompts/social/arabic-linkedin-content-engine.md), [Content Repurposing Matrix](../../prompts/content/content-repurposing-matrix.md), [Case Study Writer](../../prompts/content/case-study-writer.md), [YouTube Script Outline](../../prompts/content/youtube-script-outline.md), [Lead Magnet Designer](../../prompts/content/lead-magnet-designer.md).
- Credits: the five awareness stages are from Eugene Schwartz, *Breakthrough Advertising* (1966); the stage-to-content mapping, the claim policy and both scripts are original to this repo (MIT).
