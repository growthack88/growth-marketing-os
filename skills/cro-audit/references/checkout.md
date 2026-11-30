# Checkout audit — including COD, Click-to-WhatsApp and MENA payment notes

## 1 · Steps and friction
- [ ] Count the steps and fields from cart to confirmation. List each field; mark the ones the business doesn't need to deliver or collect.
- [ ] Guest checkout available.
- [ ] Total (items + shipping + any COD fee) shown before the last step.
- [ ] Promo-code field doesn't send people off to search for codes (collapse it behind a link).
- [ ] Errors are inline, specific, and keep what the user typed.
- [ ] Confirmation page / message says what happens next (confirmation call or WhatsApp, delivery window, how to pay).

## 2 · Cash on delivery (COD)
- [ ] COD shown as an option before checkout if it's offered (on the PDP and cart), with any COD fee stated.
- [ ] Phone number is validated for the country; it's the order's lifeline for confirmation and delivery.
- [ ] Address capture fits informal addresses: area/district list, building, floor, landmark, optional location pin.
- [ ] Order confirmation (call or WhatsApp) is quick and the message says it's coming. RTO is a checkout outcome too: a placed order that's refused is not a sale. Analyse RTO with [cod-operations-analyst](../../cod-operations-analyst/SKILL.md); price prepaid incentives with [offer-lab](../../offer-lab/SKILL.md).
- [ ] Don't measure checkout success by placed orders alone in COD markets; ask for delivered orders.

## 3 · Click-to-WhatsApp (CTWA) as the checkout
When the ad opens WhatsApp instead of a page, the chat is the funnel. Audit it like a checkout:
- [ ] First auto-reply repeats the ad's offer and asks one question that leads to the order (variant, city).
- [ ] Response time during the hours ads run (ask for the business's own data; don't assume a target).
- [ ] A short order template (name, phone, area, address, variant, quantity) the agent sends, then a summary with the total before confirming.
- [ ] Opt-in respected for follow-ups; no spam broadcasts.
- [ ] Track it: chats started → qualified → order taken → delivered, per ad. Without this, every finding is a UI observation.

## 4 · Payment methods (MENA notes)
Offer the rails people in that country actually use, and **confirm current options with the payment provider; don't assume**:
- Egypt: cards, mobile wallets, instant bank transfer (e.g. InstaPay), installment / BNPL providers, and payment links from local gateways; COD remains common.
- Saudi Arabia: mada cards, Apple Pay, credit cards, BNPL providers; COD in some categories.
- UAE and the Gulf: cards, Apple Pay / Google Pay, BNPL providers; COD in some categories.

Checks:
- [ ] Logos of accepted methods on the PDP / cart, not only at the last step.
- [ ] Payment failure path: a failed card shows a clear retry and an alternative method, not a dead end.
- [ ] Ask for payment attempts vs successes by method before blaming the page (gateway data = supported by behaviour data).
- [ ] Prices and totals in the local currency, with Western digits if the site uses them consistently.
