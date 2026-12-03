# Business models — choose the success definition before reading any ad metric

The platform's "result" is not the success definition. Pick the model below that matches how the client gets paid, write its primary metric with numerator and denominator, and judge every campaign against it. If two models apply (for example a store with a subscription product), analyse them separately.

Rules that hold for every model:

- No benchmark is imported from outside. Compare against the account's own baseline (same metric, earlier period of equal length, lag-adjusted).
- Every rate is shown as numerator / denominator, with the period and the source.
- Unit costs come from `client.json`. An unknown cost is never silently zero: state the assumption, then show the result at a low, middle and high value so the user sees whether the decision changes.
- A decision needs the minimum data listed for its model. Below that, the output is a test or a measurement fix (see `decisions.md`).

## 1 · E-commerce and COD

**Required data**

| Data | Source |
|---|---|
| Spend by campaign / ad | Ad platform |
| All placed orders with status, payment method, discount, UTM | Store export |
| Confirmation outcome per COD order | Call centre / confirmation sheet |
| Final delivery outcome per order (delivered, refused, returned) | Courier sheet |
| COGS per SKU, outbound shipping, return shipping, payment / COD collection fee | `client.json` or finance |

**Primary metrics**

| Metric | Numerator | Denominator |
|---|---|---|
| Confirmation rate | Confirmed orders | Placed COD orders (same cohort) |
| Delivery rate | Delivered orders | Shipped orders (same cohort) |
| Cost per delivered order | Ad spend | Delivered orders from that spend's order cohort |
| Contribution margin per delivered order | Net revenue after discount − COGS − outbound shipping − fees − allocated cost of failed deliveries (outbound + return shipping of refused orders) − ad spend per delivered order | 1 delivered order |
| Break-even cost per delivered order | Contribution before ads | 1 delivered order |

Cohort by order date: orders placed in the period, followed until their final status. Run `cod` for the arithmetic.

**Minimum data before a decision:** the cohort's orders must have reached a final courier status (the account's own delivery cycle; many markets need two to three weeks). For a newer cohort, apply the account's own historical confirmation and delivery rates and mark the figure "projected".

**Common trap:** judging by platform ROAS or by placed orders. A campaign with cheap placed orders and a low delivery rate can lose money on every sale. Second trap: one blended delivery rate for all campaigns; rates differ by city, product, price point and creative promise.

Unknown cost example: return shipping not known → state the assumed value, show contribution margin at three values, and say at which value the campaign stops being profitable.

For the operations side (confirmation scripts, courier comparison, RTO reduction) load the `cod-operations-analyst` skill if installed; for the delivered-order decision basis load `mena-ads/references/decision-rules.md` section 3.

## 2 · SaaS and EdTech

**Required data:** signup date and acquisition source per user, first valuable use event (defined with the client: for example first project created, first lesson completed), first payment date and amount, renewals, refunds, cancellations.

**Primary metrics**

| Metric | Numerator | Denominator |
|---|---|---|
| Signup → first valuable use | Users reaching the event within N days of signup | Signups in the cohort |
| First valuable use → paid | Users with a first payment | Users who reached the event |
| Signup → paid | Paying users | Signups in the cohort |
| CAC | Ad spend in the cohort period (plus other acquisition costs if known) | New paying customers from that signup cohort |
| CAC payback (months) | CAC | Monthly gross margin per paying customer |
| Renewal rate | Customers who renewed | Customers whose renewal date fell in the period |

Run `saas` for the arithmetic.

**Minimum data before a decision:** a cohort is "mature" only when it is older than the account's own typical signup-to-paid time (and, for payback, when at least one renewal cycle has passed). Report payback only for mature cohorts; for younger ones report signup → first valuable use and label the rest "too early".

**Common trap:** mixing cohorts. Dividing this month's payments by this month's signups joins people who signed up at different times. Always cohort by signup date and follow the same people. Second trap: optimising to signup when signups from one channel never reach first valuable use. Third trap for EdTech: a course sold once is not recurring revenue; use the e-commerce model with a refund rate instead.

