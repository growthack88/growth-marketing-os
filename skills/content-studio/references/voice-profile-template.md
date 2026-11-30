# Voice profile — template

Used by mode `voice`. Part A is produced by `scripts/voice_profile.py`; Part B is filled by the model from the same samples, with a quote as evidence for each line. Save the result as `voice-profile.md` next to `growth-context.md` and load it before every `draft`, `edit`, `format` or `repurpose`. Worked example: [examples/voice-profile.eg.md](../examples/voice-profile.eg.md).

## Collect samples

- 5–15 pieces the founder wrote themselves (posts, emails, captions), or a transcript of them talking. At least ~800 words for stable numbers; under ~300 words, say the profile is thin.
- Not ghost-written pieces, not translated pieces, not ads written by an agency.
- One language/dialect per profile. A founder who writes Egyptian on LinkedIn and English in the newsletter gets two profiles.

```bash
python3 scripts/voice_profile.py samples/ --name "Founder name" --out voice-profile.md
```

## Part A — measured (from the script)

Sentence length · short/long share · questions · exclamations · Arabic share · English terms inside Arabic (ratio + list) · emoji per 100 words · how samples open and close · common sentence starts · repeated phrases · lines per paragraph · bullets/numbered lines · dialect markers (Egyptian / Gulf / MSA) and the lean.

## Part B — filled by the model (each line quotes a sample)

- **Who they write for:**
- **Stance / beliefs they repeat:**
- **Tone in three words:**
- **Words and phrases they use (verbatim):**
- **Words they never use / would never say:**
- **How they tell a story (I / we / you):**
- **How they handle numbers and proof:**
- **CTA style:**
- **Do / don't list for drafts:**

## Using the profile

- Drafts stay within about ±30% of the measured sentence length and near the measured question, emoji and English-term rates.
- After drafting, run `voice_profile.py` on the draft alone and compare the two tables; explain any big gap or fix it.
- Update the profile when the founder approves or rewrites a draft: their edits are the best new samples.

## Hard rule

The voice is copied; the experiences are not. A voice profile never licenses a story, a client result, a number or a quote the founder did not give. See [claim-policy.md](claim-policy.md).
