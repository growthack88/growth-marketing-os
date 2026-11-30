# Design a win-back (`winback`)

## 1 · Segments

Build segments from data, not from a single "inactive" list:

| Segment | Store definition | Subscription definition |
|---|---|---|
| Slipping | one-time buyers between the median and p75 gap | active users whose activity dropped below their own usual level |
| Win-back | one-time buyers between p75 and p90 | cancelled in the last 30–90 days |
| Lapsed | past the p90 gap | cancelled more than 90 days ago |
| Valuable lapsed | lapsed with high first-order value or ≥ 2 past orders | lapsed on a higher plan or with long tenure |

Exclude: people without consent for the channel, open complaints or refunds, refused COD deliveries (they may need a different offer, or none).

Counts for a store come from `retention.py repeat` ("one-time buyers by window").

## 2 · Timing

From the user's own percentiles (`repeat`): nudge at the median gap, win-back at p75, last call at p90, then stop. For subscriptions: day 7 after cancel (fix a reason), day 30 (what's new), day 90 (last call). All are starting hypotheses.

## 3 · Offer

Start **without a discount**. A discount is paid on every returning order in the treated group, including the people who would have come back anyway. Test the discount only after the message-only version shows a lift, and test it against message-only.

## 4 · The maths

```bash
python3 scripts/retention.py winback --segment 400 --baseline-return 13.5 --expected-lift 25 \
    --margin-per-order 140 --holdout-share 0.2 --cost-per-contact 0.5 --discount-per-order 30
```

| Item | Formula |
|---|---|
| Treated / holdout | segment × (1 − h) / segment × h |
| Orders anyway | treated × baseline return |
| Orders with the send | treated × baseline × (1 + lift) — or + lift points with `--lift-points` |
| Incremental orders | orders with the send − orders anyway |
| Incremental profit | incremental orders × margin − treated × cost per contact − orders with the send × discount |
| Break-even relative lift | (cost per contact + discount × baseline) ÷ (baseline × (margin − discount)) |
| Can the holdout detect it? | per-arm n for baseline vs baseline × (1 + lift), then total N = n × (1/h + 1/(1−h)) ÷ 2, compared with the segment |

Hand-checked case (selftest): segment 1,000, baseline 5%, lift +40%, margin 100, holdout 20%, 1 per contact → treated 800, orders anyway 40, with send 56, incremental 16, profit 16 × 100 − 800 = 800.

- **Baseline return** comes from data: `repeat` prints the share who came back between day p75 and p75 + 30 with no special send. Otherwise use a past holdout. Never a benchmark.
- **Expected lift** is always an **assumption**; the holdout measures the real one. Show the break-even lift next to it.

## 5 · Impact metric and holdout

- **Primary:** return rate (orders, or reactivations) within a fixed window after the send, treated vs holdout, read **by assignment** (everyone assigned counts, even if the message failed).
- **Guardrails:** opt-outs, blocks, spam complaints, refund/return rate of the returning orders, margin per returning order.
- **Holdout share:** 10–20% when the segment is large and you want most of the value; 50% when you need an answer fast. If the script says the holdout cannot detect the assumed lift, keep it anyway, read it as directional, and pool several periods.
- Decide the holdout **before** launch with a rule (e.g. customer ID ending in 0 or 1 = 20%), never by hand.

## 6 · Output

Segments with counts · timing · offer · channel and message source ([win-back email prompt](../../../prompts/email/winback-reactivation-sequence.md), [COD WhatsApp scripts](../../../swipe-files/whatsapp/cod-whatsapp-script-bank.md), [subject lines](../../../swipe-files/subject-lines/bilingual-subject-line-bank.md)) · the maths table · the decision rule · the log entry. Worked example: [store example](../examples/store/README.md).
