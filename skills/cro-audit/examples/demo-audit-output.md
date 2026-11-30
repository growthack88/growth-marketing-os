# Output — CRO Audit of the fictional Leeza serum page

> DEMO DATA — fictional, for learning. Produced from [demo-pdp-and-ad.md](demo-pdp-and-ad.md) with the modes `match`, `mobile`, `page`, `funnel` and `fix`.

**Verdict:** the ad promises free shipping; the page charges 60 EGP unless the order is over 900 and hides it in a collapsed tab, then adds a 15 EGP COD fee on the last step. Fix the promise mismatch first, then test it.

## 1 · `match` — ad vs page first screen

| Element | Ad says | Page first screen says | Score | Fix |
|---|---|---|---|---|
| Product | «سيروم ليزا بفيتامين C» | «Leeza Vitamin C Brightening Serum 30ml» (English) | partial | Arabic name first, same words as the ad |
| Main promise | «بشرتك باهتة من الشمس والمواصلات» | none | miss | One line under the title repeating the promise |
| Offer | «شحن مجاني لحد باب البيت» + «الدفع عند الاستلام» | none; shipping 60 EGP under 900 inside a collapsed tab | **miss** | See F1 |
| Visual | orange bottle, in-car use | white bottle on white | partial | Same bottle shot as the ad as image 1 |
| Dialect | Egyptian | formal Arabic description | partial | Test idea, not a certainty |
| CTA | Shop now | no CTA on screen 1 | miss | See F2 |

## 2 · `mobile` — by fold (390px screenshots)

- **Fold 1:** app banner takes about a third of the screen; no CTA; price shown without shipping or COD info. → F2, F3
- **Fold 2:** description in formal MSA; shipping and returns collapsed. → F1
- **Fold 3:** «4.8 ★ (1,200 تقييم)» with no names, dates or photos: can't be verified from the page. Ask the owner for the review source; never repeat the count in new copy until it's confirmed.
- **Checkout:** email required (COD orders are confirmed by phone); one free-text address field; COD fee first shown on the last step. → F4

## 3 · `page` — PDP and checkout findings

| # | Finding | Evidence label | Data that would confirm it |
|---|---|---|---|
| F1 | Ad promises free shipping; page charges 60 EGP under 900 EGP, inside a collapsed tab | **Supported by behaviour data** (partial): 14 of 31 pre-sale chats ask whether shipping is free (WA-03, WA-07, WA-11 …) | Cart → checkout drop-off by order value; replay of sessions that open «الشحن والاسترجاع» |
| F2 | No CTA on the first screen; app banner pushes content down | UI observation | Scroll depth and CTA tap rate on mobile for this campaign |
| F3 | Hero image differs from the ad's bottle | UI observation | Engagement of this ad's sessions vs other ads to the same page, same week |
| F4 | COD fee (15 EGP) first shown at the payment step; email required | UI observation | Drop-off at the payment step by method; field abandonment on email |

## 4 · `funnel` — where it dropped (last 4 weeks vs previous 4)

| Step | Last 4 weeks | Previous | Change |
|---|---|---|---|
| PDP → add to cart | 540 ÷ 6,200 = 8.71% | 560 ÷ 6,300 = 8.89% | −0.18 pts |
| Cart → checkout started | 310 ÷ 540 = 57.41% | 360 ÷ 560 = 64.29% | −6.88 pts |
| Checkout → order placed | 190 ÷ 310 = 61.29% | 238 ÷ 360 = 66.11% | −4.82 pts |
| Placed → delivered | 141 ÷ 190 = 74.21% | 181 ÷ 238 = 76.05% | −1.84 pts |

- **Supported by behaviour data:** the drop is concentrated after add-to-cart (cart → checkout −6.88 pts, checkout → order −4.82 pts), the two steps where the shipping fee and COD fee appear. The top of the page (PDP → cart) barely moved.
- **Hypothesis — verify with an A/B test:** the shipping surprise (F1) causes the cart drop. The numbers show *where*, not *why*; something else changed in the same weeks (prices, courier, a new ad set) could explain it. Ask the owner what changed between the two periods.
- **Not testable yet:** whether these differences are beyond normal week-to-week noise. Run `python3 skills/experiment-coach/scripts/exp_calc.py significance --a-conv 360 --a-n 560 --b-conv 310 --b-n 540` for the cart step before treating it as a real drop.
- Deeper decomposition → [funnel-decomposition](../../funnel-decomposition/SKILL.md).

## 5 · `fix` — F1 turned into an exact change

- **Change (text):** under the price on fold 1, add one line: «شحن 60 جنيه — ومجاني للطلبات فوق 900 · الدفع عند الاستلام (+15 جنيه)». Change the ad to the same offer, **or** change the offer to match the ad. Don't leave them different.
- **Decision needed from the owner (business, not design):** make shipping free for everyone (as the ad says) or keep the threshold and fix the ad? Price both with [offer-lab](../../offer-lab/SKILL.md): `python3 skills/offer-lab/scripts/offer_calc.py compare --price 450 --product-cost <cost> --shipping-cost <courier cost> --shipping-fee 60 --payment-fee <COD fee %> --return-rate 25.8% --cvr <orders ÷ sessions> --offer "free_shipping" --offer "free_shipping threshold=900 qualify_share=<share>"`. Return rate 25.8% = 1 − 141 ÷ 190 (placed → not delivered, last 4 weeks); confirm it uses the same definition as the store. Product cost, courier cost and fee are `[needs data]`.
- **Hypothesis:** If the first screen states the real shipping cost and COD fee, the share of carts that start checkout will rise, because 14 of 31 pre-sale chats ask about shipping (WA-03 …) and the drop sits at the steps where the fees appear.
- **Primary metric:** delivered orders ÷ sessions (not placed orders, because COD refusals count).
- **Success line:** set from the economics (offer-lab break-even) before the test, not from a benchmark.
- **Guardrail:** placed → delivered rate must not fall (stated fees may lower refusals; hiding them may raise them).
- **Test:** A/B on this campaign's traffic, full weeks; sample from `exp_calc.py ab --baseline <cart→checkout rate> --mde <smallest change worth it>`; hand to [experiment-coach](../../experiment-coach/SKILL.md).

F2–F4 follow the same `fix` format; ask before writing all of them.
