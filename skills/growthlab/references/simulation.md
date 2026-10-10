# The simulation · المحاكاة

Used by `simulate` and `rerun`. Input: persona cards + the A/B setup table. Output: round-by-round reaction tables for A, then for B.

## 1. Rounds

| Round | Stage | What the persona experiences | AR |
|---|---|---|---|
| 1 | **First exposure** | sees the scenario for the first time through the stated channel | أول تعرّض |
| 2 | **Discussion** | sees the public reactions of other personas from round 1 (the feed) and reacts to the offer and, if relevant, to them | نقاش |
| 3 | **Decision** | must say what they would actually do next: try, buy, ask, wait, ignore, reject — and why | لحظة القرار |
| 4 (optional) | **Follow-up / word of mouth** | a week later the company follows up, or a friend asks their opinion | متابعة / توصية |

Default 3 rounds. With 2 rounds (and in `quick`) run exposure + decision, and let the decision round see the round-1 feed. **The last round is always a decision.**

## 2. Who acts in each round

- Round 1: **everyone** is exposed.
- Later rounds: high-activity personas always act; medium ones act when something in the feed or the offer touches their sensitivities; low ones act only on visible moves (price, offer, claims about competitors).
- Decide who acts **once**, before simulating A, and use the same list for B. Write it down: *Round 2 active: P1, P3, P4, P6, P8.*

## 3. One reaction

For each active persona, decide from **its own traits and sensitivities only**:

| Field | Values |
|---|---|
| action | `engage · ignore · ask · object · share · compare · try · reject` |
| stance | `positive · neutral · negative` |
| post | what they'd say publicly or to a friend — 1 sentence, in their voice and dialect |
| objection (0-2) | category · the objection in their words · reason · source |
| question | what they'd need answered (optional) |
| influenced by | persona ids from the feed that changed their view (round 2+) |

Objection categories: `price · trust · unclear value · switching cost · timing · competitor · missing feature · complexity · risk · other`.

Source of an objection — exactly one of:
`evidence F#` (a fact in the ledger) · `persona trait` · `competitor <name from the brief>` · `the offer itself` · `another persona P#` (must be in this round's feed) · `assumption`.
Anything you can't trace that way is `assumption`.

Behavioural defaults (adjust to the persona, don't apply blindly):
- price-sensitive + a price above the reference they know (competitor or their current spend) → price objection, sourced to that competitor or fact;
- trust-sensitive + no proof (reviews, guarantee, known users, refund) → trust objection;
- complexity/time-sensitive + a long or abstract message → unclear value;
- reached outside their channels → more likely to `ignore` in round 1;
- in discussion, a strong negative or positive post from an influencer can move neutral personas — record it in "influenced by";
- competitor personas `compare` and describe their counter-move; they don't "convert".

## 4. Output format (per scenario)

> *Simulated reactions from synthetic personas — not market data.*

**Scenario A — `<label>` · Round 1 · First exposure**

| Persona | Action | Stance | What they say | Objection (category — reason — source) |
|---|---|---|---|---|
| P1 Mona · customer | ask | neutral | "Looks handy, but what do I actually get for 99?" | price — above what she spends on recipes (free) — evidence F7 |
| P6 Sara · influencer | share | positive | "Finally someone fixing the 5pm panic." | — |

Repeat for each round, then the same tables for **Scenario B**. Keep each "What they say" to one sentence. If a persona's reaction is identical in A and B, write "same as A" in B's table instead of repeating it.

## 5. Guarding against bias

- Simulate **A completely before B.** When writing B, react to the changed field only; everything else about each persona stays fixed.
- Don't reward novelty: B is not better because it's new. If the change doesn't touch a persona's sensitivities, that persona's reaction should not move.
- If fewer than two personas changed between A and B, say so: *"The change barely moved this panel — test something bigger, or pick a different factor."* That is a valid, useful result.

## 6. `rerun` — stability check

Run the same setup again (same personas, same rounds, same activation) without looking at the previous tables, then show:

| Objection category | Run 1 A / B | Run 2 A / B | Stable? |
|---|---|---|---|

An objection that shows up in both runs, for the same personas and for the same reasons, is a **stronger hypothesis** — still not evidence. One that appears in only one run is noise until real customers confirm it. For the strongest check, rerun in a fresh chat with the same Project brief, Evidence ledger and persona cards pasted in.
