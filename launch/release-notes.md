# Growth Marketing OS v2.0.0 — release notes

**Start with a question, not with a file.** v2 turns the library into seven installable plugins, three end-to-end paths you can run on demo data, three offline tools, and one entry point (the Growth Strategist) that picks the right skills for your question. Everything is MIT, bilingual (Egyptian Arabic, White Arabic, English), and works on files you export yourself.

Start here: [QUICKSTART.md](../QUICKSTART.md) · [README](../README.md) · [العربية](../README.ar.md)

## Try it in 3 commands

```bash
git clone https://github.com/growthack88/growth-marketing-os.git && cd growth-marketing-os
bash paths/sales-drop/run.sh
python3 skills/content-studio/scripts/claim_check.py skills/content-studio/examples/linkedin-post.eg.draft.md --source skills/content-studio/examples/founder-notes.eg.md
```

1. Clones the repo (Python 3 is the only requirement for steps 2 and 3).
2. Runs Path 1 on demo data and writes `paths/sales-drop/outputs/report.md`. The report flags a tracking gap first (4 days where sessions vanished while orders continued), removes those days, and only then splits the change in delivered revenue. Compare it with the [committed report](../paths/sales-drop/outputs/report.md).
3. Runs the Content Studio claim checker on a demo LinkedIn draft. It marks 10 claims TRACED and 1 UNVERIFIED: the «40%» that is not in the founder's notes. See the [claim check report](../skills/content-studio/examples/claim-check-report.md).

Then open `tools/index.html` in a browser for the interactive tools. In Claude Code: `/plugin marketplace add growthack88/growth-marketing-os` and `/plugin install growth-os@growth-marketing-os`.

## What's new

### Entry point and shared context

- **[Growth Strategist](../skills/growth-strategist/SKILL.md)** (plugin `growth-strategist`): reads a question in Arabic or English, reads `growth-context.md`, picks which skills run and in what order, passes a handoff packet between them, and returns one answer with evidence, confidence limits and one next step. For ChatGPT, Gemini and other chats it gives [copy-paste prompts per step](../skills/growth-strategist/references/manual-mode.md).
- **[growth-context.md](../context/growth-context.template.md)** + the [growth-context](../skills/growth-context/SKILL.md) skill: one file with product, market, ICP, offer, goal, channels, voice, data sources and metric definitions (including placed vs confirmed vs delivered for COD). Every skill reads it and asks only for what's missing. Examples: [COD store](../context/examples/cod-store.growth-context.md), [SaaS](../context/examples/saas.growth-context.md), [agency](../context/examples/agency.growth-context.md).

### The seven plugins

| Plugin | New or extended skills | What you can try |
|---|---|---|
| `customer-research` | [customer-research](../skills/customer-research/SKILL.md) | `python3 skills/customer-research/scripts/voc_tag.py paths/voc-to-ad-and-page/data/reviews.csv`: first-pass tagging of objections, motives and alternatives, every row kept with its quote ID |
| `content-studio` | [content-studio](../skills/content-studio/SKILL.md) | [examples/](../skills/content-studio/examples/): founder notes → voice profile → LinkedIn post, newsletter section, 60-second video script, SEO outline; `claim_check.py` and `voice_profile.py` |
| `cro-offers` | [cro-audit](../skills/cro-audit/SKILL.md), [offer-lab](../skills/offer-lab/SKILL.md) | [demo audit](../skills/cro-audit/examples/demo-audit-output.md) with every finding labelled UI observation or data-supported; offers compared on margin per 100 visits |
| `mena-ads` (extended) | [mena-ads](../skills/mena-ads/SKILL.md) | New `decide` (scale / hold / investigate / stop per campaign from a CSV, on delivered orders when available) and `reconcile` (platform purchases vs store orders): [real output](../skills/mena-ads/examples/decide-output.md) |
| `analytics-measurement` | [analytics-measurement](../skills/analytics-measurement/SKILL.md) | Measurement QA, reconciliation, LMDI decomposition, cohorts, weekly report: [examples](../skills/analytics-measurement/examples/README.md) |
| `lifecycle-retention` | [lifecycle-retention](../skills/lifecycle-retention/SKILL.md) | Activation event, time to second purchase, time to first value, win-back with a holdout |
| `growth-strategy` | [growth-strategy](../skills/growth-strategy/SKILL.md), [partner-map](../skills/partner-map/SKILL.md) | Ranked backlog ending in one experiment for Experiment Coach: [walkthrough](../skills/growth-strategy/examples/demo-walkthrough.md) |

