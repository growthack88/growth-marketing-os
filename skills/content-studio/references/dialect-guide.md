# Dialect guide — Egyptian, White Arabic, English

Used by every writing mode. For localizing existing English copy into Egyptian Arabic, use [arabic-copy-localizer](../../arabic-copy-localizer/SKILL.md); its rules win for ads and landing pages. The register standard comes from [the Bilingual Content System](../../../frameworks/bilingual-content-system.md).

## Pick the register

| Register | Use for | Reader |
|---|---|---|
| **Egyptian Arabic (عامية مصرية)** | social posts, short video, WhatsApp, community, founder-voice content for Egypt | Egyptian audience, or a founder whose brand is Egyptian |
| **White Arabic (عربية بيضاء)** | newsletters, guides, SEO pages, pan-Arab and Gulf audiences, anything read across countries | mixed Arab audience |
| **English** | global SEO, B2B, investors, product docs | non-Arabic or English-first readers |
| **Formal MSA (فصحى)** | legal, formal announcements, official statements only | — |

If `growth-context.md` names a language and dialect, use it. If the user writes in a dialect, answer in it. If unsure, ask once.

## Egyptian Arabic

- Spoken rhythm: short sentences, one idea per line. Read it aloud; if you would not say it to a customer, rewrite it.
- Common markers: مش، ده/دي/دول، إزاي، ليه، عشان، كده، لسه، دلوقتي، عايز، حاجة، بقى، هـ + verb for the future (هنبدأ).
- Negation: «مش» for most, «ما…ش» for verbs (ماقسناش).
- Use «الزبون» or «العميل» as the founder does (check the voice profile).

## White (pan-Arab) Arabic

- MSA grammar and vocabulary that any Arab reader understands, without the heavy formal connectors (avoid stacking «حيث، إذ، لذلك، وعليه»).
- No country-only slang (no «إزاي/شلون»); short sentences; active verbs.
- Keep customer quotes in the dialect they were said in, and say once that you kept them as said. Never "translate" a quote into MSA and keep the quote marks.
- Numbers: Western digits (40%, 99 EGP), as the repo rule says.

## English inside Arabic

- Platform and business terms stay in English, in Latin letters: funnel, offer, pilot, CTA, ROAS, WhatsApp, trial. Never transliterate (no فانل، أوفر، بايلوت). See the repo rule in `docs/AUTHORING.md` §4.
- With the article, write «الـ funnel» (tatweel + space).
- Measure the founder's own ratio with `scripts/voice_profile.py` and stay near it.

## Gulf notes (when the brief asks for Gulf)

- Markers: شلون، وش، ليش، زين، وايد، الحين، أبي/أبغى. Keep it light unless the founder writes this way; White Arabic is the safer default for the Gulf.
- For full GCC dialect ad copy, hand off to arabic-copy-localizer (it supports GCC on request).

## Quick test before sending

1. Does every line sound like the chosen register, start to end (no drifting into فصحى mid-post)?
2. Are English terms in Latin letters, not transliterated?
3. Are quotes in their original words and dialect, with their source ID in the working draft?
