# Product page (PDP) audit

Order of review: what the shopper needs to decide, in the order they need it. Each ✗ becomes a finding with its evidence label.

## 1 · Decide it's for me
- [ ] Product name says what it is (not only a brand name).
- [ ] The main benefit in one line, in the customer's words (take phrases from reviews / chats with IDs, see [prompts/cro/review-mining-copy-bank.md](../../../prompts/cro/review-mining-copy-bank.md)).
- [ ] Images: product in use, scale/size reference, close-up of material/texture, what's in the box. First image works as a thumbnail.
- [ ] Video if the product needs demonstrating; captions on (most mobile viewing is muted).

## 2 · Decide it's worth the price
- [ ] Price clear; any "was" price is a real previous price.
- [ ] Offer stated once, clearly (bundle saving vs real single price; threshold for free shipping). Offer economics → [offer-lab](../../offer-lab/SKILL.md).
- [ ] Variant selection (size/colour) is obvious, shows stock, and doesn't reset on error.
- [ ] Size guide / fit help reachable next to the size selector.

## 3 · Decide it's safe
- [ ] Reviews: real, recent, with something verifiable; negative reviews not hidden. Never invent counts or star averages.
- [ ] Delivery time by area, shipping cost, COD availability, return/exchange rule: near the add-to-cart, short.
- [ ] Contact: WhatsApp/chat visible for pre-purchase questions.

## 4 · Act
- [ ] Add-to-cart visible on mobile without hunting (sticky bar is fine if it doesn't hide content).
- [ ] After add-to-cart: clear next step (go to checkout vs keep shopping), cart count updates.
- [ ] Cross-sell, if any, is relevant and doesn't block checkout.

## Common PDP findings and the data that would confirm them

| Observation | Confirm with |
|---|---|
| Shipping cost hidden until checkout | Cart → checkout drop-off; chats asking about shipping |
| No size help | Returns with reason "size"; chats asking about size |
| Reviews look generic / unverifiable | Scroll/tap on reviews; compare CVR of sessions that view reviews (correlation only) |
| Variant errors | Event on "add to cart" errors; recordings |
