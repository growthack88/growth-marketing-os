# `voc` — voice of customer with a quote-linked evidence table

Goal: from raw customer words to a table where every number points to rows someone can open. Depth on interpretation (pains, triggers, status quo, buying roles): [voice-of-customer-synthesis](../../community/voice-of-customer-synthesis/SKILL.md).

## 1 · Collect the right mix of sources

A store's 5-star reviews are the most biased source it has. Ask for at least two of these, and tag each row with its `source`:

| Source | What it shows best | Bias |
|---|---|---|
| Ad comments (Facebook, Instagram, TikTok) | Pre-purchase doubts, trust, price, "where is it sold" | Loud, many non-buyers |
| WhatsApp / DM questions before ordering | Exact blockers in the buyer's words | Only people who bothered to ask |
| Courier refusal reasons (COD) | Why an order died at the door | Short, written by the courier, not the customer |
| Site / marketplace reviews | Post-purchase experience | Skews to extremes; 1–3 stars carry the objections |
| Support tickets, return reasons | Defects, fit, delivery, service | Only problems |
| Interviews (with timestamps) | The why, the alternatives, the trigger moment | Small n; leading questions |
| Survey open answers | Scale | Answers depend on the question |

## 2 · Prepare the CSV

`id, source, text` are required; `rating, segment, date` are optional. One customer statement per row. Keep the dialect exactly as written. Lines starting with `#` are comments. IDs: `R-001` for reviews, `C-001` comments, `W-001` WhatsApp, `INT-3 @12:40` for interviews — any unique string works.

## 3 · Run the first pass

```bash
python3 scripts/voc_tag.py reviews.csv                         # Markdown report
python3 scripts/voc_tag.py reviews.csv --json > tags.json      # for further work
python3 scripts/voc_tag.py reviews.csv --add-tags product.json # add product-specific tags
python3 scripts/voc_tag.py reviews.csv --tags my-dictionary.json  # replace the dictionary
```

Dictionary format: see [tags.json](tags.json). Keywords match the start of a word after normalisation; end with `$` for a whole word only; phrases match in order. Put polarity in the keyword ("غالي", "worth"), never a neutral word ("سعر", "delivery").

## 4 · Read and correct (required)

The script's counts are a draft. Before any conclusion:

1. **Untagged rows:** read each. Assign a tag or leave it as "other" (questions about colour, sizes in stock…).
2. **Possible-negation rows:** "مش غالي" is not a price objection; "من غير صداع" is a pain-relief motive, not a complaint. Fix.
3. **Questions vs complaints:** "هي عالية؟" is a pre-purchase worry, "طلعت عالية" is a post-purchase defect. Both are size/fit; note which, because the fix differs (page info vs product range).
4. **Spot-check 1 in 5 tagged rows**, all rows of the top two objections.
5. Report both counts: `count (script)` and `count (after reading)`, and list every change as `ID: old → new — reason`.

## 5 · Evidence table (output)

| tag | count (script) | count (read) | share of all rows | segments | quote IDs | verbatim quote |
|---|---|---|---|---|---|---|

Share = rows with the tag ÷ all rows (say the denominator). Average rating only with its n. One verbatim quote per tag, with its ID, never paraphrased.

## 6 · Words to reuse

Pull 5–10 exact phrases customers use for the problem, the outcome and the doubt. These become hooks and headlines (handed to [mena-ads](../../mena-ads/SKILL.md) `copy`). Keep the ID next to each phrase.

## 7 · Labels

- **confirmed by data:** several rows from more than one source say it.
- **supported (partial data):** clear in one source or a few rows.
- **hypothesis — verify with X:** an inference (e.g. "people refuse at the door because they can't open the box") that needs a test, interviews or courier data.
