# Claim policy

Applies to every mode that writes or edits text. It is the repo's evidence rules (`docs/AUTHORING.md` §3) applied to content.

## Never invent

- **A personal experience** ("I helped…", «عملت…», «ساعدت…») the founder did not tell you.
- **A customer testimonial or quote** («عميل قالي…», "our clients say…") that is not in an interview, review, message or note the user gave.
- **A number**: results, percentages, prices, counts, dates, benchmarks, "studies show". If the user did not give it and no named source has it, it does not go in.

When the piece needs something that is missing, write `[needs data: what exactly]` in the working draft and list it at the end. Do not soften an invented claim into "around", "almost", "many" or «كتير» to slip it through.

## Every claim keeps its source

| Claim | Keep in the working draft | In the published piece |
|---|---|---|
| number from the user's data | file + line, or sheet + cell | the number; the source if the reader needs it |
| computed number | `[computed: 11/38*100]` | the number (the checker verifies the formula) |
| quote from an interview | ID + time: `INT-5 @11:15` | the quote verbatim, original dialect; ID optional |
| translated quote | `[source: INT-5 @11:15, translated]` | mark it as translated |
| outside fact or stat | `[source: publisher, title, date, URL]` | the source named in the text or a link |
| the founder's story | the notes line it comes from | the story, in their words |
| a guess | `[assumption]` | removed, or said plainly as a guess |

Quotes are word for word. A paraphrase loses its quote marks.

## Labels for findings and strategy claims

**confirmed by data** · **supported (partial data)** · **hypothesis — verify with X**. Correlation is not cause: name the test that would prove it (holdout, A/B, pre/post with a control).

## Research mode

- Use the host's web search or browsing if it has one; cite publisher, title, date and URL for every fact. Prefer primary sources (the study, the official report) over blogs quoting them.
- If the host cannot browse, say so and ask the user for the sources, or list what to look up. Never fill a gap from memory with a specific figure.
- Mark anything older than 2 years or from a different market (e.g. US data used for Egypt) as such.

## The checker

Before handing back any draft that has numbers, quotes or first-person stories, run:

```bash
python3 scripts/claim_check.py draft.md --source notes.md --source interview.md
```

- **TRACED:** found in a source; still read the line for stories and testimonials.
- **PARTIAL:** same value with another unit, or a reworded quote/story: fix or confirm.
- **MARKED / CITED:** honest markers; resolve them before publishing.
- **UNVERIFIED:** fix it — add the source, show the formula, mark it `[needs data]`, or cut it. Exit code 1 means at least one is left.

The checker reads text only and matches words and figures; it does not judge whether a source is true. A clean report is necessary, not sufficient.
