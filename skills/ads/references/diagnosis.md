# Full-funnel diagnosis — from the goal to the step that leaks

Used by `/ads audit` and `/ads funnel`. Work in the order below. Do not judge a campaign before sections 1 and 2 are done: a number that is measured wrong produces a confident wrong decision.

## 1 · Start from the goal and the optimisation event

For each campaign write one line:

| Field | Question |
|---|---|
| Business goal | Which success definition from `business-models.md` does this campaign serve? |
| Campaign objective | What did the buyer tell the platform to do? |
| Optimisation event | Which event is the delivery system chasing? |
| Distance | How many steps lie between that event and the success definition? |

Findings to raise immediately:

- The optimisation event is far from the success definition (for example optimising to link clicks or to add-to-cart while judging on delivered orders). The platform is doing what it was asked.
- The event fires too rarely for the platform to learn from; compare event volume per ad set per week with the account's own stable ad sets.
- Different campaigns in one comparison optimise to different events. Compare them only on the shared business metric.

## 2 · Measurement quality checks

Run `check` first; then confirm by hand. Record each result as pass / fail / unknown with the evidence.

| Check | How to test | What a failure looks like |
|---|---|---|
| Duplicate events | Platform purchases vs store orders for the same days; event count per order id; browser + server events without a shared event id | Platform purchases well above store orders; two purchases seconds apart |
| Missing events | Store orders with a paid UTM vs platform conversions; orders via payment redirect or app | Platform well below store for paid-tagged orders |
| UTMs | Open the live ads' destination URLs; look for missing, inconsistent or overwritten parameters; redirects that drop them | Paid orders landing in "direct" or "(not set)" |
| Currency | Account currency vs event value currency vs store currency | Conversion value off by an exchange-rate factor |
| Value sent | Does the event carry the order value, with or without shipping, tax, discount? | ROAS that cannot be reconciled with store revenue |
| Attribution windows | Read each platform's setting; note click and view windows | Two platforms compared on different windows; a view-heavy channel looking strong |
| Conversion lag | Account's own time from click to conversion (and to delivery or payment) | Recent days look weak only because they are not finished |
| Pixel vs server | Is a server-side source present, deduplicated, with match parameters? | Large gap between browser and server counts; low match quality |
| Timezone | Ad account vs store vs analytics | Daily numbers that never match but weekly ones do |
| Consent / blockers | Share of sessions without analytics consent, if known | Analytics well below platform clicks across all channels |

For the per-platform signal checklist and COD-specific measurement load `mena-ads/references/tracking-measurement.md` (sections 1, 2, 5) if installed; for event design load `analytics-measurement`.

If a check fails, the first decision of the report is the measurement fix, and every later number carries that caveat.

## 3 · Platform numbers vs real orders

- Each platform claims a conversion by its own rules. Two platforms can both claim the same order. **Never add the conversions of two platforms and call the total unique customers or unique orders.**
- The count of real orders comes from the store, payments or CRM. Platforms explain where to look; the business source says how many.
- Reconcile in a table per period:

| Row | Value | Source |
|---|---|---|
| Orders in the business source | n | Store / CRM |
| Of which tagged to paid channels (UTM / click id) | n | Store |
| Conversions claimed by each platform | n per platform | Platform |
| Sum of claims ÷ real orders | ratio | Calculated; a ratio above 1 shows overlap, not extra orders |
| Blended cost per real order | Total ad spend ÷ real orders | Calculated |

- Explain a gap with the checks in section 2 before blaming performance: windows, view-through, duplicates, lag, cancelled or unconfirmed orders, cross-device.
- Use blended cost per real outcome as the anchor, platform-attributed numbers to rank campaigns inside one platform.

## 4 · Analysis by campaign type

**Search (and Shopping queries)**

1. Intent: group search terms into brand, competitor, category, problem, irrelevant. Spend share and conversions per group, each as numerator / denominator.
2. Search terms: terms with spend and no conversion beyond the account's own typical clicks-per-conversion; candidates for negatives. Terms converting that have no dedicated ad group.
3. Conversion quality per group: do conversions from this group become delivered orders, qualified leads, paying users? Join on campaign / UTM in the business source.
4. Brand vs non-brand always separated. Brand demand is partly created elsewhere.
5. Match between query, ad text and landing page.

**Paid social (Meta, TikTok, Snapchat, others)**

The creative is the targeting. Look at the ad itself, not only its row of numbers.

| Element | What to read | Evidence |
|---|---|---|
| Angle | Which problem, desire or objection does it lead with? Is the account running one angle many times? | Watch / read the top-spend ads |
| Hook | First seconds or first line; early view rate vs the account's own median | Video view columns |
| Offer | Is the price, bundle or guarantee stated in the ad, and is it the same on the page? | Ad vs page |
| Frequency | Rising frequency with falling click rate and rising cost in the same ad set | Trend over weeks, not one day |
| Format mix | Share of spend by format; whether one ad carries most of the spend | Ad-level spend share |
| Comments | Repeated objections and questions | Read them on the live ad |

