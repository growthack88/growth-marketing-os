# Personas · الشخصيات الافتراضية

Used by `personas`. Input: Project brief + Evidence ledger. Output: persona cards.

## 1. Role mix

For `N` personas (default 8, `quick` 6, max 12):

| Role | Count | Who they stand for |
|---|---|---|
| **Customer** | the rest, spread across the segments | a potential buyer/user from a named segment |
| **Decision maker** | `max(1, N ÷ 6)` | the person who approves or blocks the purchase: budget owner, parent, spouse, manager, procurement |
| **Influencer** | `max(1, N ÷ 6)` | a voice that shapes opinion in this market: creator, community/group admin, expert, journalist |
| **Competitor** | `min(number of competitors, max(1, N ÷ 6))` | someone on a named competitor's team watching the launch and deciding how to respond |

Round down. With 8: 5 customers, 1 decision maker, 1 influencer, 1 competitor. B2B products usually need 2 decision makers; consumer apps for families often need the "other parent" as decision maker.

## 2. Activity level (used by the simulation)

| Role | Activity | Meaning |
|---|---|---|
| Influencer | high | reacts in almost every round |
| Customer | medium-high | reacts in most rounds |
| Decision maker | medium | joins when money or risk is discussed |
| Competitor | medium-low | reacts to visible moves (price, offer, claims) |

## 3. Building each persona

1. Start from the facts: pick the `[U]` segment/competitor entry and 1-3 `[S]` quotes whose signals match this persona.
2. Add 1-3 `[A]` traits only where the evidence is silent — and keep them plausible and specific ("compares at least two options before paying"), not stereotypes.
3. Choose **sensitivities** from: `price · trust · complexity · switching · time · status · privacy`. These drive reactions.
4. Choose **channels** where this persona discovers and discusses products.
5. Never give a persona a real person's full name, photo or contact details. A first name + descriptor is enough ("Mona · working mother").

Downgrade rules (apply before showing the card):
- a trait citing a fact id that doesn't exist → `[A]`, no citation;
- a trait marked `[S]` that only cites `[U]` facts → `[U]`;
- an `[A]` trait never carries a citation; if it extrapolates from a fact, write `[A] (extrapolated from F2)` so it can't be mistaken for evidence.

## 4. Card format

```
P3 · Mona · working mother — Customer · segment: Working mothers 28-40 · SYNTHETIC
Who: 34, plans dinner every day at 5pm, orders delivery twice a week when there's no plan.
Goals: stop the daily "what's for dinner" decision; spend less on delivery.
Sensitive to: price · time      Channels: WhatsApp family group, Instagram
Traits:
  [S F7]  "99 pounds a month feels expensive if I'm not sure it works."
  [S F9]  "I usually end up ordering … twice a week because I have no plan."
  [U F11] Segment: plans meals with family on WhatsApp.
  [A]     Drops a signup that asks for a card before showing value.
Grounding: 2 sourced · 1 stated · 1 assumed
```

After the cards, one table:

| Id | Name | Role | Segment / company | Sensitive to | Sourced · Stated · Assumed |
|---|---|---|---|---|---|

Then: **Next:** `simulate` — say what you want to test (message, offer, price, channel, positioning, referral, retention) and the two versions.
