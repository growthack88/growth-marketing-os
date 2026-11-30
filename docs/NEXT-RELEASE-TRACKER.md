# v2.0.0 release tracker — coverage of every requirement

Status as of 2026-11-30, branch `feat/next-release`. Every row was built, run and tested on this branch. "Reused" says what existed before v2 and was kept; "Built" says what v2 added. Run everything with `bash scripts/run_tests.sh`.

**Totals:** 10 plugins in the marketplace (`claude plugin validate .` passes, no advice), 29 skills, 223 Python tests + 27 JS tests passing (also on Python 3.12 like CI), 11 script self-tests, repo validator and link check green.

## Shared foundation

| Item | Where | How the user runs it | Example / real output | Test (result) |
|---|---|---|---|---|
| Business context | [context/growth-context.template.md](../context/growth-context.template.md), [skills/growth-context](../skills/growth-context/SKILL.md) | `cp context/growth-context.template.md growth-context.md`; check it: `python3 skills/growth-context/scripts/context_check.py check growth-context.md --task all` | [COD store](../context/examples/cod-store.growth-context.md) · [SaaS](../context/examples/saas.growth-context.md) · [agency](../context/examples/agency.growth-context.md) | `tests/test_context.py` 20 ✓ · selftest ✓ (missing fields, revenue counted at two stages, currency/timezone gaps) |
| Growth Strategist | [skills/growth-strategist](../skills/growth-strategist/SKILL.md) + routing, handoff, manual mode | `/plugin install growth-strategist …` then ask in AR/EN; other hosts: [manual-mode.md](../skills/growth-strategist/references/manual-mode.md) | [cod-sales-drop-and-ad-review.md](../skills/growth-strategist/examples/cod-sales-drop-and-ad-review.md) (5-step chain) | `tests/test_strategist.py` 12 ✓ (six questions + three paths routed to real skills) |

## The seven plugins