## 3 · Mobile apps

**Required data:** spend by campaign, store page views and installs by source (attribution tool or store console), activation event, payment / subscription events, retention by install cohort.

**Primary metrics**

| Metric | Numerator | Denominator |
|---|---|---|
| Store page conversion | Installs | Store page views (same source) |
| Install → activation | Users completing the activation event within N days | Installs in the cohort |
| Activation → payment | Paying users | Activated users |
| Cost per activated user | Ad spend | Activated users from that install cohort |
| Cost per paying user | Ad spend | Paying users from that install cohort |
| Day-N retention | Users active on day N | Installs in the cohort |

**Minimum data before a decision:** the install cohort must be older than the activation window, and older than the attribution reporting delay. For iOS, SKAN postbacks arrive late, are aggregated, hide low volumes and report coarse values; treat recent iOS days as incomplete and never compare them day-for-day with Android or with deterministic attribution.

**Common trap:** cost per install as the goal. Cheap installs from one source that never activate are the usual leak. Second trap: adding SKAN conversions to attribution-tool conversions for the same campaign (double count). Third trap: redownloads counted as new users.

## 4 · Lead gen, B2B and local services

**Required data:** every lead with created timestamp, source / campaign, first contact timestamp, stage (qualified, booked, showed, deal), deal value and close date. A CRM export or even a sheet is enough if stages are filled honestly.

**Primary metrics**

| Metric | Numerator | Denominator |
|---|---|---|
| Lead → qualified | Qualified leads | Leads in the cohort |
| Qualified → booked | Booked meetings / visits | Qualified leads |
| Booked → showed | Showed | Booked |
| Showed → deal | Deals won | Showed |
| Cost per qualified lead | Ad spend | Qualified leads from that lead cohort |
| Cost per deal | Ad spend | Deals won from that lead cohort |
| Revenue per lead | Won revenue from the cohort | Leads in the cohort |

Speed-to-lead, only if both timestamps exist: bucket leads by time from creation to first contact, then compare lead → qualified per bucket. Report the difference the account's own data shows; do not quote an outside figure.

**Minimum data before a decision:** the lead cohort must be older than the account's own sales cycle for any cost-per-deal claim. Before that, decide on cost per qualified lead and say that deal data is still open.

**Common trap:** cost per lead. Instant forms and broad targeting lower it while qualified rate collapses. Second trap: blaming ads for a follow-up problem (slow first contact, no second attempt); that decision belongs to the sales owner. For the quality feedback loop (sending qualified / won back to the platform) load `mena-ads/references/tracking-measurement.md` section 4 if installed.

## 5 · Any other field

Work it out in this order:

1. **Who pays?** (the user, a business, an advertiser, a donor, an insurer)
2. **When is value realised?** (at order, at delivery, after a trial, at renewal, at a visit, at a signed contract)
3. **What is the nearest measurable event to that moment** that can be tied back to an ad or a cohort? That is the success event; everything earlier is a step metric.
4. Write the primary metric as spend / success events and the step rates between ad and success event, each with numerator and denominator.
5. State the lag between click and success event from the account's own data; that lag sets the minimum data before a decision.
6. **Policy check.** Regulated or restricted verticals (health, finance, real estate, education claims, alcohol, dating, political, crypto and others) have rules that differ by platform and by country and change often. Look up the platform's current policy for that vertical and market at analysis time; do not answer from memory. Record the page and the date checked in the client's `evidence/`.

**Common trap:** borrowing the e-commerce model because it is familiar. A marketplace, a clinic and a donation page each realise value at a different moment.

## 6 · Write it into the report

At the top of every analysis state, in three lines:

- Model chosen and why.
- Primary metric with its formula, period and source.
- What is assumed (unknown costs, projected rates) and whether the decision changes inside the stated range.

For deeper stage-by-stage work load the `funnel-decomposition` skill; for event and instrumentation design, `analytics-measurement`; for offer and price changes, `offer-lab` (each if installed).
