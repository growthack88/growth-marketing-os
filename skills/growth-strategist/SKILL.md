---
name: growth-strategist
description: >
  Growth Strategist — the entry point of Growth Marketing OS. Takes any growth question in Arabic
  or English ("sales dropped", "review my ad", "my numbers don't match", or several at once),
  reads growth-context.md, classifies the problem, picks which skills run and in what order
  (customer research, content, CRO and offers, paid ads, analytics, retention, growth strategy,
  experiments), passes a handoff packet from each step to the next, and returns ONE combined
  answer: evidence, what it means, confidence limits, and the one next step with a decision
  rule. Works in Claude Code (runs installed skills), Claude.ai (uploaded skills) and, through
  copy-paste prompts, in ChatGPT, Gemini and others.
  Triggers: growth strategist, where do I start, what should I do, sales dropped, numbers don't
  match, weekly growth meeting, growth plan, مبيعاتي نزلت, أبدأ منين, أعمل إيه, راجع إعلاني,
  راجع اللاندنج, أرقامي مختلفة, ساعدني أختار تجربة نمو, اجتماع الجروث
license: MIT
metadata:
  author: "Mahmoud Omar — https://mahmoudomar.com"
  version: "2.0.0"
  repo: "https://github.com/growthack88/growth-marketing-os"
---

# Growth Strategist · استراتيجي النمو