| Plugin | Where | How to run | Example / real output | Test (result) | Reused vs built |
|---|---|---|---|---|---|
| A. `customer-research` | [skills/customer-research](../skills/customer-research/SKILL.md) | `/plugin install customer-research …`; `python3 skills/customer-research/scripts/voc_tag.py reviews.csv` | [voc-tag-output.md](../skills/customer-research/examples/voc-tag-output.md), [apply-output.md](../skills/customer-research/examples/apply-output.md) (evidence table, top objection, segment, offer change) | `tests/test_voc.py` 19 ✓ · selftest ✓ | Reused 5 community research skills; built the skill, the EN/AR tagger with quote IDs and Arabic normalisation |
| B. `content-studio` | [skills/content-studio](../skills/content-studio/SKILL.md) | `/plugin install content-studio …`; `python3 skills/content-studio/scripts/claim_check.py draft.md --source notes.md` | [examples/](../skills/content-studio/examples/): LinkedIn (EG), newsletter (White AR), 60s script, SEO outline, voice profile, [claim-check-report.md](../skills/content-studio/examples/claim-check-report.md) catching an invented «40%» | `tests/test_content.py` 24 ✓ · 2 selftests ✓ | Reused copy-localizer, copywriter, content prompts and hook bank; built strategy→format flow, voice profile, claim checker. Voice notes: works on a transcript (honest limit) |
| C. `cro-offers` | [skills/cro-audit](../skills/cro-audit/SKILL.md), [skills/offer-lab](../skills/offer-lab/SKILL.md) | `/plugin install cro-offers …`; `python3 skills/offer-lab/scripts/offer_calc.py compare --file offers.json` | [demo-audit-output.md](../skills/cro-audit/examples/demo-audit-output.md) (5 modes, evidence-level labels, change + metric + guardrail), [offer output](../skills/offer-lab/examples/cod-store-offers.output.txt) | `tests/test_offer.py` 21 ✓, `test_offer_parity.py` ✓ (Python = JS within 1e-9) · selftest ✓ | Reused CRO prompts, teardown agent, funnel-decomposition; built both skills and the offer maths |
| D. `mena-ads` (Paid Media & Creative) | [skills/mena-ads](../skills/mena-ads/SKILL.md) | same install name as v1; `python3 skills/mena-ads/scripts/ads_calc.py decide --csv campaigns.csv --target-cpa 250` (or the `--price --cogs …` economics flags), `… reconcile --csv store-vs-platform.csv` | [decide-output.md](../skills/mena-ads/examples/decide-output.md), [decision-memo.md](../skills/mena-ads/examples/decision-memo.md) with next creative brief | `tests/test_mena_ads_decide.py` 23 ✓ (incl. v1 outputs byte-identical) · selftest 13/13 | Reused everything in v1 unchanged; built `decide`/`reconcile`, decision rules, creative fatigue, account review, search terms, page match |
| E. `analytics-measurement` | [skills/analytics-measurement](../skills/analytics-measurement/SKILL.md) | `/plugin install analytics-measurement …`; `python3 skills/analytics-measurement/scripts/measure.py purchases --file ga4.csv` | [examples/outputs](../skills/analytics-measurement/examples/): fixture with one known duplicate (ORD-1004, 1,250.00 EGP), reconcile, cohort, weekly | `tests/test_measure.py` 15 ✓ (duplicate found, impact exactly +1 purchase / +1,250.00; decomposition sums to the delta) · selftest ✓ | Reused funnel-decomposition, benchmark-analyst; built the skill and `measure.py` |
| F. `lifecycle-retention` | [skills/lifecycle-retention](../skills/lifecycle-retention/SKILL.md) | `/plugin install lifecycle-retention …`; `python3 skills/lifecycle-retention/scripts/retention.py repeat --orders orders.csv` | [store](../skills/lifecycle-retention/examples/store/README.md) and [subscription](../skills/lifecycle-retention/examples/subscription/README.md) plans with real outputs; correlation vs cause labelled | `tests/test_retention.py` 23 ✓ · selftest ✓ | Reused churn/onboarding community skills, email prompts, WhatsApp bank; built the skill and `retention.py` |
| G. `growth-strategy` | [skills/growth-strategy](../skills/growth-strategy/SKILL.md), [skills/partner-map](../skills/partner-map/SKILL.md) | `/plugin install growth-strategy …`; `python3 skills/growth-strategy/scripts/growth_calc.py prioritize backlog.csv` | [demo-walkthrough.md](../skills/growth-strategy/examples/demo-walkthrough.md) ending in one experiment card (audience, hypothesis, owner, cost, threshold, next step) | `tests/test_growth_strategy.py` 21 ✓ · selftest ✓ | Reused Experiment Coach (design + readout) and growth prompts; built the skill, channel economics and prioritisation |

`experiment-coach` stays installable under its v1 name, unchanged. `growth-os` installs all of the above.

## The three paths

