# n8n · «تقرير الوكالة الجاهز» — the ready agency report

An importable n8n workflow that turns two CSV files (ad performance + store orders) into a **Markdown draft of the client report**: what changed between two periods, the supported causes (with a decomposition whose parts add up to the change), the unknowns the files can't explain, and the decision needed from the client. It runs on your machine and **sends nothing anywhere** — an email node exists but is disabled.

Real output on the sample files: [output-example.md](output-example.md). Sample files are **DEMO DATA — fictional, for learning**.

```
Run manually → Settings → Read performance → Extract performance (CSV)
             → Read orders (once) → Extract orders (CSV) → Build report (Code, JS)
             → Markdown to file → Write draft to disk → Email draft (disabled)
```

## Files

| File | What it is |
|---|---|
| [agency-report.workflow.json](agency-report.workflow.json) | The workflow to import |
| [samples/performance.csv](samples/performance.csv) | `date, channel, spend, impressions, clicks, platform_purchases, platform_revenue` — one row per day per ad channel |
| [samples/orders.csv](samples/orders.csv) | `order_id, date, status, value, channel` — one row per store order; `status` ∈ registered · confirmed · delivered · returned |
| [output-example.md](output-example.md) | The draft produced by n8n from the samples |
| `output/` | Where the workflow writes `agency-report-draft.md` (the folder must exist; it ships with a `.gitkeep`) |

## Setup and run (n8n UI)

1. In n8n: **Workflows → Import from File** → `agency-report.workflow.json`.
2. Open the **Settings** node and set `folder` to the full path of this folder on your machine, e.g. `/Users/you/growth-marketing-os/workflows/n8n/agency-report` (or start n8n with the environment variable `GMOS_AGENCY_DIR` set to it — the default expression uses it when present). Set `client`, `currency`, `period_a` and `period_b` (`YYYY-MM-DD:YYYY-MM-DD`; leave both empty to split the date range into two halves).
3. Click **Execute workflow**. The draft appears in `output/agency-report-draft.md`.

If n8n refuses to read the files, your instance may restrict file access: allow this folder with `N8N_RESTRICT_FILE_ACCESS_TO=/path/to/agency-report` and restart n8n.

## Point it at your own files

- Replace `samples/performance.csv` and `samples/orders.csv` with your exports, same column names (extra columns are ignored; header case and spaces don't matter).
- The sample files start with a `# DEMO DATA …` line, so both **Extract** nodes use the option *Start line = 2*. If your files start directly with the header row, set *Start line* to `1` in both Extract nodes.
- `channel` in orders must use the same names as `channel` in performance (e.g. `meta`, `snapchat`); orders from other channels count as organic (used only in MER).
- Money in one currency. Dates in your business timezone.

## What the Code node computes

- **Change:** spend, clicks, platform-reported purchases, store orders and delivered orders from paid channels, delivered revenue, cost per delivered order (spend ÷ delivered orders), MER (all delivered revenue ÷ spend), platform ROAS (platform revenue ÷ spend).
- **Supported causes:** paid delivered revenue = clicks × click→order rate × AOV × delivery rate, split with LMDI-I (falls back to sequential substitution if a factor is zero) — the parts add up exactly to the change. Then the channel where the largest negative factor sits.
- **Unknowns:** the platform-vs-store purchase gap (platform exports have no order ids, so it is **not split**), open orders whose delivery outcome is unknown, no session data, last-touch channel.
- **Decision needed:** one decision tied to the largest negative factor (e.g. approve a confirmation/deposit holdout on the channel whose delivery rate fell), plus closing the open orders.

Labels follow the repo's evidence rules: confirmed by data · supported (partial data) · hypothesis. For the deeper analysis behind it see [analytics-measurement](../../../skills/analytics-measurement/SKILL.md).

## Optional email

The **Email draft (disabled)** node is off on purpose. To use it: add SMTP credentials, set the addresses, review a draft first, then enable the node. Nothing else in the workflow talks to the network.

## How it was verified

Executed inside **n8n 1.86.1** (Homebrew install) on 2026-11-30, under Node 22 (n8n 1.86.1 refuses Node 26, so the Homebrew `node@22` binary was used), with a throw-away user folder:

```bash
export N8N_USER_FOLDER=/private/tmp/claude-501/gmos-n8n
export GMOS_AGENCY_DIR="$PWD/workflows/n8n/agency-report"
NODE22=/opt/homebrew/opt/node@22/bin/node
N8N=/opt/homebrew/lib/node_modules/n8n/bin/n8n
$NODE22 $N8N --version                                    # 1.86.1
$NODE22 $N8N import:workflow --input=workflows/n8n/agency-report/agency-report.workflow.json
$NODE22 $N8N execute --id=gmosAgencyRpt001                # "Execution was successful"
cp workflows/n8n/agency-report/output/agency-report-draft.md workflows/n8n/agency-report/output-example.md
```

All ten nodes ran; the disabled email node only passed the item through (no credentials, nothing sent). [output-example.md](output-example.md) is that run's file, unedited. `tests/js/agency-report.test.mjs` re-runs the Code node on the samples with plain Node and checks it reproduces `output-example.md` exactly, plus the node chain and that no enabled node can send data out.

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
