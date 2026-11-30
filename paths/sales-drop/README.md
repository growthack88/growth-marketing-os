# Path 1 · «المبيعات نزلت ليه؟» — Why did sales drop?

A starter you can run in two minutes: replace the three files in `data/` with yours, run one command, and get a report that **checks the measurement first**, then splits the change in delivered revenue into **traffic · conversion · AOV · delivery**, names the strongest supported explanation, its limits, and the first check or experiment.

The demo files are **DEMO DATA — fictional, for learning**: an Egyptian COD store, 1–14 Oct vs 15–28 Oct 2026, with **one planted measurement issue** (a tracking gap) that the run must catch before anything else. Real output: [outputs/report.md](outputs/report.md). The narrative read of it: [reference-output.md](reference-output.md).

## 1 · Run it

```bash
bash paths/sales-drop/run.sh
# your own periods:
PERIOD_A=2026-09-01:2026-09-14 PERIOD_B=2026-09-15:2026-09-28 bash paths/sales-drop/run.sh
```

Needs Python 3 only (no installs). Writes `paths/sales-drop/outputs/report.md`. Under the hood it runs:

```bash
python3 skills/analytics-measurement/scripts/measure.py report \
  --orders data/orders.csv --traffic data/traffic.csv --spend data/channel_spend.csv \
  --period-a 2026-10-01:2026-10-14 --period-b 2026-10-15:2026-10-28 --out outputs/report.md
```

## 2 · Replace `data/` with your files

Keep the column names (extra columns are ignored; a first line starting with `#` is skipped). Dates `YYYY-MM-DD` in **your business timezone**. Money in one currency.

| File | Columns | Notes |
|---|---|---|
| `data/orders.csv` | `order_id`, `date`, `status`, `value`, `channel` | One row per order placed. `status` ∈ `registered` (placed, not confirmed) · `confirmed` (confirmed, not yet delivered) · `delivered` · `returned` (refused/returned). `value` = order value. `channel` = the store's source field (e.g. meta, tiktok, google, organic). |
| `data/traffic.csv` | `date`, `channel`, `sessions` | Sessions per day per channel from GA4 (or your analytics). One row per day per channel. |
| `data/channel_spend.csv` | `date`, `channel`, `spend` | Ad spend per day per channel, same currency as orders. Channels with no spend can be left out. |

Pick two **comparable** periods: same length, same weekdays, no Eid/White Friday in only one of them, and old enough that most orders have been delivered or returned.

## 3 · Prompts to copy

**Claude Code** (repo open, skills installed):

```text
Use the analytics-measurement skill in decompose mode. Run paths/sales-drop/run.sh with
PERIOD_A=<start:end> PERIOD_B=<start:end>, read outputs/report.md, and answer me in Egyptian Arabic:
1) is the data trustworthy (QA first, with numbers), 2) what moved delivered revenue (traffic / CVR / AOV / delivery),
3) the strongest supported explanation with its label, 4) the limits, 5) the first check today and the first experiment.
Use growth-context.md for currency, timezone and what counts as a sale. No numbers that are not in the files.
```

**Any chat (ChatGPT, Claude.ai, Gemini)** — paste the three CSVs or attach them:

```text
أنا عندي 3 ملفات: orders.csv (order_id, date, status, value, channel) و traffic.csv (date, channel, sessions)
و channel_spend.csv (date, channel, spend). قارن الفترة A (من … لـ …) بالفترة B (من … لـ …).
1) الأول افحص القياس: أيام الـ sessions فيها وقعت والأوردرات مكملة؟ order_id متكرر؟ status غريب؟ أيام ناقصة؟ قولي الأيام والأرقام.
2) شيل الأيام البايظة من الـ sessions والأوردرات مع بعض وقارن متوسط اليوم.
3) قسّم التغير في الإيراد المُسلَّم = sessions × CVR × AOV × نسبة التسليم (بالقيمة)، بطريقة LMDI، ووريني إن الأجزاء مجموعها = التغير.
4) قولي القناة اللي شايلة أكبر جزء من التغير، وصنّف كل استنتاج: مؤكد بالبيانات / مدعوم جزئياً / فرضية.
5) حدود الاستنتاج، وأول فحص النهارده، وأول تجربة (holdout) بقاعدة قرار مكتوبة قبلها.
ممنوع أي رقم مش من الملفات أو من معادلة مكتوبة.
```

## 4 · Skills this path uses

- [analytics-measurement](../../skills/analytics-measurement/SKILL.md) — QA, reconcile and the decomposition (`measure.py report`).
- [funnel-decomposition](../../skills/funnel-decomposition/SKILL.md) — when conversion is the top factor and you have step-level data.
- [mena-ads](../../skills/mena-ads/SKILL.md) — when traffic or a channel's quality is the top factor.
- [cro-audit](../../skills/cro-audit/SKILL.md) — when on-site conversion is the top factor.
- [experiment-coach](../../skills/experiment-coach/SKILL.md) — to write and size the holdout that confirms the cause.

## 5 · What the run checks before it explains anything

- **Tracking gap:** a day whose sessions are < 50% of its period's median while its orders are ≥ 50% of median. Those days are removed from sessions **and** orders for the CVR/traffic reading (`--gap-ratio` changes the 50%).
- Missing traffic days, days with no orders, duplicate order ids, unknown statuses, zero-value orders.
- Then it shows the store totals for all days (the orders on gap days are real), the QA-adjusted decomposition, and — if a gap was found — the raw decomposition you would have trusted, so you can see how wrong it was.

Tested end to end by [tests/test_path_sales_drop.py](../../tests/test_path_sales_drop.py) (the report must list the tracking gap first, then the decomposition, and the committed report must match a fresh run).

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
