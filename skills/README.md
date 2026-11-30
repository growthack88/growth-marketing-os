# Claude & Agent Skills — Growth Marketing OS by Mahmoud Omar

Original, battle-tested assets. Every file follows the [master template](../templates/ASSET_TEMPLATE.md) and includes a real proof scenario.

## v2: seven plugins

New in v2. Every skill reads the shared [growth-context.md](../context/growth-context.template.md) first, marks anything without a source `[needs data]`, and replies in Egyptian Arabic, White Arabic or English. Install them as plugins: see [the seven plugins](../README.md#the-seven-plugins) and [QUICKSTART.md](../QUICKSTART.md).

| Skill | Plugin | What it does | Language |
|---|---|---|---|
| ⭐ [Growth Strategist](growth-strategist/SKILL.md) | `growth-strategist` | Entry point: reads your question, picks the skills and their order, passes results along, returns one answer with evidence, confidence limits and the next step. [Manual mode](growth-strategist/references/manual-mode.md) for ChatGPT / Gemini | EN + AR |
| [Growth Context](growth-context/SKILL.md) | every plugin | Creates and validates `growth-context.md`: product, market, ICP, offer, goal, channels, voice, data sources and metric definitions (placed vs confirmed vs delivered for COD) | EN + AR |
| [Customer Research](customer-research/SKILL.md) | `customer-research` | Voice of customer from reviews, comments, WhatsApp and interviews; every conclusion tied to its quote ID; motives, objections, segments, competitors; `voc_tag.py` first-pass tagger | EN + AR (Egyptian, Gulf) |
| [Content Studio](content-studio/SKILL.md) | `content-studio` | Notes and transcripts → LinkedIn, newsletter, video script, SEO page in the founder's voice; `claim_check.py` flags any number, quote or story not in the sources | EN + AR (Egyptian, White) |
| [CRO Audit](cro-audit/SKILL.md) | `cro-offers` | Landing, product and checkout audits from screenshots, ad-to-page match, findings labelled UI observation or data-supported, each turned into a testable change | EN + AR |
| [Offer Lab](offer-lab/SKILL.md) | `cro-offers` | Discount vs free shipping vs bundle vs prepaid on margin per 100 visits, COD-aware, with break-even CVR and AOV | EN + AR |
| [Analytics & Measurement](analytics-measurement/SKILL.md) | `analytics-measurement` | Measurement QA before analysis: duplicate purchases, currency and timezone, platform vs store vs GA4 reconciliation, LMDI decomposition, cohorts, weekly report | EN + AR |
| [Lifecycle & Retention](lifecycle-retention/SKILL.md) | `lifecycle-retention` | Activation event, time to second purchase, time to first value, email / WhatsApp / push by stage, win-back with a holdout | EN + AR |
| [Growth Strategy](growth-strategy/SKILL.md) | `growth-strategy` | The one constraint, channel economics (CAC, payback, LTV:CAC), ranked experiment backlog, one next experiment handed to Experiment Coach | EN + AR |
| [Partner Map](partner-map/SKILL.md) | `growth-strategy` | «مين عنده عميلي بالفعل؟» Three partner types, the offer, a first message and the smallest pilot with a decision rule | EN + AR |
| [MENA Ads](mena-ads/README.md) (extended) | `mena-ads` | v2 adds `decide` (scale / hold / investigate / stop per campaign from a CSV) and `reconcile` (platform purchases vs store orders). v1 commands unchanged | EN + AR |

## v1 skills

| Skill | What it does | Language |
|---|---|---|
| ⭐ [MENA Ads Command Center](mena-ads/README.md) | Complete paid-ads OS for the Arab world: 0-100 scored audits, media plans, scale/kill calls, creative + Arabic copy by dialect, tracking, COD real ROAS, Snapchat/CTWA, Ramadan planning — Meta, Google, TikTok, Snapchat, LinkedIn, X. Installs in Claude Code as a plugin; works in ChatGPT/Gemini via the [GPT config](../gpts/mena-ads-gpt.md) | EN + AR |
| [Funnel Decomposition Analyst](funnel-decomposition/SKILL.md) | Quantified "why did sales drop?" diagnosis from raw numbers | EN |
| [Arabic Copy Localizer](arabic-copy-localizer/SKILL.md) | EN marketing copy → native عامية with code-switching rules | EN + AR |
| [Benchmark Analyst](benchmark-analyst/SKILL.md) | "Is this number good?" answered with panel-matched, sourced benchmarks | EN |
| [COD Operations Analyst](cod-operations-analyst/SKILL.md) | Real revenue, RTO tax & break-even delivery rate for COD stores | EN |
| [Conversion Copywriter](conversion-copywriter/SKILL.md) | Direct-response copy in 5 modes: write, rewrite, audit, hook, teach — framework-chosen, objection-aware | EN + AR aware |
| ⭐ [Experiment Coach](experiment-coach/README.md) | Validate ideas before launch and run growth experiments after it: interviews, smoke tests, fake doors, pre-sales, pass lines from your economics, sample sizes, A/B readouts, experiment log. Works with GrowthLab exports | EN + AR |
| [Performance Media Buyer](performance-media-buyer/SKILL.md) | Paid media in 6 modes: plan, build, optimize, diagnose, audit, report — across Meta/Google/TikTok/LinkedIn | EN |

## 🌍 Community skills — now included in this repo

Eleven MIT-licensed community skills are curated INTO [`community/`](community/) with full attribution:

- **Growth and product:** [Marketing Psychology](community/marketing-psychology/SKILL.md) · [A/B Testing](community/ab-testing/SKILL.md) · [Programmatic SEO](community/programmatic-seo/SKILL.md) · [Churn Prevention](community/churn-prevention/SKILL.md) · [Onboarding](community/onboarding/SKILL.md) — from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills)
- **Product marketing and GTM:** [Positioning & Messaging](community/positioning-messaging-framework/SKILL.md) · [Launch Tier Framework](community/launch-tier-framework/SKILL.md) · [Voice of Customer Synthesis](community/voice-of-customer-synthesis/SKILL.md) — from [adam-lagerhausen/b2b-marketing-skills](https://github.com/adam-lagerhausen/b2b-marketing-skills)
- **Sales enablement and research:** [Battlecards](community/battlecards/SKILL.md) · [ICP Research](community/icp-research/SKILL.md) · [Win-Loss Analysis](community/win-loss/SKILL.md) — from [matteotitta/genesys-skills](https://github.com/matteotitta/genesys-skills)

See [community/README.md](community/README.md) for attribution and licensing details.

More open-source collections we rate (licenses verified) — different focus, compose well with this repo:

| Repo | What it's strong at | License |
|---|---|---|
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | The ecosystem standard — 44 knowledge-skills across copywriting, SEO, CRO, ads, email, pricing | MIT |
| [CosmoBlk/email-marketing-bible](https://github.com/CosmoBlk/email-marketing-bible) | One deep email mega-skill: flows, deliverability, industry playbooks — built by an ESP founder | MIT |
| [thatrebeccarae/claude-marketing](https://github.com/thatrebeccarae/claude-marketing) | Practitioner audit checklists with numeric scoring: Klaviyo, Google/Meta Ads, Shopify, GA4 | MIT |
| [ericosiu/ai-marketing-skills](https://github.com/ericosiu/ai-marketing-skills) | Code-backed "ops" systems: autonomous experiments, SEO/content ops, outbound | MIT |
| [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) | Deep single-purpose GEO/AI-search optimization skill | MIT |
| [OpenClaudia/openclaudia-skills](https://github.com/OpenClaudia/openclaudia-skills) | Execution skills wired into live APIs — publishes and sends, not just advises | MIT |

**Directories for discovering more:** [jmedia65/awesome-ai-marketing](https://github.com/jmedia65/awesome-ai-marketing) (MIT — AI marketing tools & prompt resources with honest when-to-use context) · [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) (MIT — 1,000+ agent skills indexed across domains).

**What THIS repo's skills add that those don't:** the MENA/COD layer (delivery-rate economics, عامية register, WhatsApp commerce), sourced-benchmark discipline, and the bilingual voice — install both and they compose.

Maintained by [Mahmoud Omar](https://mahmoudomar.com) · [Growth Hack Academy on YouTube](https://www.youtube.com/@GrowthHackAcademy?sub_confirmation=1)

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
