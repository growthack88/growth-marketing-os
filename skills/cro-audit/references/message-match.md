# Message match — does the page keep the ad's promise?

The visitor arrives with the ad still in their head. If the first screen doesn't confirm what the ad said, they assume they're in the wrong place. Use this for `match` mode.

## Inputs

- The ad: text, headline, visual description or screenshot, CTA, offer, the audience it targets, placement.
- The landing page: first-screen screenshot (mobile) and the page text.
- Optional behaviour data: landing-page engagement / bounce **per ad** for the same period (this turns UI observations into supported findings).

## The match grid

Score each row **match / partial / miss**, quoting the exact ad words and the exact page words side by side.

| Element | Ad says | Page first screen says | Score | Fix |
|---|---|---|---|---|
| Product | | | | |
| Main promise / outcome | | | | |
| Offer (price, discount, free shipping, bundle) | | | | |
| Audience cues (who it's for) | | | | |
| Visual (same product shot, colour, model) | | | | |
| Language & dialect | | | | |
| CTA / next step | | | | |
| Urgency or deadline (only if real) | | | | |

## Rules

1. **The offer in the ad must appear on the first screen** with the same numbers. An ad that says "free shipping" and a page that mentions shipping only at checkout is a **miss**.
2. **Same dialect.** An Egyptian-dialect ad landing on formal MSA is a partial match at best; note it as a test idea, not a certainty.
3. **One ad, one page** where possible. If many ads share one page, list which ad promises are missing on it.
4. **Click-to-WhatsApp ads**: the "page" is the first WhatsApp message. The auto-reply must repeat the ad's offer and ask one question that moves to the order; a generic "how can we help?" is a miss.
5. Each miss is a **UI observation** unless per-ad behaviour data shows a gap. Name the data: "engagement rate of this ad's sessions vs the account average, same week".

## Output

The grid, then the 1–3 misses with the highest cost (offer and promise misses first), each passed to `fix` mode.
