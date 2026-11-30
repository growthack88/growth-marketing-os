<div align="center">

<img src="_brand/social-preview.png" alt="Growth Marketing OS — the open-source growth stack by Mahmoud Omar: Claude plugins, skills, interactive tools and playbooks in English and Arabic" width="100%">

# Growth Marketing OS

**An open-source, practical growth and marketing reference for founders, marketers, store owners and agency teams, in English and العربية.**
Bring a business question and your data; get an analysis, a ready asset or a testable decision, and know how to measure the result.

<p dir="rtl">مرجع عملي مفتوح المصدر للجروث والماركتنج: تدخل بسؤال تجاري وبياناتك، وتطلع بتحليل أو مادة جاهزة أو قرار تقدر تختبره، وتعرف هتقيس النتيجة إزاي.</p>

[العربية](README.ar.md) · [Quick Start](QUICKSTART.md) · [Ask a question](#ask-a-question) · [7 plugins](#the-seven-plugins) · [3 paths](#three-end-to-end-paths) · [Tools](#interactive-tools) · [Catalog](#asset-catalog) · [MIT License](LICENSE)

</div>

---

## Contents

- [Ask a question](#ask-a-question)
- [Quick start](#quick-start)
- [The seven plugins](#the-seven-plugins)
- [Three end-to-end paths](#three-end-to-end-paths)
- [Interactive tools](#interactive-tools)
- [Shared context and the Growth Strategist](#shared-context-and-the-growth-strategist)
- [Featured: MENA Ads Command Center](#featured-mena-ads-command-center)
- [Featured: Experiment Coach](#featured-experiment-coach)
- [Asset catalog](#asset-catalog) (for advanced users)
- [Repository map](#repository-map)
- [How every asset is built](#how-every-asset-is-built)
- [Contributing](#contributing)
- [License and attribution](#license-and-attribution)

## Ask a question

Start from the question you actually have. Each row works with the Growth Strategist (it routes for you) or with the skill named directly.

| Your question | What runs | Try it on demo data |
|---|---|---|
| **«مبيعاتي نزلت»** · My sales dropped | Measurement check → decomposition (traffic × conversion × order value × delivery) → strongest supported cause → first check or test | [Path 1](paths/sales-drop/README.md) · `bash paths/sales-drop/run.sh` |
| **«راجع إعلاني»** · Review my ad | [MENA Ads](skills/mena-ads/SKILL.md) `decide`: scale / hold / investigate / stop on delivered orders, with the evidence needed and the next creative brief | [example](skills/mena-ads/examples/) |
| **«راجع اللاندنج»** · Review my landing page | [CRO Audit](skills/cro-audit/SKILL.md): mobile screenshots, ad-to-page match, page and checkout, every finding labelled UI observation or data-supported, turned into a change + metric + guardrail | [example](skills/cro-audit/examples/demo-audit-output.md) |
| **«أرقامي مختلفة»** · My numbers don't match | [Analytics & Measurement](skills/analytics-measurement/SKILL.md): duplicate purchases, currency/timezone, platform vs store vs GA4 reconciliation, the unexplained gap shown plainly | [examples](skills/analytics-measurement/examples/) |
| **«اكتب محتوى من خبرتي»** · Write content from my experience | [Content Studio](skills/content-studio/SKILL.md): ideas from your notes or a voice-note transcript, drafts in your voice (Egyptian, White Arabic, English), and a claim checker that flags any number or story not in your sources | [examples](skills/content-studio/examples/) |
| **«ساعدني أختار تجربة نمو»** · Help me pick a growth experiment | [Growth Strategy](skills/growth-strategy/SKILL.md) → [Experiment Coach](skills/experiment-coach/SKILL.md): bottleneck, ranked backlog, one experiment with audience, hypothesis, owner, cost and decision line | [walkthrough](skills/growth-strategy/examples/demo-walkthrough.md) |

## Quick start

```text
/plugin marketplace add growthack88/growth-marketing-os
/plugin install growth-os@growth-marketing-os
```

Then copy `context/growth-context.template.md` to your project as `growth-context.md` and ask in your own words. No Claude Code? Run `bash paths/sales-drop/run.sh` after cloning, or use the [copy-paste manual mode](skills/growth-strategist/references/manual-mode.md) in ChatGPT or Gemini. Full steps in Arabic and English: **[QUICKSTART.md](QUICKSTART.md)**.

## The seven plugins

Install everything with `growth-os`, or one area at a time with `/plugin install <name>@growth-marketing-os`. Every plugin ships the shared [growth-context](skills/growth-context/SKILL.md) skill.

| Plugin | Area | Skills | What it gives you |
|---|---|---|---|
| `customer-research` | A. Customer & market research | [customer-research](skills/customer-research/SKILL.md) + 5 community skills | Voice of customer with every conclusion tied to its quote ID, motives, objections, alternatives, JTBD, ICP, competitor offers, pricing assumptions |
| `content-studio` | B. Content studio | [content-studio](skills/content-studio/SKILL.md), [arabic-copy-localizer](skills/arabic-copy-localizer/SKILL.md), [conversion-copywriter](skills/conversion-copywriter/SKILL.md) | Strategy tied to a goal, notes → LinkedIn, newsletter, video script, SEO page, founder voice profile, claim check |
| `cro-offers` | C. CRO & offers | [cro-audit](skills/cro-audit/SKILL.md), [offer-lab](skills/offer-lab/SKILL.md), [funnel-decomposition](skills/funnel-decomposition/SKILL.md) | Page and checkout audits, ad-to-page match, discount vs free shipping vs bundle on margin per 100 visits |
| `mena-ads` | D. Paid media & creative | [mena-ads](skills/mena-ads/SKILL.md) + COD, copy, buyer and benchmark skills | Audits, scale / hold / investigate / stop, fatigue, search terms, delivered-order ROAS, CTWA, Arabic copy by dialect |
| `analytics-measurement` | E. Analytics & measurement | [analytics-measurement](skills/analytics-measurement/SKILL.md) | Tracking plan, event dictionary, duplicate purchases, reconciliation, attribution windows, cohorts, weekly report |
| `lifecycle-retention` | F. Lifecycle & retention | [lifecycle-retention](skills/lifecycle-retention/SKILL.md) + churn and onboarding skills | Activation event, time to 2nd purchase, time to first value, email/WhatsApp/push, win-back with a holdout |
| `growth-strategy` | G. Growth strategy & distribution | [growth-strategy](skills/growth-strategy/SKILL.md), [partner-map](skills/partner-map/SKILL.md), [experiment-coach](skills/experiment-coach/SKILL.md) | Bottleneck, channel economics, partners and white-label, ranked experiments, one clear next test |

Install one area in one step (Claude Code 2.1.275 or later):

```text
/plugin install growth-strategist --marketplace growthack88/growth-marketing-os
/plugin install customer-research --marketplace growthack88/growth-marketing-os
/plugin install content-studio --marketplace growthack88/growth-marketing-os
/plugin install cro-offers --marketplace growthack88/growth-marketing-os
/plugin install mena-ads --marketplace growthack88/growth-marketing-os
/plugin install analytics-measurement --marketplace growthack88/growth-marketing-os
/plugin install lifecycle-retention --marketplace growthack88/growth-marketing-os
/plugin install growth-strategy --marketplace growthack88/growth-marketing-os
/plugin install growth-os --marketplace growthack88/growth-marketing-os
```

On older versions, add the marketplace first (`/plugin marketplace add growthack88/growth-marketing-os`), then `/plugin install <name>@growth-marketing-os`.

Existing installs keep working: `mena-ads` and `experiment-coach` keep their names and commands.

## Three end-to-end paths

Each path has a starter, demo inputs, one way to run it, a reference output and links to the skills it uses. Try it on the demo files, then replace them with yours.

| Path | In | Out |
|---|---|---|
| [«المبيعات نزلت ليه؟» · Why did sales drop?](paths/sales-drop/README.md) | Orders, channel spend, traffic, two periods | Measurement QA first, the change split by traffic, conversion, order value and delivery, the strongest supported explanation, its limits, the first check |
| [«من صوت العميل للإعلان والصفحة» · Customer voice to ad and page](paths/voc-to-ad-and-page/README.md) | Reviews or interviews, current ad, product page | Objection with quote IDs → selling angle → ad copy → matching page edit → sized test |
| [«اجتماع الجروث الأسبوعي» · Weekly growth meeting](paths/weekly-growth-meeting/README.md) | Goal, this week's numbers, experiment log | One page: what changed, what we learned, decisions, next experiment, owner, date, plus a carry-over file for next week |

## Interactive tools

Static pages in [`tools/`](tools/index.html): open them in a browser, no sign-up, nothing leaves your device. Demo numbers are educational.

| Tool | What it does |
|---|---|
| [«لو دي فلوسك؟» · If it were your money](tools/if-it-were-your-money/index.html) | See a campaign, pick the extra numbers you need, decide scale / stop / ask more, then the delivery and costs are revealed. Share the case blind and compare decisions with a friend |
| [«فاضل كام من الأوردر؟» · What's left from the order?](tools/order-profit/index.html) | COD contribution margin after ads, the maximum cost per registered order, and the effect of delivery rate |
| [«خصم ولا شحن مجاني ولا Bundle؟» · Discount, free shipping or bundle?](tools/offer-compare/index.html) | Offers compared on margin per 100 visits with break-even conversion and order value, then sent to Experiment Coach |
| [Failed growth experiments bank](failed-experiments/README.md) | Browsable failures with hypothesis, change, result and alternative explanations. [Add yours](failed-experiments/README.md) |
| [n8n agency report](workflows/n8n/agency-report/README.md) | Import a workflow, drop in performance and orders files, get a client report draft: the change, supported causes, unknowns, the decision needed |

## Shared context and the Growth Strategist

- **[growth-context.md](context/growth-context.template.md)**: one file with your product, market, ICP, offer, goal, channels, constraints, voice and data sources, plus what *conversion*, *revenue* and *active customer* mean for you (and placed vs confirmed vs delivered for COD). Every skill reads it and asks only for what's missing. Examples: [COD store](context/examples/cod-store.growth-context.md) · [SaaS](context/examples/saas.growth-context.md) · [agency](context/examples/agency.growth-context.md).
- **[Growth Strategist](skills/growth-strategist/SKILL.md)**: the entry point. It reads your question in Arabic or English, picks the skills and their order, passes results along and returns one answer with evidence, confidence limits and the next step. It says honestly what your host can run on its own and gives [copy-paste prompts](skills/growth-strategist/references/manual-mode.md) where it can't.

## Featured: MENA Ads Command Center

A complete paid-ads skill for the Arab world (**مركز قيادة الإعلانات**): scored account audits, media plans, scale/kill decisions, Arabic ad copy by dialect, delivered-order ROAS for COD, Snapchat and Click-to-WhatsApp playbooks, and Ramadan planning across Meta, Google, TikTok, Snapchat, LinkedIn and X.

Install in Claude Code:

```
/plugin marketplace add growthack88/growth-marketing-os
/plugin install mena-ads@growth-marketing-os
```

Using ChatGPT, Gemini, Cursor or Codex? → [Install guide for every AI](skills/mena-ads/README.md#install-pick-your-ai) · [ChatGPT / Gemini config](gpts/mena-ads-gpt.md)

## Featured: Experiment Coach

**مدرب التجارب** is a growth-experiment lead that lives in your chat. Tell it "I have an idea, help me check it before I build" and it finds the riskiest assumption, writes the interview script, computes your pass line, sample and budget, writes the smoke-test page and ads, and judges the results against a rule written before the data. After launch it ranks experiments, sizes A/B tests and reads them out. It works with GrowthLab simulation exports and never invents benchmark numbers.

Install in Claude Code:

```
/plugin marketplace add growthack88/growth-marketing-os
/plugin install experiment-coach@growth-marketing-os
```

Using ChatGPT, Gemini or another AI? → [Install guide for every AI](skills/experiment-coach/README.md#install-pick-your-ai) · [ChatGPT / Gemini config](gpts/experiment-coach-gpt.md)

## Asset catalog

Level: 🟢 beginner · 🟡 intermediate · 🔴 advanced. Language: EN, or EN + AR for assets with native Arabic versions.

<details open>
<summary><b>Prompts — paid ads</b> (6)</summary>

| Prompt | Use it when | Level | Lang |
|---|---|:---:|:---:|
| [Meta Ads Creative Diagnosis](prompts/paid-ads/meta-ads-creative-diagnosis.md) | Your Meta ads stopped converting and you need to know why | 🟡 | EN |
| [Ad Angle Matrix](prompts/paid-ads/ad-angle-matrix.md) | You need 12 distinct angles from one product, mapped to awareness levels | 🟡 | EN |
| [Competitor Ads Teardown](prompts/paid-ads/competitor-ads-teardown.md) | You want the strategy behind a competitor's Ad Library | 🟡 | EN |
| [Google Ads Search Terms Audit](prompts/paid-ads/google-ads-search-terms-audit.md) | Search budget is leaking into the wrong queries | 🟡 | EN |
| [Retargeting Ladder Builder](prompts/paid-ads/retargeting-ladder-builder.md) | Retargeting shows everyone the same message | 🟡 | EN |
| [Campaign Postmortem](prompts/paid-ads/campaign-postmortem.md) | A campaign ended and you want the next one to inherit the lessons | 🟡 | EN |

</details>

<details>
<summary><b>Prompts — SEO and GEO</b> (4)</summary>

| Prompt | Use it when | Level | Lang |
|---|---|:---:|:---:|
| [GEO LLM Visibility Audit](prompts/seo/geo-llm-visibility-audit.md) | You want to know if ChatGPT, Claude and Gemini recommend your brand | 🟢 | EN + AR |
| [llms.txt Generator](prompts/seo/llms-txt-generator.md) | Your site needs an `llms.txt` so AI assistants can cite it | 🟢 | EN |
| [AI Citation Optimizer](prompts/seo/ai-citation-optimizer.md) | You want existing content rewritten so LLMs quote it | 🟡 | EN |
| [Entity Schema Builder](prompts/seo/entity-schema-builder.md) | You need a Person and Organization JSON-LD graph | 🔴 | EN |

</details>

<details>
<summary><b>Prompts — email</b> (3)</summary>

| Prompt | Use it when | Level | Lang |
|---|---|:---:|:---:|
| [Abandoned Cart Recovery Sequence](prompts/email/abandoned-cart-recovery-sequence.md) | You run e-commerce (including COD) and carts go cold | 🟢 | EN + AR |
| [Welcome Sequence Builder](prompts/email/welcome-sequence-builder.md) | New subscribers need 5 emails from signup to first purchase | 🟡 | EN + AR |
| [Win-Back and Reactivation Sequence](prompts/email/winback-reactivation-sequence.md) | Part of your list has gone dormant | 🟡 | EN + AR |

</details>

<details>
<summary><b>Prompts — CRO</b> (3)</summary>

| Prompt | Use it when | Level | Lang |
|---|---|:---:|:---:|
| [Review Mining Copy Bank](prompts/cro/review-mining-copy-bank.md) | You want customer reviews turned into reusable copy | 🟢 | EN + AR |
| [Landing Page CRO Teardown](prompts/cro/landing-page-cro-teardown.md) | A page underperforms and you want the leak found before a redesign | 🟡 | EN |
| [Pricing Page Optimizer](prompts/cro/pricing-page-optimizer.md) | Plans, anchors, decoys or the billing toggle need an audit | 🔴 | EN |

</details>

<details>
<summary><b>Prompts — content and social</b> (6)</summary>

| Prompt | Use it when | Level | Lang |
|---|---|:---:|:---:|
| [Content Repurposing Matrix](prompts/content/content-repurposing-matrix.md) | One flagship piece should feed a month of distribution | 🟢 | EN + AR |
| [Lead Magnet Designer](prompts/content/lead-magnet-designer.md) | You need a freebie that pre-sells the paid product | 🟢 | EN |
| [Case Study Writer](prompts/content/case-study-writer.md) | You have results but no case study people believe | 🟢 | EN + AR |
| [YouTube Script Outline](prompts/content/youtube-script-outline.md) | Educational videos lose viewers in the first minutes | 🟡 | EN + AR |
| [Arabic LinkedIn Content Engine](prompts/social/arabic-linkedin-content-engine.md) | One insight should become a week of Arabic (عامية) posts | 🟡 | EN + AR |
| [UGC Brief Generator](prompts/social/ugc-brief-generator.md) | Creators keep sending footage you can't use | 🟡 | EN + AR |

</details>

<details>
<summary><b>Prompts — growth and offers</b> (3)</summary>

| Prompt | Use it when | Level | Lang |
|---|---|:---:|:---:|
| [Growth Experiment Designer](prompts/growth/growth-experiment-designer.md) | "Let's try stuff" needs to become a ranked testing backlog | 🟡 | EN |
| [Offer Stack Builder](prompts/growth/offer-stack-builder.md) | A good product isn't yet an offer people want | 🟡 | EN |
| [Referral Program Designer](prompts/growth/referral-program-designer.md) | You want referral loops tied to real customer moments | 🔴 | EN |

</details>

<details>
<summary><b>Skills, agents and GPTs</b> (13 original)</summary>

| Asset | What it does | Lang |
|---|---|:---:|
| ⭐ [MENA Ads Command Center](skills/mena-ads/README.md) | Complete paid-ads skill for the Arab world: audits, media plans, creative, tracking, COD ROAS | EN + AR |
| ⭐ [Experiment Coach](skills/experiment-coach/README.md) | Validates ideas before launch and runs experiments after it: interviews, smoke tests, pre-sales, sample sizes, A/B readouts, experiment log | EN + AR |
| [Funnel Decomposition Analyst](skills/funnel-decomposition/SKILL.md) | Quantified "why did sales drop?" diagnosis from raw numbers | EN |
| [Benchmark Analyst](skills/benchmark-analyst/SKILL.md) | Answers "is this number good?" with matched, sourced benchmarks | EN |
| [COD Operations Analyst](skills/cod-operations-analyst/SKILL.md) | Real revenue, return-to-origin cost and break-even delivery rate for COD stores | EN |
| [Arabic Copy Localizer](skills/arabic-copy-localizer/SKILL.md) | English marketing copy → native عامية with code-switching rules | EN + AR |
| [Conversion Copywriter](skills/conversion-copywriter/SKILL.md) | Direct-response copy in 5 modes: write, rewrite, audit, hook, teach | EN, AR-aware |
| [Performance Media Buyer](skills/performance-media-buyer/SKILL.md) | Paid media in 6 modes: plan, build, optimize, diagnose, audit, report | EN |
| [Growth Strategist Agent](agents/growth-strategist-agent.md) | System prompt for a senior growth advisor | EN |
| [CRO Teardown Agent](agents/cro-teardown-agent.md) | System prompt for a conversion-audit specialist | EN |
| [Growth Strategist GPT](gpts/growth-strategist-gpt.md) | Ready-to-paste Custom GPT configuration for ChatGPT | EN |
| [MENA Ads GPT](gpts/mena-ads-gpt.md) | MENA Ads Command Center as a ChatGPT Project or Gemini Gem | EN + AR |
| [Experiment Coach GPT](gpts/experiment-coach-gpt.md) | Experiment Coach as a ChatGPT Project or Gemini Gem | EN + AR |

Plus **11 community skills** (MIT) for A/B testing, churn, onboarding, positioning, ICP research, battlecards and more → [skills/community](skills/community/README.md).

</details>

<details>
<summary><b>Benchmarks</b> (7)</summary>

Every number is cited to a named study with year and URL, including MENA-specific data where it exists.

| Benchmark | Covers |
|---|---|
| [Paid Ads](benchmarks/paid-ads-benchmarks.md) | Meta, Google and TikTok CTR, CPC, CPM and ROAS by industry |
| [CRO and E-commerce](benchmarks/cro-ecommerce-benchmarks.md) | Conversion by funnel stage, AOV, COD markets |
| [Email, SMS and WhatsApp](benchmarks/email-whatsapp-benchmarks.md) | Campaigns, flows, cart recovery, COD markets |
| [SEO and GEO](benchmarks/seo-geo-benchmarks.md) | CTR by position, AI Overview impact, zero-click, LLM citations |
| [Social Media](benchmarks/social-media-benchmarks.md) | Engagement by platform, LinkedIn formats, MENA usage |
| [Content Marketing](benchmarks/content-marketing-benchmarks.md) | Blogs, newsletters, influencers, podcasts, webinars |
| [SaaS and Growth](benchmarks/growth-saas-benchmarks.md) | Trial conversion, activation, churn, NRR, unit economics |

</details>

<details>
<summary><b>Playbooks, frameworks and worked examples</b> (9)</summary>

| Asset | Type | Use it when |
|---|---|---|
| [Pre-Launch Validation](playbooks/pre-launch-validation-playbook.md) | Playbook | You want real feedback (sign-ups, then money) before building or launching |
| [Lifetime Deal Launch](playbooks/lifetime-deal-launch-playbook.md) | Playbook | Launching a digital product or SaaS at a founding price |
| [Shopify Direct-Checkout Offer](playbooks/shopify-direct-checkout-offer-playbook.md) | Playbook | Building landing pages that skip the cart |
| [COD Profit Funnel](frameworks/cod-profit-funnel.md) | Framework | ROAS looks fine but cash-on-delivery profit doesn't |
| [Bilingual Content System](frameworks/bilingual-content-system.md) | Framework | Running EN + AR marketing without doing everything twice |
| [COD Store ROAS Collapse](worked-examples/cod-store-roas-collapse-turnaround.md) | Worked example | Learning to diagnose a collapsing ad account step by step |
| [SaaS Trial at 2%](worked-examples/saas-trial-conversion-turnaround.md) | Worked example | Seeing why activation comes before persuasion |
| [Monetizing an 8K Newsletter](worked-examples/newsletter-monetization-launch.md) | Worked example | Comparing paid tiers, sponsorships and products with real math |
| [Validating Before Launch](worked-examples/pre-launch-validation-walkthrough.md) | Worked example | Seeing the validation ladder run on one idea, including two "in between" results |

Worked examples are clearly labeled fictional scenarios built on the benchmark data.

</details>

<details>
<summary><b>Swipe files, MCP and automation</b> (6)</summary>

| Asset | What it is | Lang |
|---|---|:---:|
| [Bilingual Hook Bank](swipe-files/hooks/bilingual-hook-bank.md) | 30 ad and content hooks | EN + AR |
| [Bilingual Subject Line Bank](swipe-files/subject-lines/bilingual-subject-line-bank.md) | 24 email subject-line formulas | EN + AR |
| [Arabic CTA Bank](swipe-files/ctas/arabic-cta-bank.md) | 20 button and closing lines for MENA | EN + AR |
| [COD WhatsApp Script Bank](swipe-files/whatsapp/cod-whatsapp-script-bank.md) | Order confirmation, recovery and upsell messages | EN + AR |
| [Shopify MCP Growth Audits](mcps/shopify-mcp-growth-audits.md) | 5 store-audit recipes for Shopify connected to Claude via MCP | EN |
| [Repo-to-Content Flywheel](workflows/n8n/repo-to-content-flywheel.md) | n8n node map that turns commits into post and email drafts (spec — JSON export not yet published) | EN |

</details>

<details>
<summary><b>Community resources</b> (2)</summary>

| Resource | What it is | Source |
|---|---|---|
| [Awesome AI Marketing](resources/awesome-ai-marketing.md) | Directory of AI marketing tools with when-to-use context | [jmedia65/awesome-ai-marketing](https://github.com/jmedia65/awesome-ai-marketing) (MIT) |
| [Marketing prompts from prompts.chat](resources/marketing-prompts-from-prompts-chat.md) | 38 marketing prompts filtered from the community collection | [f/prompts.chat](https://github.com/f/prompts.chat) (CC0) |

</details>

## Repository map

```
growth-marketing-os/
├── QUICKSTART.md        first result in about five minutes (AR + EN)
├── context/             growth-context.md template + examples (COD store, SaaS, agency)
├── skills/              Claude / agent skills (SKILL.md) — community/ holds curated MIT skills
├── paths/               3 end-to-end paths: sales-drop · voc-to-ad-and-page · weekly-growth-meeting
├── tools/               static interactive tools (open index.html, works offline)
├── failed-experiments/  bank of failed growth experiments + case template + browser index
├── workflows/           n8n / Make blueprints — n8n/agency-report/ is an importable workflow
├── prompts/             paid-ads · seo · email · cro · content · social · growth
├── agents/              full system prompts for marketing agents
├── gpts/                Custom GPT, ChatGPT Project and Gemini Gem configs
├── benchmarks/          sourced market benchmarks
├── playbooks/           step-by-step launches and funnels
├── frameworks/          growth models and mental models
├── swipe-files/         hooks, subject lines, CTAs, WhatsApp scripts (EN + AR)
├── worked-examples/     labeled teaching scenarios
├── mcps/                MCP recipes for marketers
├── case-studies/        real results (template ready, first entries pending)
├── resources/           vendored community resources
├── templates/           asset, case-study and experiment-log templates
├── tests/               Python (unittest) and JS (node:test) tests
├── scripts/             run_tests.sh, validate_repo.py, check_links.py
├── docs/                AUTHORING.md: the contract every new skill, path and tool follows
├── launch/              v2 release notes, launch posts, demo video script
└── llms.txt             machine-readable summary for AI assistants
```

## How every asset is built

- **One format.** Original assets follow the [asset template](templates/ASSET_TEMPLATE.md) and open with YAML frontmatter (`title`, `category`, `type`, `level`, `works_with`, `language`, `last_verified`). The frontmatter is machine-readable, so you can parse the repo into your own tools. The v2 skills, paths and tools follow the [authoring contract](docs/AUTHORING.md).
- **A "When I use it" section.** Each original asset says what situation it came from and when to reach for it.
- **Sourced numbers only.** Benchmarks cite a named study, year and link. Worked examples and demo data are labeled fictional. Skills mark anything without a source `[needs data]` or `[assumption]`.
- **Native Arabic, not translation.** Bilingual assets are written in Egyptian/MSA Arabic, with marketing terms kept in English rather than transliterated.
- **Clear origin.** Anything not written here lives in [`skills/community/`](skills/community/) or [`resources/`](resources/) with its source and license preserved.
- **Maths is tested.** The calculations in skill scripts and in the tools have tests. Run every check with `bash scripts/run_tests.sh`: repo validation, Python and JS tests, script self-tests and the link check.
- **Links are checked.** A [CI job](.github/workflows/link-check.yml) fails any pull request with a broken relative link.

## What's still missing

Being honest about gaps is part of the format:

- **A first real failed experiment** — the [failed experiments bank](failed-experiments/README.md) has one educational case (fictional, labeled). The first real case needs the owner's own numbers and permission to publish them.
- **Claude.ai upload files for the new skills** — the zip packaging (`install.sh --zip`) only exists for `experiment-coach` and `mena-ads`.
- **No live API connectors** — skills and tools work on files you export yourself (CSV, screenshots, text), not on connected ad accounts or stores.
- **Tools are not on GitHub Pages yet** — open `tools/index.html` from your clone.
- **Case studies** — the [template](templates/CASE_STUDY_TEMPLATE.md) is ready; the first anonymized case studies haven't been published yet. Until then, see the [worked examples](worked-examples/).
- **Importable workflow JSON** — one workflow ships as JSON ([agency report](workflows/n8n/agency-report/README.md)); the other [workflows](workflows/) are node maps until a flow has run live.

Want something specific? [Request an asset](https://github.com/growthack88/growth-marketing-os/issues/new?template=asset-request.md) or [report something outdated](https://github.com/growthack88/growth-marketing-os/issues/new?template=broken-or-outdated.md).

## Contributing

PRs are welcome, and the bar is high: every asset must follow the [master template](templates/ASSET_TEMPLATE.md) and include a real usage scenario. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md) first.

## License and attribution

Original work is [MIT licensed](LICENSE) — free for client work, courses and agencies. Attribution to *Growth Marketing OS by Mahmoud Omar (mahmoudomar.com)* is appreciated; see [CITATION.cff](CITATION.cff).
Community skills and resources keep their original MIT or CC0 licenses, preserved next to each file.

## About the author

**Mahmoud Omar** — Growth Cofounder and Fractional Head of Growth for companies in Egypt, the GCC and MENA. Founder of Read to Lead.

[mahmoudomar.com](https://mahmoudomar.com) · [YouTube — Growth Hack Academy](https://www.youtube.com/@GrowthHackAcademy?sub_confirmation=1) · [Building Growth Machine (ماكينة النمو)](https://buildinggrowthmachine.com) · [Growth OS — 17 growth tools](https://growthduckup.com) · [StartupKit Pro](https://startupkit.pro) · [DuckDoro](https://duckdoro.com)

If this repo saves you time, a ⭐ helps other marketers find it.

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
