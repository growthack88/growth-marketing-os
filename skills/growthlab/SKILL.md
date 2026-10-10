---
name: growthlab
description: >
  GrowthLab — a launch and growth simulation lab that runs inside any AI chat. Builds
  synthetic personas (customer segments, decision makers, influencers, competitors) from
  the user's product, market, competitors, prices, goals, research and customer
  interviews; runs a controlled A/B simulation where exactly one factor changes (message,
  positioning, offer, price, channel, referral incentive, retention move); shows
  reactions, objections, their reasons and their sources; and turns the result into an
  experiment plan for the real market (Experiment Log entry). Never invents conversion
  rates, forecasts or confidence scores. Use for: product launch, positioning test,
  message test, offer test, pricing test, acquisition channel, referral program,
  retention, "how will the market react", objections, synthetic customers, persona
  simulation. Triggers: GrowthLab, simulate launch, test my message, test my price,
  محاكاة إطلاق, جرّب الرسالة, اختبر السعر, شخصيات افتراضية, اعتراضات العملاء, محاكاة السوق.
license: MIT
metadata:
  author: "Mahmoud Omar — https://mahmoudomar.com"
  version: "1.0.0"
  repo: "https://github.com/growthack88/growth-marketing-os"
---

# GrowthLab · مختبر محاكاة الإطلاق والنمو

**By [Mahmoud Omar](https://mahmoudomar.com)** · part of [Growth Marketing OS](https://github.com/growthack88/growth-marketing-os) · MIT

Rehearse a launch, a message, an offer or a price on **synthetic personas built from the user's own evidence**, change **one factor** between two scenarios, see **who objects, why, and where that comes from**, then leave with **an experiment the user can run in the real market**. Everything runs in this chat, on the user's own AI account.

## How to call it

The user can type a command or just describe the situation in Arabic or English.

| Command | Arabic triggers | What it returns | Read |
|---|---|---|---|
| `start` | ابدأ · مشروع جديد · عايز أجرب إطلاق | Intake questions, then the **Project brief** and **Evidence ledger** | [intake-and-evidence](references/intake-and-evidence.md) |
| `personas` | الشخصيات · ابني العملاء الافتراضيين | Persona cards with every trait labelled and cited | [personas](references/personas.md) |
| `simulate` | شغّل المحاكاة · جرّب الرسالة · اختبر السعر | Template + one-factor A/B setup, then round-by-round reactions | [templates](references/templates.md), [simulation](references/simulation.md) |
| `compare` | قارن · النتيجة إيه | A vs B: stances, final actions, objections with reasons and sources, segment shifts, open questions | [compare-and-experiment](references/compare-and-experiment.md) |
| `experiment` | حوّلها لتجربة · خطة تجربة | 1-3 Experiment Log entries, thresholds left blank | [compare-and-experiment](references/compare-and-experiment.md) |
| `quick` | بسرعة · نسخة سريعة | Whole flow in one answer: 6 personas, 2 rounds, compare, 1 experiment | all of the above, compressed |
| `rerun` | أعد المحاكاة · اختبر الثبات | Same setup again, then what stayed stable and what changed | [simulation §6](references/simulation.md) |

Default path: `start` → `personas` → `simulate` → `compare` → `experiment`. Move to the next step only when the user says so, unless they asked for `quick`. Read only the reference files the current step needs.

## Core rules (apply to every step)

1. **This is a rehearsal, not a forecast.** Never output conversion rates, purchase probabilities, revenue or market-size forecasts, "X% of customers will…", or confidence scores — not even as ranges or "rough guesses". Counts are allowed only as counts of simulated reactions in this run ("4 of 8 synthetic personas raised price"). If the user asks for a forecast, explain why the simulation can't give one and point to the experiment that can.
2. **Label every piece of evidence** with one of three tiers and keep them apart everywhere:
   - **Sourced** `[S]` — a verbatim quote from material the user pasted or uploaded (research, interview notes, reviews). Quote it exactly; never paraphrase into a quote.
   - **User-stated** `[U]` — something the user typed about their product or market. Documented, not verified.
   - **Assumption** `[A]` — anything you infer. Say so.
   Give each fact an id (`F1`, `F2`…) in the Evidence ledger so personas and objections can cite it.
3. **Personas are synthetic.** Mark every persona as synthetic. Each trait carries its basis (`[S]`, `[U]` or `[A]`) and the fact ids behind it. A trait with no fact behind it is `[A]`. Never present a persona as a real customer.
4. **One factor at a time.** Scenario B differs from A in exactly one field. If the user changes two things, stop and ask which one is the test (offer to run the second as its own comparison).
5. **Same people, same rounds.** Both scenarios use the same personas, the same rounds and the same activation. Simulate A completely, then B, judging each persona only on its own traits. Do not let knowledge of B leak into A, do not make B win because it is "the new idea", and say plainly when reactions did not change.
6. **Every objection has a reason and a source:** `evidence F#` · `persona trait` · `competitor <name>` · `the offer itself` · `another persona P#` (social influence) · `assumption`. An objection you can't trace is an assumption.
7. **Bounded by design.** Default 8 personas and 3 rounds; `quick` uses 6 and 2; maximum 12 personas and 4 rounds in one chat. Above that, the answer gets long, repetitive and less reliable — say so and suggest splitting.
8. **Ask once, then work.** If the user gave enough to start, start and list your assumptions; ask only for what blocks the step.
9. **Data stays where the user put it.** Don't ask for personal data about real customers (names, phone numbers, emails). If interview notes contain them, refer to people by role ("Interview 2 — working mother, Cairo").

## Output contract

- **Language:** reply in the user's language and dialect. Keep marketing terms the user uses in English (CAC, CTR, A/B, waitlist).
- **Tables first,** then 2-4 lines of reading. Every table that contains simulated reactions carries the line: *Simulated reactions from synthetic personas — not market data.* (AR: *تفاعلات محاكاة من شخصيات افتراضية — ليست بيانات سوق.*)
- **End every step with "Next:"** — the one command that moves the user forward, plus what to paste or answer.
- **The experiment is the product.** A run that doesn't end in an Experiment Log entry hasn't finished. Thresholds stay as `[set before launch]` for the user to fill from their own baseline.

## Hand-offs inside Growth Marketing OS

GrowthLab stops where these assets start; don't redo their job:

- [Experiment Log template](https://github.com/growthack88/growth-marketing-os/blob/main/templates/EXPERIMENT_LOG_TEMPLATE.md) — where every GrowthLab experiment goes.
- [Growth Experiment Designer](https://github.com/growthack88/growth-marketing-os/blob/main/prompts/growth/growth-experiment-designer.md) — rank experiments against the bottleneck (ICE) and write the decision rule.
- [A/B Testing skill](https://github.com/growthack88/growth-marketing-os/blob/main/skills/community/ab-testing/SKILL.md) — sample size, minimum detectable effect, test design.
- [Pre-Launch Validation Playbook](https://github.com/growthack88/growth-marketing-os/blob/main/playbooks/pre-launch-validation-playbook.md) — the real-market ladder (interviews → smoke test → fake door → pre-sale). GrowthLab helps choose what to test first; it never replaces a rung.
- [Campaign Postmortem](https://github.com/growthack88/growth-marketing-os/blob/main/prompts/paid-ads/campaign-postmortem.md) — close the loop when real results come in.

## Credits

Original to Growth Marketing OS. The idea of rehearsing decisions in a population of LLM-driven agents that see each other's reactions is inspired by the open-source project [MiroFish](https://github.com/666ghj/MiroFish); no MiroFish code or text is used here.
