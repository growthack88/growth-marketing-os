# Creative diagnosis — fatigue, weak hooks, selling angles, ad-to-page match

Used by the `fatigue` and `page-match` commands and by `decide` when it returns a `fatigue`, `delivery` or `cpa` brief. Thresholds below repeat the ones in [meta.md §5](meta.md) so every command uses the same numbers; they are heuristics, recalibrate on the account's own baseline.

## 1 · Is it fatigue, the auction, or the page?

Compare the current period with the previous one (same length), per **ad**, not per campaign:

| Pattern | Reading | Fix |
|---|---|---|
| Frequency up, CTR down ≥ 20%, CPM steady | **Fatigue** | New angle (different buying driver), not a re-edit |
| Hook rate down ≥ 20%, hold rate steady | **The first 3 seconds** stopped working | New first frame + first line on the same angle |
| Hook rate fine, hold rate falls, CTR low | **The middle** loses people | Re-cut beats 3-15 s: show the product working sooner |
| Hook + hold fine, CTR low | **Offer / CTA** is weak | Test offer framing, price anchor, COD/delivery promise |
| CPM up, CTR steady | **Auction** (season, competitors) | Not a creative problem; see [budget-scaling.md §4](budget-scaling.md) |
| CTR steady, CVR down | **Landing page** or offer | Ad-to-page match (§4), page speed, stock, price |
| CVR fine, delivered share down | **Wrong buyer / over-promise** | Expectation-setting creative (§3) |

Quick screen with totals only: 7-day prospecting frequency > 3 with CTR down > 20% over 14 days → fatigue risk. Hook rate = 3-second views ÷ impressions. Never pause the top-converting ad of an ad set to "rotate"; add new ones next to it.

Ready-to-paste prompt: [Meta Ads Creative Diagnosis](https://github.com/growthack88/growth-marketing-os/blob/main/prompts/paid-ads/meta-ads-creative-diagnosis.md). Post-mortem of a finished campaign: [Campaign Post-mortem](https://github.com/growthack88/growth-marketing-os/blob/main/prompts/paid-ads/campaign-postmortem.md).

## 2 · Selling angles

An angle is **who + the reason they buy**, before any hook or format. Diagnose angles, not fonts.

1. Pull reasons to buy from real words: reviews, comments, WhatsApp chats, sales-call notes, refusal reasons from the call centre. Keep the source ID for every quote.
2. Group them into drivers (save money, save time, status, fear of missing out, trust/proof, gift, problem relief).
3. One angle per driver; 3 hooks per angle; test angles against each other, hooks within an angle.
4. A "new creative" after fatigue means a **new driver**, not the same video with a new caption.

Build the grid with the [Ad Angle Matrix prompt](https://github.com/growthack88/growth-marketing-os/blob/main/prompts/paid-ads/ad-angle-matrix.md); see what competitors run with the [Competitor Ads Teardown](https://github.com/growthack88/growth-marketing-os/blob/main/prompts/paid-ads/competitor-ads-teardown.md). Pipeline and hook archetypes: [creative-system.md §1-2](creative-system.md).

## 3 · COD: creative that drives refusals

High return/RTO from one campaign while others are normal usually means the ad attracts the wrong buyer or promises more than the product delivers. The brief:

- Qualifying hook that names the exact buyer (and, if useful, who it is not for).
- Full price including delivery, "pay on delivery", delivery time, on screen.
- The product as it arrives (real size, packaging), not only the hero shot.
- Measure on delivered share and real CPA, not CTR: a qualifying hook can lower CTR and still win.

## 4 · Ad-to-page match

Before blaming the ad for a low CVR, check the page repeats the ad:

| Check | Pass when |
|---|---|
| Promise | The ad's main claim is the page headline (above the fold on a 375 px phone) |
| Price and offer | Same price, same bundle, same discount, same delivery fee |
| Language | Same dialect and tone; an Egyptian ad does not land on Gulf or formal Arabic copy |
| Visual | The product/variant in the ad is the first image |
| Proof | The proof shown in the ad (review, demo) is on the page |
| Path | One CTA; COD form or WhatsApp button visible without scrolling; page loads fast on mobile data |

Full page review: hand off to the `cro-audit` skill.

## 5 · Dialects — when they matter

Dialect matters for hooks, voice-over and on-screen text in consumer ads: Egyptian for Egypt, Saudi/Gulf for KSA and the Gulf, Levantine for the Levant, Darija only with a native writer. Formal Arabic (فصحى) fits finance, government, healthcare and premium/B2B. It matters less for product names and numbers. Split ad sets by country and language so results are readable. Details: [mena-market-playbook.md §2](mena-market-playbook.md); copy limits per platform: [creative-system.md §5](creative-system.md).