For fatigue signs and the creative brief system load `mena-ads/references/creative-diagnosis.md` and `creative-system.md` if installed.

**Shopping and marketplaces**

1. Feed: titles, images, categories, missing attributes, disapproved items.
2. Product page: the SKU with spend opens to the right variant, in stock, with the advertised price.
3. Price: against the same product from other sellers visible on the same results page at analysis time.
4. Availability: spend on out-of-stock or low-stock items; best sellers without impressions.
5. Spend concentration: SKUs taking spend without orders, using the account's own clicks-per-order as the yardstick.

## 5 · Landing-page inspection protocol

Which pages: the real destination URL of the top-spend ads (copy it from the ad, with its parameters), plus any ad whose numbers show a leak after the click. Not the homepage unless the ad lands there.

How: browser tools in the session, mobile viewport first, then desktop only if desktop carries real spend. Read only: do not submit real orders or forms without the user's yes; use the client's test method if a full checkout test is needed.

| Step | Check |
|---|---|
| Load | Time until the first screen is usable on mobile; layout shift; blocking popups |
| First screen | Without scrolling: what it is, for whom, price or offer, one clear action |
| Ad-promise match | The headline, product, price and visual the ad promised appear on the first screen |
| Offer and price | Price, currency, what is included, delivery cost and time, visible before the form |
| Proof | Reviews, numbers, photos, guarantees that are specific and believable |
| Objections | Returns, delivery, payment, sizing, "is this real" answered near the action |
| CTA | One primary action, visible, repeated, wording that says what happens next |
| Form / checkout | Field count, required fields, phone format, error messages, steps to finish, guest checkout |
| Egypt / GCC | Arabic copy that reads natively, RTL layout intact (alignment, icons, numbers, mixed English terms), local currency and price, local payment methods (COD, cards, wallets, instalments as relevant to the market), city / area fields that match the country |
| Tracking | Page view, add to cart, checkout and purchase events fire once each (network / tag view) |

Record for every finding: page URL, device and viewport, the step where friction appeared, what was seen, a screenshot saved under the client's `evidence/`. A finding without page + device + step is an opinion.

For a full conversion review load the `cro-audit` skill; for rewriting the copy, `conversion-copywriter` (each if installed).

## 6 · Step-to-step conversion

Run `funnel`. Build the chain that fits the model, for example: impressions → outbound clicks → landing page views → add to cart → checkout started → order placed → confirmed → delivered.

Rules:

- Every rate is shown as numerator / denominator, with period and source. No bare percentages.
- Use one source per step where possible; when a step changes source (platform → store), say so, because part of the "drop" is the measurement seam.
- Compare each step with the same step in the account's own earlier period and across campaigns; the biggest relative drop against baseline is the lead, not the lowest absolute rate.
- Segment the leaking step by device, placement, campaign, landing page, city and new vs returning before naming a cause.
- Small denominators: say the count and that the rate is not stable yet.

## 7 · A big drop: ranked candidate causes and the separating check

List candidates from most to least likely for this account, and next to each the single check that would confirm or remove it. Check measurement and speed before rewriting creative.

| Drop | Candidates (typical order) | Check that separates them |
|---|---|---|
| Outbound clicks → landing page views | Slow load; tracking not firing on landing; redirect chain; accidental clicks from a placement | Load time on mobile; tag fires on the landing URL; gap by placement and device. Only then touch the ad |
| Landing page views → add to cart | Promise mismatch; price shock; weak first screen; wrong audience | Section 5 on the exact URL; rate by ad (same page, different ads) vs by page (same ad, different pages) |
| Add to cart → checkout started | Shipping cost revealed late; forced account; cart bugs | Walk the cart on mobile; rate by device and browser |
| Checkout started → order placed | Payment method missing or failing; long form; validation errors; total differs from expected | Test each payment method; field-level errors; rate by payment method |
| Order placed → confirmed (COD) | Slow or single call attempt; fake or impulsive orders from a creative promise; wrong phone format | Time to first call; confirmation rate by campaign, ad and hour |
| Confirmed → delivered | Courier performance; long delivery time; product or price not as expected | Delivery rate by courier, city and days-to-deliver; refusal reasons |
| Lead → qualified | Form too easy; targeting too broad; slow follow-up | Qualified rate by form type, campaign and time-to-first-contact bucket |
| Install → activation | Store page promises something else; onboarding friction; low-quality source | Activation rate by source and by onboarding step |

State what is known, what was checked, and what remains a hypothesis. A hypothesis goes to `/ads test`, not into the decisions list as a fact.

For the scale / hold / investigate / stop call on each row load `mena-ads/references/decision-rules.md` if installed; the output contract is in `decisions.md`.
