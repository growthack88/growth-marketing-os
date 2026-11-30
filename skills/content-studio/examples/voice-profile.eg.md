<!-- DEMO DATA — fictional, for learning. Part A is the real output of `python3 scripts/voice_profile.py examples/voice-samples.eg.md`; Part B was filled by the model from the same samples. -->

# Voice profile — مؤسس «دفترك» (DEMO)

Built by `voice_profile.py` from 3 samples (117 words, 21 sentences). Part A is measured; Part B is for the model to fill from the same samples, quoting them.

## Part A — measured

| Measure | Value | Use it as |
|---|---|---|
| Average sentence | 5.57 words (median 6) | keep drafts within ±30% |
| Short sentences (≤8 words) | 81% | rhythm target |
| Long sentences (≥25 words) | 0% | ceiling for long sentences |
| Questions | 19% of sentences | how often to ask the reader |
| Exclamations | 0% of sentences | energy ceiling |
| Arabic share of letters | 96% | main language |
| English terms inside Arabic | 2% of words | code-switching level |
| Emoji | 0.85 per 100 words | 👇 ×1 |
| Lines per paragraph | 1.91 (one-line paragraphs 18%) | layout |
| Bullet / numbered lines | 0% / 0% | list habit |

**English terms kept in English:** marketing ×2

**How samples open:** «أول محل فتحته كان» · «الناس فاكرة إن marketing» · «حاجة صغيرة غيرت طريقة»

**How samples close:** «اللي بيضايق الزبون ومحدش شايفه» · «آخر مرة سمعت زبونك امتى» · «التجربة اللي هتعملها الأسبوع ده»

**Common sentence starts:** يعني ×2, ايه ×2, مش ×2

**Repeated phrases:** كل اسبوع ×2

**Dialect markers per 100 Arabic words:** Egyptian 13.04 · Gulf 0.0 · MSA 0.0 → lean: **egyptian**

- Egyptian evidence: مش ×4, ايه ×4, حاجه ×2, ه+verb (future) ×2, عشان ×1, كده ×1, ده ×1
- Gulf evidence: —
- MSA evidence: —

The lean is a word-list count, not a classifier. Shared words (يعني, بس) are not counted.

## Part B — filled by the model from the samples (each line quotes its evidence)

- **Who they write for:** small shop owners and early founders who do the selling themselves (sample 1: «أول محل فتحته كان كشك جنب الجامعة»).
- **Stance / beliefs they repeat:** listen before you sell; small weekly tests beat big plans (sample 2: «بقعد في المحل ساعة كل أسبوع وأسمع بس»; sample 3: «بقيت أعمل تجربة صغيرة كل أسبوع»).
- **Tone in three words:** calm, practical, plain-spoken.
- **Words and phrases they use (verbatim):** «يعني إيه؟» · «لأ.» as a one-word turn · «الزبون» (never «العميل») · «تجربة واحدة. رقم واحد. قرار واحد.»
- **Words they never use / would never say:** فصحى connectors (لذلك، حيث، إذ) · hype words (ثورة، سر، مضمون) · «العميل» · more than one emoji.
- **How they tell a story:** first person singular for their own past («أول محل فتحته»), then turns to «إنت» for the lesson.
- **How they handle numbers and proof:** few numbers; when they use one it is small and concrete («ساعة كل أسبوع»). No percentages in the samples.
- **CTA style:** one direct question to the reader on the last line, sometimes with 👇 (all 3 samples end with a question).
- **Do / don't list for drafts:**
  - Do: one idea per line, 4–8 words per sentence, one question at the end.
  - Do: keep English terms in English («marketing», «pilot», «WhatsApp»).
  - Don't: lists or bullets (0% in the samples), exclamation marks (0%), more than one emoji.
  - Don't: add a story, a client result or a number the founder did not give.

Hard rule carried with this profile: the voice is copied, the experiences are not. Never write a story, client result or number in this voice that the founder did not give.
