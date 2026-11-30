# Path 3 · «اجتماع الجروث الأسبوعي» · The weekly growth meeting

**By [Mahmoud Omar](https://mahmoudomar.com)** · One page for a 30-minute weekly growth meeting: what changed, what we learned from finished experiments (against the rule written **before** they ran), the decisions, the next experiment with an owner and a due date, and what is still open from last week. Each run also writes a small carry-over file that next week's run reads, so open decisions and running experiments don't get forgotten.

```
goal.md + week-metrics.csv + experiment-log.csv (+ last week's carry-over)
   → weekly.py → outputs/week-N.md               (the one page)
               → outputs/carry-over-week-N.json  (next week's --carry-in)
```

## Inputs

| File | What goes in | Notes |
|---|---|---|
| [`data/goal.md`](data/goal.md) | `- metric:`, `- target:`, `- deadline:`, `- owner:`, `- why:` | `metric` must be a row in `week-metrics.csv`; `target` is a weekly value. Optional after week 1 (the goal travels in the carry-over). |
| [`data/week-metrics.csv`](data/week-metrics.csv) | `metric,this_week,last_week,unit,better,owner` | `better` = `up` or `down`. `last_week` can stay blank: it is filled from last week's carry-over. If it is filled and disagrees with the carry-over, the page flags it (usually a definition change). Use the same metric definitions as [Analytics & Measurement](../../skills/analytics-measurement/SKILL.md). |
| [`data/experiment-log.csv`](data/experiment-log.csv) | one row per experiment | See the columns below. |
| `data/decisions.csv` (optional) | `id,decision,owner,due,status,note` | Close last week's decisions (`done` / `dropped`) or add decisions taken in the meeting. Example: [`data/week-2/decisions.csv`](data/week-2/decisions.csv). |

### Experiment log columns

The CSV is the [Experiment Log template](../../templates/EXPERIMENT_LOG_TEMPLATE.md) and the [Experiment Coach log entry](../../skills/experiment-coach/references/experiment-log.md) as columns. The "Before" fields are written before launch and never edited:

| Template field | CSV column |
|---|---|
| EXP-[number] · short name | `id`, `name` |
| Owner | `owner` |
| Hypothesis | `hypothesis` |
| Primary metric / guardrail | `primary_metric`, `guardrail_metric` |
| Sample needed | `sample_needed` |
| Decision rule — Pass: if metric ≥ line → action | `pass_if` (e.g. `>= 0.82`), `on_pass` |
| Decision rule — Fail: if metric < line → action | `fail_if` (e.g. `< 0.78`), `on_fail` |
| In between: the ONE change | `in_between_change` |
| Date started / deadline | `date_started`, `deadline` |
| After: date ended, result, decision, learning | `date_ended`, `result`, `sample_reached`, `decision`, `learning` |
| — (for the meeting) | `status` = `planned` · `running` · `finished` · `stopped`; `priority` (1 = next) for planned ones |

`pass_if` and `fail_if` are an operator and a number (`>=`, `<=`, `>`, `<`, `=`); write rates as `0.82` or `82%`. A finished experiment is read against them: **pass**, **fail**, or **in between** (→ one rerun with the one change). If `sample_reached` is below `sample_needed`, the verdict is **not ready** (exploratory only). If the team's `decision` differs from what the rule says, the page flags it and adds a decision to confirm it.

## Run it in Claude Code

From the repo root (or after copying this folder into your project):

```bash
# week 1 (first run: give the week number and date)
python3 paths/weekly-growth-meeting/weekly.py run --data paths/weekly-growth-meeting/data \
  --week 1 --week-ending 2026-11-22 \
  --out paths/weekly-growth-meeting/outputs/week-1.md \
  --carry-out paths/weekly-growth-meeting/outputs/carry-over-week-1.json

# week 2 (reads last week's carry-over; week number and date follow from it)
python3 paths/weekly-growth-meeting/weekly.py run --data paths/weekly-growth-meeting/data/week-2 \
  --carry-in paths/weekly-growth-meeting/outputs/carry-over-week-1.json \
  --out paths/weekly-growth-meeting/outputs/week-2.md \
  --carry-out paths/weekly-growth-meeting/outputs/carry-over-week-2.json
```

Copy-paste prompt for Claude Code:

```text
Run our weekly growth meeting (Path 3 in growth-marketing-os, paths/weekly-growth-meeting/).
1. Read growth-context.md if it exists. Check data/week-metrics.csv uses the metric definitions
   from skills/analytics-measurement; if a definition changed, say so before anything else.
2. Run weekly.py with this week's data folder and last week's carry-over file (--carry-in).
3. For each finished experiment, check the readout with skills/experiment-coach (readout):
   sample reached, SRM for A/B tests, and the verdict against the pre-written rule only.
4. If section 4 has no planned experiment, propose one with skills/growth-strategy
   (next experiment), write its rule with experiment-coach, and add it to experiment-log.csv.
5. Show me the page. Don't invent numbers; anything missing is [needs data].
Reply in Egyptian Arabic; keep metric names in English.
```

## Run it in any chat (no code)

Paste the three files (goal, metrics, experiment log) and last week's carry-over JSON (or last week's page) into ChatGPT, Gemini or Claude with this prompt:

