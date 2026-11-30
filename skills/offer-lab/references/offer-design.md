# Offer design notes — pricing, discounts, free shipping, bundles, COD

No benchmarks here on purpose: there are no reliable public numbers for how much a discount or free shipping lifts conversion in a given MENA category. Every lift is the user's to measure. This file gives the levers and the traps.

## 1 · What each offer really costs

| Offer | Who pays | Hidden cost | Watch |
|---|---|---|---|
| % discount | every unit, including buyers who would have paid full price | trains customers to wait for sales; lowers the anchor | margin per order, repeat rate at full price |
| Fixed-amount discount | every order | hurts low-price items most | margin per order on the cheapest SKU |
| Free shipping (all orders) | the store absorbs S on every placed order | RTO orders now cost shipping with no fee collected to soften it | return / RTO rate, contribution per visit |
| Free shipping over a threshold | only orders that reach T | customers pad orders with items they return; threshold set below AOV just gives margin away | share of orders at or just above T, AOV, return rate |
| Bundle (n for B) | the bundle discount, only on bundle orders | cannibalises single sales; dead stock if the bundle mixes slow SKUs | attach rate, AOV, units per order, stock |
| Prepaid incentive (COD markets) | the incentive on prepaid orders | a payment fee replaces the COD fee | RTO on prepaid vs COD, payment fee |

## 2 · COD changes the maths

- A placed COD order is a "maybe". Shipping is paid on the way out whether or not the customer accepts. That's why `offer_calc.py` charges S on every placed order and revenue only on the delivered share.
- An offer that raises orders but also raises refusals can lose money. Always ask for the return/RTO rate per offer if the user has it; otherwise flag it as the guardrail.
- Confirmation calls / WhatsApp confirmation before dispatch reduce RTO; if the user has a confirmation step, the relevant rate is RTO **after** confirmation, and cancelled-before-dispatch orders cost nothing in S. Ask which definition they use (see [cod-operations-analyst](../../cod-operations-analyst/SKILL.md)).
- Prepaid incentives (a small discount or a gift for paying online) are worth testing when RTO is high. The script handles them as a discount with its own `return_rate` and `payment_fee`.

## 3 · Choosing a threshold for free shipping

1. Get the order-value distribution (not just AOV). The threshold only works if a meaningful share of orders sits just below it.
2. Candidate threshold = a price point one item above the most common basket. Avoid a threshold that most orders already clear.
3. Run `offer_calc.py` with `qualify_share` from the distribution (orders already above T + an assumption for those who will add an item). Read the **break-even AOV**: if the expected AOV is not clearly above it, the offer is a margin giveaway.

## 4 · Pricing and anchoring (link out)

- Price tiers, value metrics, pricing pages: the `pricing` skill if installed, and [prompts/cro/pricing-page-optimizer.md](../../../prompts/cro/pricing-page-optimizer.md).
- Anchors, decoys, framing ("save 100" vs "17% off"): [community/marketing-psychology](../../community/marketing-psychology/SKILL.md). Use them honestly: no fake "was" prices, no fake countdowns.

## 5 · Honest offers only

- A "was" price must be a price the product really sold at.
- Scarcity and deadlines must be real.
- Bundle savings are stated against the real single price.
- Free-shipping thresholds and return rules are visible before checkout, not at the last step.