Plus `growth-os` (everything in one install). Each plugin also ships `growth-context`.

### Three end-to-end paths

| Path | Run | Reference |
|---|---|---|
| [«المبيعات نزلت ليه؟» Why did sales drop?](../paths/sales-drop/README.md) | `bash paths/sales-drop/run.sh` | [reference-output.md](../paths/sales-drop/reference-output.md) |
| [«من صوت العميل للإعلان والصفحة» Customer voice to ad and page](../paths/voc-to-ad-and-page/README.md) | prompt in the path README | [reference-output.md](../paths/voc-to-ad-and-page/reference-output.md) |
| [«اجتماع الجروث الأسبوعي» Weekly growth meeting](../paths/weekly-growth-meeting/README.md) | `python3 paths/weekly-growth-meeting/weekly.py run …` | [week-1](../paths/weekly-growth-meeting/outputs/week-1.md) → [week-2](../paths/weekly-growth-meeting/outputs/week-2.md) |

### Tools and shared assets

- **[«لو دي فلوسك؟»](../tools/if-it-were-your-money/index.html)**: five fictional campaign cases. You see the platform dashboard, reveal up to three extra numbers, decide scale / stop / ask for more data, then see delivery, costs and Real ROAS. Share a case without the answer and compare decisions with a friend.
- **[«فاضل كام من الأوردر؟»](../tools/order-profit/index.html)**: COD contribution margin after ads, max ad cost per registered order, effect of delivery rate.
- **[«خصم ولا شحن مجاني ولا Bundle؟»](../tools/offer-compare/index.html)**: offers on margin per 100 visits with break-even conversion and order value.
- **[Failed experiments bank](../failed-experiments/README.md)**: case template, evidence scale E0–E4, offline browser index, and an issue form to submit a case. One educational (fictional) case so far.
- **[n8n agency report](../workflows/n8n/agency-report/README.md)**: an importable workflow that turns performance and orders CSVs into a client report draft; the email node ships disabled.

All tools are static pages: no sign-up, no external requests, work from `file://`.

### Quality

- `bash scripts/run_tests.sh` runs repo validation, Python (unittest) and JS (node:test) tests, every script's `selftest`, the failed-bank index check and the link check. A `tests` GitHub Actions workflow runs it too.
- [docs/AUTHORING.md](../docs/AUTHORING.md): the contract every new skill, path and tool follows (evidence labels, `[needs data]`, no invented numbers or testimonials, no transliterated English terms).

## What stayed compatible

- **Install names unchanged:** `mena-ads` and `experiment-coach` keep their plugin names and commands. `/plugin install mena-ads@growth-marketing-os` and `/plugin install experiment-coach@growth-marketing-os` work as before.
- **`ads_calc.py` v1 subcommands unchanged:** `breakeven`, `cod`, `learning`, `verdict`, `vat`, `split`. v2 only adds `decide`, `reconcile` and `selftest`.
- Every v1 prompt, skill, agent, GPT config, benchmark, playbook and swipe file is still at the same path.

## Known limits

- **Demo data is fictional.** Every path, example and tool ships with demo files labelled `DEMO DATA — fictional, for learning`. They show how the method works, not what results to expect.
- **No real failed experiment yet.** The bank has one educational case; the first real one needs the owner's own numbers and permission to publish.
- **Claude.ai upload files** (`install.sh --zip`) exist only for `experiment-coach` and `mena-ads`.
- **No live API connectors.** Skills and tools work on files you export (CSV, screenshots, text), not on connected ad accounts or stores.
- **Tools are not on GitHub Pages yet.** Open `tools/index.html` from your clone.
- **One-step install** with `--marketplace` needs Claude Code 2.1.275 or later; on older versions add the marketplace first.
- Hosts without skills (ChatGPT, Gemini) run the chains by hand through manual mode; the Growth Strategist says so instead of pretending to run them.
