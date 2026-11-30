# Mode `channels` — choose channels and check their economics

Two questions, in this order: **can this channel reach our ICP at all**, and **does it pay back with our own numbers**. A channel that looks cheap on clicks can be the most expensive per delivered customer.

## 1 · Shortlist channels that reach the ICP

Start from where the ICP already spends attention and trust, not from what is fashionable. For each candidate, write one line: *who exactly we reach there, and why they would act*.

| Channel family | Often fits | Watch-outs (MENA) |
|---|---|---|
| Paid social (Meta, TikTok, Snapchat) | Consumer products, impulse and visual offers, Gulf youth (Snapchat) | Platform "purchases" ≠ delivered COD orders; dialect matters per country |
| Search (Google) | Existing demand: people already searching the problem | Arabic search volume can be small; check the user's own Search Console / Keyword Planner data |
| Creators / UGC | Trust-heavy products, new categories | One creator is not a test of the format: test 2-3 |
| WhatsApp / owned lists | Repeat buyers, services, B2B | Opt-in only; response time and staffing |
| Communities and groups | Niche B2C, professionals, students | Rules of the group; sell through value, not spam |
| SEO / content | Long-term, search-led categories | Months to results; not a test you read in two weeks |
| Partnerships / white-label / marketplaces | When someone else already owns the customer relationship | See [distribution](distribution.md) and [partner-map](../../partner-map/SKILL.md) |
| Outbound (email, LinkedIn, calls) | B2B with a clear account list | Deliverability, local norms, decision-maker access |

Pick 2-3 channels to probe with equal small budgets, the same offer and the same landing page, for the same period (card A1 in [experiment-cards](../../experiment-coach/references/experiment-cards.md)). Different offers per channel make the comparison meaningless.

## 2 · Channel economics (run the script)

CSV columns, one row per channel, one currency, one period:

```
channel,spend,new_customers,first_order_margin,monthly_margin_per_customer,retention_months_assumed
```

```bash
python3 scripts/growth_calc.py channels channels.csv
python3 scripts/growth_calc.py channels channels.csv --json
```

Formulas (shown in the output too):

- **CAC** = spend ÷ new customers
- **Payback months** = max(0, CAC − first-order margin) ÷ monthly margin per retained customer. "Never" when monthly margin is 0 and the first order doesn't cover CAC.
- **Contribution LTV** = first-order margin + monthly margin × retention months assumed
- **LTV:CAC** = LTV ÷ CAC

Hand-checked case: spend 10,000, 50 customers → CAC 200. First-order margin 80, monthly margin 40 → payback (200 − 80) ÷ 40 = 3 months. Retention 6 months → LTV 80 + 40 × 6 = 320 → LTV:CAC 1.6.

## 3 · Read it honestly

- **Margin, not revenue.** Contribution margin after product cost, shipping, payment/COD fees and returns. If the user only has revenue, compute CAC and stop there.
- **Customer = paying/delivered customer.** In COD markets, use delivered orders, not placed or platform-reported ones.
- **Retention is usually an assumption.** Label it, and rerun at a lower and a higher value so the user sees how much the verdict depends on it.
- **What the user needs, not a rule of thumb.** The right payback is the one their cash allows. Ask: "how many months of margin can you wait to get your money back?" (Experiment Coach asks the same question for its pass line.) Don't quote "LTV:CAC should be 3:1" as a fact for this business.
- **Average ≠ next customer.** This period's CAC says what customers cost on average, not what the next 1,000 EGP buys. Scaling a channel is itself a test: raise budget in a step, watch marginal CAC.
- **Attribution.** Last-click undercounts upper-funnel channels and overcounts search on brand terms. When it matters, a geo or time holdout shows cause; correlation in a dashboard doesn't.

## 4 · Output

The economics table from the script, the assumptions block, a one-line verdict per channel (scale step / keep testing / stop), and the one experiment card. Typical card: "Probe channel X with [budget cap] for [n] customers; pass if CAC ≤ [line from payback need]".