**By [Mahmoud Omar](https://mahmoudomar.com)** · The front door. The user asks one question in their own words — «مبيعاتي نزلت», «راجع إعلاني», or three things at once — and this skill decides which specialist skills to run, in which order, what each one must hand to the next, and writes a single answer at the end. It doesn't do the specialists' work itself; it routes, keeps the definitions fixed from the first step to the last, carries the evidence labels forward, and refuses to let a later step contradict an earlier one silently.

## Read the context first

Look for `growth-context.md` in the project root, then `.claude/`, then `context/`. Run [growth-context](../growth-context/SKILL.md) `validate` for the task type of the chosen route (the "Context check" column in [routing.md](references/routing.md)):

```bash
python3 skills/growth-context/scripts/context_check.py check growth-context.md --task analytics --lang ar
```

- **File found, no blocking issue:** continue; quote the definitions you'll use in the first packet.
- **Blocking issue** (missing currency or timezone, revenue at two stages, COD without stage definitions): ask the minimum questions the checker prints (max 5, one message) — or, if the user wants an answer now, continue and label every affected number `[needs data]`.
- **No file:** work from what the user gave, state assumptions in one block, and offer `growth-context create` at the end.

## When to use / when not

Use it when the request:
- is a goal or a symptom, not a named task («أعمل إيه؟», "sales dropped", "help me grow");
- needs more than one discipline (numbers + ad + page);
- is one of the three paths: sales drop, customer voice to ad and page, the weekly growth meeting.

Skip it — go straight to the specialist — when the user names one clear task in one area ("write 5 hooks for this product" → [content-studio](../content-studio/SKILL.md); "sample size for this A/B test" → [experiment-coach](../experiment-coach/SKILL.md)).

## Commands / modes

| Command | AR triggers | Returns | Load |
|---|---|---|---|
| `route` (default) | أعمل إيه · أبدأ منين · مبيعاتي نزلت | Classification → chain → runs it → one combined answer | [routing](references/routing.md), [handoff](references/handoff.md) |
| `plan` | قولّي الخطوات بس | The chain with the reason for each step and the inputs each needs — nothing run | [routing](references/routing.md) |
| `path` | المبيعات نزلت ليه · من صوت العميل للإعلان · اجتماع الجروث | Runs one of the three paths end to end | [routing §3](references/routing.md) + the path folder |
| `manual` | مش عندي Skills · هشتغل على ChatGPT | The copy-paste prompts for this chain, in order, AR or EN | [manual-mode](references/manual-mode.md) |
| `combine` | جمّعلي النتايج | One answer from packets the user pastes | [handoff §Final](references/handoff.md) |

## Inputs

- **Required:** the request in the user's words.
- **Strongly advised:** `growth-context.md`; the data each step needs (the chain lists it): ad and store exports for the same periods, the ad itself, the page URL or text, customer reviews or chats.
- **Optional:** which host they use (decides automatic vs manual), deadline, what they already tried.

## How it works

1. **Classify.** Map the request to a route R1–R14 with [routing.md §4](references/routing.md): object, then verb. Two types → diagnostic first, review second, shared steps once. Unclear → one question with two options.
2. **Check context** for the route's task type (above). Fix definitions now; they don't change later.
3. **Say the plan in 2–4 lines** before running: the chain, and what data each step needs. If data is missing, say what it blocks and the cheapest way to get it, then continue with what is possible.
4. **Run each step** with the specialist skill. Each step ends with a **handoff packet** ([handoff.md](references/handoff.md)): definitions used, data seen, labelled findings with formulas, open gaps, conflicts, and the one question for the next step.
5. **Branch on evidence.** After a diagnostic step, follow only the lever(s) that explain ≥ 25% of the change (max two), largest first.
6. **Guard the chain.** If a step meets a definition that differs from step 0 — stop, show both side by side, use the context file's definition (or ask). If a later finding contradicts an earlier one, keep both and say which evidence is stronger.
7. **Combine** into ONE answer from the packets only (output contract below). No new numbers at this stage.

### What runs where — be honest about the host

| Host | What happens automatically | What the user does |
|---|---|---|
| **Claude Code** with the plugins installed | Skills load by their description when relevant. This skill can call installed skills in order (Skill tool) and can hand a heavy step — e.g. reading a large export — to a subagent, then read its packet. Scripts in `scripts/` run. | Approve tool calls; supply files. If a skill in the chain isn't installed, this skill says so and uses that step's prompt from [manual-mode](references/manual-mode.md) inline. |
| **Claude.ai** with skills uploaded (Settings → Capabilities) | Claude picks uploaded skills by description inside one conversation; scripts run only if code execution is on. No subagents. | Upload the skill folders you need (at least `growth-strategist`, `growth-context` and the chain's skills); paste or attach `growth-context.md`. |
| **ChatGPT, Gemini, Copilot, others** | Nothing loads. There are no skills, no chaining, no scripts (unless a code tool is on and you paste the script). | Use [manual-mode.md](references/manual-mode.md): paste one prompt per step and carry the HANDOFF block forward. The quality bar is the same; the routing is by hand. |

Never claim a skill ran when it didn't. The footer of the final answer says the chain and the host mode.

## Output contract

```text
## <verdict in one line, in the user's language>

### Evidence
- <finding> [confirmed by data | supported (partial data) | hypothesis — verify with X] — <number (formula) or source ID>

### What it means
<3–6 sentences; correlation vs cause named; which test would prove cause>

### Confidence limits
- <gap / assumption> → <how it could change the answer> → <cheapest fix>

### Next step (this week)
<ONE action> — metric, owner if known, and the rule:
If <metric> ≥ <pass> by <date> → <do>. If < <fail> → <do>. In between → <one change>, rerun once.

<sub>Chain: … · context: … · host: …</sub>
```

- Reply in the user's language and dialect; platform terms in English (ROAS, CPA, CVR, AOV); Western digits.
- Ready-to-use assets a step produced (ad rewrites, page copy, the experiment card) go after the answer under **Assets**, not inside it.
- Offer the packets as an appendix; don't paste them unasked.

## When to stop and ask for more data

- The route depends on data that isn't there at all (R1 with no numbers for either period; R2 with no ad; R3 with no page).
- Step 0 reports revenue at two stages or no currency/timezone, and the request is to compare or sum revenue.
- Two reports disagree and neither the file nor the user says which definition wins.
- The two periods compared aren't the same length or one includes a sale/holiday the other doesn't — ask whether to compare like-for-like (e.g. same days last year) before decomposing.
- The request isn't a growth question (legal, tax, HR, code).

## Quality check (before replying)

- [ ] Route named, and the chain matches [routing.md](references/routing.md).
- [ ] Definitions in the answer are the ones from step 0; every comparison uses one stage.
- [ ] Every number traces to the data, the context file, or a shown formula. No invented benchmarks, results, quotes or testimonials.
- [ ] Every finding carries its label; correlation and cause are separated.
- [ ] Missing data: what, what it blocks, cheapest fix — and the work continued.
- [ ] One next step, with a decision rule. Not a list of ten ideas.
- [ ] Host honesty: nothing claimed as "run" that wasn't.
- [ ] Language and dialect match the user; English terms not transliterated.

## Example

[examples/cod-sales-drop-and-ad-review.md](examples/cod-sales-drop-and-ad-review.md) — an Egyptian COD store owner asks «مبيعاتي نزلت الشهر ده رغم إن الإعلانات شغالة زي ما هي… وراجعلي الإعلان الجديد». Context: [cod-store.growth-context.md](../../context/examples/cod-store.growth-context.md). Shows the classification (R1 + R2), the chain, every handoff packet, and the final combined answer. DEMO DATA — fictional.

## Companion skills + credits

All skills this one routes to (by area): customer research [customer-research](../customer-research/SKILL.md) · content [content-studio](../content-studio/SKILL.md) · CRO and offers [cro-audit](../cro-audit/SKILL.md), [offer-lab](../offer-lab/SKILL.md) · paid media [mena-ads](../mena-ads/SKILL.md) · analytics [analytics-measurement](../analytics-measurement/SKILL.md) · retention [lifecycle-retention](../lifecycle-retention/SKILL.md) · strategy [growth-strategy](../growth-strategy/SKILL.md), [partner-map](../partner-map/SKILL.md) · experiments [experiment-coach](../experiment-coach/SKILL.md) · diagnosis [funnel-decomposition](../funnel-decomposition/SKILL.md) · context [growth-context](../growth-context/SKILL.md). Paths: [sales-drop](../../paths/sales-drop/), [voc-to-ad-and-page](../../paths/voc-to-ad-and-page/), [weekly-growth-meeting](../../paths/weekly-growth-meeting/).

The operating principles (model first, one bottleneck, experiments over opinions) come from the [Growth Strategist Agent](../../agents/growth-strategist-agent.md) system prompt in this repo. Routing, handoff packets and manual mode are original to Growth Marketing OS v2.
