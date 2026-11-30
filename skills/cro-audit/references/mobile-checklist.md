# Mobile review checklist — by screen fold

Use with screenshots the user uploads (ideally a full-page capture at 375–414px width, plus each checkout step). Review **one fold at a time** (one fold = one phone screen of height, about 650–800 px of content). For every item answer ✓ / ✗ / can't tell from the screenshot. Every ✗ becomes a finding labelled **UI observation** (see [evidence-levels](evidence-levels.md)) with the data that would confirm it.

Ask for: device/width, the ad or link the visitor came from, and whether the screenshot is logged-out and with the real promo state. A desktop screenshot is not a mobile review; say so and ask for mobile.

## Fold 1 — the first screen (decides whether they scroll)

- [ ] The product / offer is named in plain words, in the visitor's language and dialect.
- [ ] The promise matches the ad that sent them (see [message-match](message-match.md)).
- [ ] Price is visible, or the reason it isn't is clear (e.g. "from").
- [ ] One primary CTA is visible without scrolling, thumb-reachable, at least ~44px tall, with a verb ("اطلب دلوقتي", not "Submit").
- [ ] The hero image shows the product in use or the result, not a logo or stock texture.
- [ ] No popup, cookie bar or app banner covers more than a small part of the screen on load.
- [ ] Text is readable without zoom (body ≥ 16px); contrast is sufficient.
- [ ] RTL is correct: text aligned right, icons mirrored where they imply direction, numbers readable.

## Fold 2 — proof and objections

- [ ] The top 2–3 objections for this product are answered (fit/size, quality, delivery time, payment, returns).
- [ ] Real reviews or proof near the CTA, with something verifiable (name/city/photo/date). No invented counts.
- [ ] Delivery time and cost by area, and whether COD is available, stated before the cart.
- [ ] Return / exchange policy summarised in one line, linked to the full policy.

## Fold 3+ — detail and second chance

- [ ] Details (ingredients, sizes, specs) are scannable: short lines, bullets, size chart readable on a phone.
- [ ] A repeat CTA appears after the proof section; a sticky add-to-cart bar doesn't hide content or the WhatsApp button.
- [ ] FAQ answers the questions people actually ask in chats (ask the user for the last 20–50 pre-sale questions).
- [ ] Contact route is visible (WhatsApp / chat) for people who need to ask before buying.

## Cart and checkout screens

- [ ] Total including shipping is shown before the final step (no surprise at the end).
- [ ] Guest checkout; no forced account.
- [ ] Phone field accepts local formats; address fields fit the country (district/area lists, landmark field where addresses are informal).
- [ ] Numeric keyboard for phone; autofill works; error messages say how to fix the field.
- [ ] Payment methods people use are shown with their logos (see [checkout](checkout.md)).
- [ ] The final button says what happens ("أكد الطلب — الدفع عند الاستلام").

## Speed and stability (from what a screenshot can't show)

A screenshot can't show speed or layout shift. If the user worries about speed, ask for a PageSpeed Insights / Lighthouse mobile report or field data, and label speed findings accordingly.