| Path | Where | How to run | Reference output | Test (result) |
|---|---|---|---|---|
| 1. «المبيعات نزلت ليه؟» | [paths/sales-drop](../paths/sales-drop/README.md) | `bash paths/sales-drop/run.sh` | [outputs/report.md](../paths/sales-drop/outputs/report.md) (real run) + [reference-output.md](../paths/sales-drop/reference-output.md): the planted tracking gap (20–23 Oct) is caught first; after excluding it, delivered revenue −11.4%/day, main driver delivery rate (60% of the fall), concentrated in TikTok | `tests/test_path_sales_drop.py` 5 ✓ (committed report = fresh run) |
| 2. «من صوت العميل للإعلان والصفحة» | [paths/voc-to-ad-and-page](../paths/voc-to-ad-and-page/README.md) | `python3 skills/customer-research/scripts/voc_tag.py paths/voc-to-ad-and-page/data/reviews.csv` then the prompt in the README | [reference-output.md](../paths/voc-to-ad-and-page/reference-output.md): trust objection (10/40, quote IDs) → angle → ad (EG + EN) → page before/after → test sized by `exp_calc.py ab` (13,532 per arm, ~5 weeks) | `tests/test_path_voc.py` 9 ✓ (every quoted ID exists; pasted outputs = fresh runs) |
| 3. «اجتماع الجروث الأسبوعي» | [paths/weekly-growth-meeting](../paths/weekly-growth-meeting/README.md) | `python3 paths/weekly-growth-meeting/weekly.py run --data …` (see README) | [week-1.md](../paths/weekly-growth-meeting/outputs/week-1.md) → [week-2.md](../paths/weekly-growth-meeting/outputs/week-2.md) using `carry-over-week-1.json` | `tests/test_path_weekly.py` 14 ✓ (week 2 carries week 1's open decision and experiments) |

## The six extras

| Extra | Where | How to run | Example | Test (result) |
|---|---|---|---|---|
| 1. «لو دي فلوسك؟» | [tools/if-it-were-your-money](../tools/if-it-were-your-money/index.html) | open in a browser (works offline) | 5 fictional cases; blind link `#c=k5`, compare link `#c=k5&a=…`, "open in profit calculator" pre-fills | `tests/js/challenge.test.mjs` 8 ✓; checked by hand at 375px RTL: reveal maths re-computed (−7,257 EGP, real ROAS 2.96), blind link carries no answer, friend flow shows both decisions |
| 2. «فاضل كام من الأوردر؟» | [tools/order-profit](../tools/order-profit/index.html), logic [tools/shared/econ.js](../tools/shared/econ.js) | open in a browser | cost-allocation table + delivery sensitivity | `tests/js/econ.test.mjs` 7 ✓ (zero orders, zero delivery, invalid, same numbers as `ads_calc.py cod`); 375px: 0% delivery shows no NaN, 150% shows an error |
| 3. Failed experiments bank | [failed-experiments/](../failed-experiments/README.md), issue form [.github/ISSUE_TEMPLATE/failed-experiment.yml](../.github/ISSUE_TEMPLATE/failed-experiment.yml) | open `failed-experiments/index.html`; add a case → `python3 scripts/build_failed_index.py` | one educational case, tagged | `tests/test_failed_bank.py` 11 ✓; `--check` in sync. **Blocked:** first real case needs publishable numbers from the owner |
| 4. خصم ولا شحن مجاني ولا Bundle؟ | [tools/offer-compare](../tools/offer-compare/index.html) | open in a browser | margin per 100 visits, break-even CVR/AOV, "prepare in Experiment Coach" prompt with the scenario's numbers | `tests/js/offer.test.mjs` 7 ✓ + parity test; 375px checked |
| 5. «مين عنده عميلي بالفعل؟» | [skills/partner-map](../skills/partner-map/SKILL.md) | `/plugin install growth-strategy …`, ask "who already has my customer?" | [StartupKit / studios / white-label example](../skills/partner-map/examples/startupkit-studios-whitelabel.md) (illustrative) | `tests/test_partner_map.py` 5 ✓ (3 partner types × all fields, no claimed results) |
| 6. n8n agency report | [workflows/n8n/agency-report](../workflows/n8n/agency-report/README.md) | import the JSON into n8n, run | [output-example.md](../workflows/n8n/agency-report/output-example.md) (real n8n output) | Imported and executed inside **n8n 1.86.1** (Node 22, temp user folder): all 10 nodes ran, email node disabled. `tests/js/agency-report.test.mjs` 5 ✓ reproduces the output byte for byte |

## Discovery, docs and release

| Item | Where | Check |
|---|---|---|
| README around user questions + catalog kept | [README.md](../README.md), [README.ar.md](../README.ar.md) | links checked by `scripts/check_links.py` |
| Quick start AR + EN | [QUICKSTART.md](../QUICKSTART.md) | commands run on this branch |
| Plugin manifests | [.claude-plugin/marketplace.json](../.claude-plugin/marketplace.json) | `claude plugin validate .` ✓; `scripts/validate_repo.py` ✓ |
| CI | [.github/workflows/tests.yml](../.github/workflows/tests.yml) | runs `scripts/run_tests.sh` |
| Launch materials | [launch/](../launch/) | every claim maps to a file or command |

## Open items

- First real failed experiment: needs verifiable, publishable numbers from the owner.
- Tools are ready for GitHub Pages but not published (publishing is outside this release task).
- Content Studio does not transcribe audio itself; it uses the host's transcription or asks for a transcript.

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