```text
You are running our weekly growth meeting. Use only the data I pasted. Build ONE page in Markdown
with these five sections, none empty (write "none this week" with the reason if nothing applies):
1 What changed: each metric last week vs this week, change in units and %, better/worse
  (use the "better" column), flag moves ≥ 10%. Fill last week from the carry-over if blank.
2 What we learned: each finished experiment vs its pass_if / fail_if written before launch:
  pass, fail, in between (one rerun with the in_between_change), or not ready if
  sample_reached < sample_needed. Flag a team decision that differs from the rule.
3 Decisions: one row per verdict and per metric that got worse past the flag: ID D-<week>-<n>,
  decision, owner, due date (one week from the meeting).
4 Next experiment: the planned row with the lowest priority, with owner, due date,
  hypothesis, metric and rule.
5 Carried over: last week's open decisions (still open or closed), last week's running
  experiments and their progress, and whether last week's next experiment started.
Then output the new carry-over JSON: week, week_ending, goal, numbers (this week),
open_decisions, running_experiments, next_experiment, reviewed_experiments, owners.
Show every calculation. No invented numbers. A metric move is a correlation in time, not a cause.
```

## Skills this path uses

| Step | Skill |
|---|---|
| Weekly numbers and metric definitions | [Analytics & Measurement](../../skills/analytics-measurement/SKILL.md) (weekly mode) |
| Reading finished experiments | [Experiment Coach](../../skills/experiment-coach/SKILL.md) (`readout`, [readout rules](../../skills/experiment-coach/references/readout.md)) |
| Choosing the next experiment | [Growth Strategy](../../skills/growth-strategy/SKILL.md) (next experiment) |
| Win-back and activation tests on the board | [Lifecycle & Retention](../../skills/lifecycle-retention/SKILL.md) |

## The demo, two weeks

> **DEMO DATA — fictional, for learning.** A made-up Egyptian COD skincare store.

- Week 1 inputs: [`data/`](data/) → [`outputs/week-1.md`](outputs/week-1.md) + [`outputs/carry-over-week-1.json`](outputs/carry-over-week-1.json). Two experiments finish (one pass, one in between), CPA delivered gets worse past the flag, so three decisions open.
- Week 2 inputs: [`data/week-2/`](data/week-2/) (metrics with `last_week` blank, the updated log, a `decisions.csv` that closes D-1-1 and D-1-2) + week 1's carry-over → [`outputs/week-2.md`](outputs/week-2.md) + [`outputs/carry-over-week-2.json`](outputs/carry-over-week-2.json). D-1-3 shows up again as still open; EXP-05 fails its rule while the team wrote "keep", which the page flags.

Self-check: `python3 paths/weekly-growth-meeting/weekly.py selftest`. Tests: [`tests/test_path_weekly.py`](../../tests/test_path_weekly.py).

## Meeting rules (30 minutes)

1. Numbers first, stories second: every explanation of a move is a hypothesis until a test or a definition check confirms it.
2. Read experiments only against the rule written before they started. No new rule after the data.
3. Every decision has one owner and a date. No owner = not a decision.
4. One next experiment leaves the room with an owner and a due date.
5. Open items carry over until someone closes them in `decisions.csv`.

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
