# Mode `distribution` — grow through others and through customers

Distribution means borrowing a customer relationship that someone else already has (a partner, a marketplace, a reseller) or turning customers into the channel (referral loops). It is often cheaper than ads, but slower to start and harder to measure.

## 1 · Options

| Option | How it works | Fits when | Main risk |
|---|---|---|---|
| **Referral partner / affiliate** | A partner sends customers for a commission or a perk | Partner's audience = your ICP; you can track codes or links | Low effort from the partner after launch |
| **Co-marketing** | Joint content, webinar, bundle, event | Shared ICP, non-competing products | Lots of work for one-off reach |
| **Bundle / integration** | Your product inside their offer or tool | Your product completes theirs | Revenue split and support ownership |
| **White-label / reseller** | The partner sells your product under their brand | Partner has trust and a sales motion you lack (agencies, studios, consultancies, banks, telcos) | You lose the customer relationship and brand; support load |
| **Marketplace** | Listing on Noon, Amazon, Salla/Zid apps, app stores | Buyers already search there | Fees, price comparison, platform rules |
| **Institutional** | Incubators, universities, chambers, NGOs, government programmes | Your ICP is enrolled there | Long cycles, procurement |
| **Referral loop** | Customers invite customers | Product is shareable and the first experience is good | Incentive fraud, cheap low-quality sign-ups |

Partner identification, offers, first messages and the partner pilot are the job of [partner-map](../../partner-map/SKILL.md) «مين عنده عميلي بالفعل؟». This mode decides **whether** distribution through others beats paid channels for this constraint, and which option to pilot.

## 2 · Referral loop maths

Computed from the user's own data only:

- **Invites per customer (i)** = invites sent ÷ customers who could invite, in the period
- **Invite → new customer rate (c)** = new customers from invites ÷ invites sent
- **Loop factor k** = i × c. Each customer brings k new customers in one cycle.
- **Total from N customers over many cycles** ≈ N × k ÷ (1 − k) when k < 1 (a geometric series). k < 1 is the normal case: the loop amplifies other channels, it doesn't replace them.
- **Cycle time** — days from a customer joining to their invitee joining. A short cycle matters as much as k.
- **Cost per referred customer** = (rewards paid + tool cost) ÷ referred customers. Compare with paid CAC from `channels`.

No data yet? k is unknown: write the test that measures i and c ([referral program designer prompt](../../../prompts/growth/referral-program-designer.md) helps with the mechanics). Never assume a "typical" referral rate.

## 3 · Partner economics (quick check)

- **Partner CAC** = (commission or revenue share + your setup time valued at a rate + support cost) ÷ customers from the partner
- **White-label**: margin per seat after the partner's discount, minus support cost per account. If it's negative at small volume, the pilot must prove volume, not just interest.
- Label every partner volume estimate `[assumption]` until a pilot shows it.

## 4 · Output

Options ranked by fit to the ICP and constraint (one line of reasoning each), the loop or partner maths with the user's data or `[needs data]`, the chosen pilot, and the one experiment card. For partners, the card's next step is "run partner-map for [option]".
