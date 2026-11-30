# Evidence levels for CRO findings

Every finding in a CRO Audit carries **one** label. The label says how much the finding is worth before anyone spends money on it.

| Label (EN) | Label (AR) | What backs it | Allowed wording |
|---|---|---|---|
| **UI observation** | ملاحظة على الواجهة | Only the screenshot, page text or ad. No behaviour data. | "The CTA is below the first screen at 375px." Never "this is why sales dropped." |
| **Supported by behaviour data** | مدعوم ببيانات سلوك | Analytics, funnel steps, heatmaps, recordings, form analytics, support tickets, reviews, with IDs | "62 of 140 sessions in the recordings (REC-…) stop at the shipping step" |
| **Confirmed by test** | متأكد بتجربة | An A/B test, holdout or pre/post with control that isolated the change | "Variant B: +x pts, CI excludes 0 (EXP-12)" |

Rules:

1. A UI observation always names **the data that would confirm it** and the cheapest way to get it (see the table below).
2. Correlation is not cause. "Drop-off is high at step 3" is supported by data; "the coupon field causes it" is a hypothesis until a test isolates it.
3. Quotes from reviews, tickets or interviews keep their ID (`R-014`, `TKT-221`, `INT-3 @12:40`).
4. No benchmark ("average CVR for fashion is…") unless the user gives a named source and year. Otherwise: "compare with your own last 4 weeks".
5. Severity ≠ evidence. A finding can be high-severity and still only a UI observation; say both.

## Which data confirms which kind of finding

| Finding type | Data that would confirm it | Cheapest way to get it |
|---|---|---|
| Content missing above the fold | Scroll depth, click maps on mobile | Free heatmap/recording tool for 1–2 weeks; or GA4 scroll events |
| CTA not noticed / not tapped | Tap map, CTA click-through by device | Event on the CTA tap, split by device |
| Ad → page mismatch | Bounce / engagement by ad or UTM; time to first interaction | Compare landing-page engagement per ad in the ad platform + analytics, same week |
| Price / shipping surprise | Drop-off between cart and checkout steps; "shipping" in tickets or chats | Funnel report by step; search support chats for "شحن" / "shipping" |
| Trust gap (returns, COD, reviews) | Pre-purchase questions in WhatsApp / DMs; review content | Tag the last 50 pre-sale chats by question type |
| Form friction | Field-level abandonment, error messages shown | Form analytics or an event per field error |
| Payment failure | Payment attempts vs successes by method; gateway decline codes | Gateway dashboard export |
| COD refusal (RTO) | RTO by product, city, ad, confirmation outcome | Courier export joined to orders (see cod-operations-analyst) |
