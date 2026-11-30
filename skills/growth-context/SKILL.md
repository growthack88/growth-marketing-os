---
name: growth-context
description: >
  Growth Context — creates, updates and validates growth-context.md, the one shared business-context
  file every Growth Marketing OS skill reads first: product, market, country and dialect, ICP,
  revenue model, offer, stage, goal, channels, team and budget, constraints, brand voice, data
  sources, and metric definitions (what counts as a conversion, gross or net revenue, before or
  after returns, currency, timezone, active customer, and for cash on delivery the difference
  between placed, confirmed and delivered orders and which one each report uses). Runs a short
  interview (max 5 questions at a time), flags missing fields per task and conflicting
  definitions, and prints the minimum questions to ask.
  Triggers: growth context, business context, set up my context, context file, metric
  definitions, check my context, which numbers do we use, ملف السياق, سياق البيزنس,
  عرّف أرقامي, تعريف المبيعات, مسجل ولا متسلم, جهّز ملف السياق, راجع ملف السياق
license: MIT
metadata:
  author: "Mahmoud Omar — https://mahmoudomar.com"
  version: "2.0.0"
  repo: "https://github.com/growthack88/growth-marketing-os"
---

# Growth Context · ملف السياق

**By [Mahmoud Omar](https://mahmoudomar.com)** · One file, filled once, that every skill reads before it answers. It holds what the business sells, to whom, where, in which dialect, what it is trying to reach, and — most important — what each number means. Most "the numbers don't match" fights in MENA growth teams are definition fights: the ad platform counts placed orders, the store counts placed orders, finance counts delivered cash. This skill writes those definitions down, checks them, and tells every other skill which one wins.

## Read the context first

This skill *is* the context step, so it starts by looking for an existing file: `growth-context.md` in the project root, then `.claude/growth-context.md`, then `context/growth-context.md`. If one exists, go to `validate` or `update`; never overwrite a filled file without showing what changes. If none exists, go to `create`. The blank form is [context/growth-context.template.md](../../context/growth-context.template.md); filled demo files are in [context/examples/](../../context/examples/).

## When to use / when not

Use it when:
- a project has no `growth-context.md` yet, or the user says "set up my context", «جهّز ملف السياق»;
- another skill says a field it needs is missing or two definitions conflict;
- something changed: new price, new market, new tracking, new courier, new goal;
- before any report that compares numbers from two tools.

Don't use it to analyse the numbers themselves. Hand off: why a metric moved → [funnel-decomposition](../funnel-decomposition/SKILL.md); tracking, attribution and reconciling reports → [analytics-measurement](../analytics-measurement/SKILL.md); a multi-step question → [growth-strategist](../growth-strategist/SKILL.md).

## Commands / modes

| Command | AR triggers | Returns | Load |
|---|---|---|---|
| `create` | جهّز ملف السياق · ابدأ من الأول | Short interview (≤ 5 questions per message) → a complete `growth-context.md` | [template](../../context/growth-context.template.md), one matching [example](../../context/examples/) |
| `update` | عدّل السياق · غيّرنا السعر | The changed lines only, as a before → after table, then the updated file | the existing file |
| `validate` | راجع ملف السياق · ناقصني إيه | Readiness per task, conflicts, minimum questions | run [scripts/context_check.py](scripts/context_check.py) |
| `define` | الأرقام مختلفة · عرّف المبيعات | The Metric definitions section only, filled through 3–5 questions | template § Metric definitions |
| `fields` | الحقول إيه | The field list and which tasks need each one | `context_check.py fields` |

## Inputs

- **create:** nothing required. Optional: anything the user already wrote (a pitch, a brief, a report, an export header row) — read it first and pre-fill.
- **update:** the existing file + what changed.
- **validate:** the file path, and the task(s) coming next: `ads`, `cro`, `content`, `analytics`, `retention`, `strategy` or `all`.
- **define:** the reports the user compares (names of the tools or a screenshot of each total).

## How it works

### `create` — the interview

1. Pre-fill every field you can from what the user already said or shared. Mark guesses `[assumption]`, never as fact.
2. Ask in rounds of **at most 5 questions**, one message per round. Ask in the user's language and dialect. Order:
   - **Round 1 — the business:** what you sell and at what price; who buys it and where (country, language, dialect); COD, prepaid, subscription or retainer; stage; the one goal with a number and a date.
   - **Round 2 — the numbers' meaning:** what counts as a conversion; when an order counts as revenue (placed · confirmed · delivered · paid), gross or net, before or after returns; currency and timezone; which stage each report counts (ad platform, store, finance). For COD, ask what exactly a placed, a confirmed and a delivered order is.
   - **Round 3 — only if the next task needs it:** channels, team and budget, constraints, brand voice, data sources.
3. After each round, write the file so far. Don't wait for every field: a file with blanks is useful, a perfect file never finished is not.
4. Run `validate` on the result and show the readiness table.

Use the question bank in [scripts/context_check.py](scripts/context_check.py) (`QUESTION_GROUPS`, English and Egyptian Arabic) — one question covers several fields.

### `update`

Show a table `field · before · after · why`, apply it, re-run `validate`. If the change touches **Metric definitions**, warn that older reports used the old definition and add a `gap:` line with the date of the change.

### `validate`

```bash
python3 skills/growth-context/scripts/context_check.py check growth-context.md --task all
python3 skills/growth-context/scripts/context_check.py check growth-context.md --task ads,analytics --lang ar
python3 skills/growth-context/scripts/context_check.py check growth-context.md --json
python3 skills/growth-context/scripts/context_check.py selftest
```

If code can't run (Claude.ai without code execution, ChatGPT, Gemini), do the same checks by hand: for each task list the required fields (they are in `REQUIRED` in the script) and mark each filled / n/a / missing, then run the conflict rules below.

**Conflict rules the checker applies:**
1. A field written twice with different values → conflict.
2. `revenue_counts_at` naming more than one stage (e.g. "placed and delivered") → conflict.
3. A report field naming more than one stage → conflict.
4. Revenue described as both gross and net → conflict.
5. `currency` or `timezone` missing → blocking (numbers can't be compared).
6. More than one currency and no `fx_rule` → conflict.
7. COD business without `order_placed`, `order_confirmed`, `order_delivered` → blocking.
8. A report counting a different stage than revenue (e.g. ads count placed, revenue counts delivered) → warning: normal in COD, but every comparison must convert first.
9. `conflict:` lines the user wrote → shown as open warnings.

### Rule for missing data

Never stop the work for a missing field. For each one say, in one line each:
1. **what is missing**, 2. **what it blocks** (which claim or calculation), 3. **the cheapest way to get it** (the exact export, the one question, the person who knows), 4. **then continue** with what is possible and label the affected parts `[needs data]` or `[assumption]`.

> Missing: `timezone`. Blocks: matching daily Meta purchases to Shopify orders. Cheapest fix: Meta Ads Manager → Ad account settings → Time zone (one screenshot). Continuing with weekly totals, which the timezone shift barely touches.

### Rule for conflicting metric definitions

Stop before using the number. Show both definitions side by side:

| | Report A | Report B |
|---|---|---|
| Name in the report | "Purchases" (Meta) | "Sales" (finance sheet) |
| Stage counted | placed | delivered |
| Count, same 28 days | 1,410 | 701 |

Then: **use the definition in `growth-context.md`** (`revenue_counts_at`, `conversion`) and say so in one line. If the file has no definition, **ask** — one question with the options — and record the answer in the file. Never average two definitions or pick the bigger number.

## Output contract

- **create / define:** the full file (or section) in a code block ready to save as `growth-context.md`, then the readiness table, then at most 5 open questions.
- **update:** before → after table, the updated file, the readiness table.
- **validate:**
  1. one-line verdict ("ready for ads and content; analytics blocked by 2 definition problems");
  2. readiness per task (`filled/required`, missing fields);
  3. conflicts and definition problems, blocking first;
  4. minimum questions to ask (max 5), each naming the fields it fills.
- Field values in the user's language; field **keys** always stay in English so the checker can read them.

## When to stop and ask for more data

- `revenue_counts_at` or `conversion` is empty and the next task compares or sums revenue or conversions.
- Two reports disagree and the file doesn't say which stage each counts.
- COD business with no definition of a confirmed or delivered order.
- More than one currency or timezone in the numbers and no rule in the file.
- The user asks to fill numbers you don't have (budget, AOV, rates): never guess — write `[needs data]`.

## Quality check (before replying)

- [ ] Headings and `- key: value` lines match the template exactly (the checker can parse them).
- [ ] No invented number: every figure came from the user or is marked `[needs data]` / `[assumption]`.
- [ ] Exactly one stage in `revenue_counts_at`; every report field names its stage.
- [ ] Currency and timezone filled; `fx_rule` filled if there is more than one currency.
- [ ] COD: placed, confirmed and delivered each defined in one sentence.
- [ ] No more than 5 questions in this message.
- [ ] Demo or example data says `DEMO DATA — fictional, for learning`.

## Example

- A complete COD store file: [cod-store.growth-context.md](../../context/examples/cod-store.growth-context.md) — `validate` returns all six tasks READY, 0 blocking issues and 3 warnings (ads and store count placed orders while revenue counts delivered, plus the conflict the owner wrote down).
- B2B SaaS: [saas.growth-context.md](../../context/examples/saas.growth-context.md). Agency managing client accounts: [agency.growth-context.md](../../context/examples/agency.growth-context.md).
- The checker's own broken fixture (revenue defined as "placed and delivered", no currency or timezone, COD without confirmed/delivered) is in `selftest`.

## Companion skills + credits

- [growth-strategist](../growth-strategist/SKILL.md) runs this skill as step 0 of every chain.
- [analytics-measurement](../analytics-measurement/SKILL.md) reconciles reports once the definitions are written.
- [cod-operations-analyst](../cod-operations-analyst/SKILL.md) for placed → confirmed → delivered operations.

Credits: the shared-context idea follows the "product marketing context" file used across the MIT [marketingskills](../community/LICENSE-marketingskills.txt) collection; the schema, COD stage rules and checker are original to Growth Marketing OS.
