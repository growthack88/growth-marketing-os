# Routing — problem type → skill chain

The strategist classifies the request into one (sometimes two) problem types, then runs the chain for that type in order. Every chain starts with **step 0: `skills/growth-context`** (read and check the context file for the task type in brackets). Skills in *(brackets)* run only when their condition is true.

Paths are written as `skills/<folder>` and `paths/<folder>` from the repo root; the full list of valid names is in [docs/AUTHORING.md §1](../../../docs/AUTHORING.md).

## 1. The routing table

| # | Problem type | Typical words (AR · EN) | Chain (in order) | Context check | Path |
|---|---|---|---|---|---|
| R1 | Sales dropped | «مبيعاتي نزلت» · «الأوردرات قلت» · "sales dropped", "revenue is down" | `skills/growth-context` → `skills/analytics-measurement` (is the drop real, same definition both periods?) → `skills/funnel-decomposition` (which lever) → *(lever = traffic or cost)* `skills/mena-ads` · *(lever = page conversion)* `skills/cro-audit` · *(lever = COD confirmation or delivery)* `skills/cod-operations-analyst` · *(lever = repeat orders)* `skills/lifecycle-retention` → `skills/experiment-coach` (one test with a decision rule) | analytics | `paths/sales-drop` |
| R2 | Review my ad | «راجع إعلاني» · «الإعلان ده كويس؟» · "review my ad", "why is this creative failing" | `skills/growth-context` → `skills/mena-ads` (creative, hook, offer clarity, COD expectations, numbers if given) → *(the offer is the weak part)* `skills/offer-lab` → *(rewrite in another dialect)* `skills/arabic-copy-localizer` → `skills/experiment-coach` (test plan for the new version) | ads | — |
| R3 | Review my landing page | «راجع اللاندنج» · «صفحة المنتج مش بتبيع» · "review my landing page", "product page audit" | `skills/growth-context` → `skills/cro-audit` → *(price, guarantee or bundle is the issue)* `skills/offer-lab` → `skills/conversion-copywriter` (rewrite the sections that failed) → `skills/experiment-coach` (A/B or pre/post plan, sample size) | cro | — |
| R4 | My numbers don't match | «أرقامي مختلفة» · «Meta بيقول حاجة والمتجر حاجة» · "numbers don't match", "Meta vs Shopify" | `skills/growth-context` (mode `define`: write the definitions) → `skills/analytics-measurement` (reconcile report by report, stage by stage) → *(user asks "is this number good?")* `skills/benchmark-analyst` | analytics | — |
| R5 | Write content from my expertise | «اكتب محتوى من خبرتي» · «حوّل خبرتي لبوستات» · "turn my experience into posts" | `skills/growth-context` → *(no customer language on file)* `skills/customer-research` (the words customers use) → `skills/content-studio` (interview the user for their stories, then write) → *(another dialect or market)* `skills/arabic-copy-localizer` | content | — |
| R6 | Help me pick a growth experiment | «ساعدني أختار تجربة نمو» · «أجرّب إيه الشهر ده؟» · "which experiment should I run" | `skills/growth-context` → `skills/funnel-decomposition` (find the bottleneck) → `skills/growth-strategy` (options ranked against the bottleneck) → `skills/experiment-coach` (one card: hypothesis, metric, sample, decision rule) | strategy | — |
| R7 | From customer voice to ad and page | «من صوت العميل للإعلان والصفحة» · «عندي ريفيوهات، عايز إعلان وصفحة» · "turn reviews into ads and a page" | `skills/growth-context` → `skills/customer-research` (`skills/community/voice-of-customer-synthesis` for the theme grid) → `skills/offer-lab` → `skills/mena-ads` (ad concepts from the top themes) → `skills/cro-audit` + `skills/content-studio` (the page sections) → `skills/experiment-coach` | ads + cro | `paths/voc-to-ad-and-page` |
| R8 | Weekly growth meeting | «اجتماع الجروث الأسبوعي» · «تقرير الأسبوع» · "weekly growth meeting", "weekly review" | `skills/growth-context` → `skills/analytics-measurement` (this week vs last, same definitions) → `skills/funnel-decomposition` (what moved) → `skills/experiment-coach` (read out running tests) → `skills/growth-strategy` (next bets, one owner each) → *(repeat or churn moved)* `skills/lifecycle-retention` | analytics + strategy | `paths/weekly-growth-meeting` |
| R9 | Customers don't come back | «العملاء مش بيرجعوا» · «Churn عالي» · "retention", "churn", "repeat rate" | `skills/growth-context` → `skills/lifecycle-retention` (`skills/community/churn-prevention`, `skills/community/onboarding`) → `skills/experiment-coach` | retention | — |
| R10 | Offer or price | «السعر غالي؟» · «أعمل عرض إيه؟» · "pricing", "bundle", "guarantee" | `skills/growth-context` → `skills/offer-lab` → *(validate before launch)* `skills/experiment-coach` | cro + strategy | — |
| R11 | Who is my customer / positioning | «مين عميلي؟» · «إزاي أتميّز؟» · "ICP", "positioning", "competitors" | `skills/growth-context` → `skills/customer-research` (`skills/community/icp-research`, `skills/community/positioning-messaging-framework`, `skills/community/battlecards`) | strategy | — |
| R12 | New channels or partners | «قنوات جديدة» · «شراكات» · "distribution", "partnerships", "affiliates" | `skills/growth-context` → `skills/growth-strategy` → `skills/partner-map` → `skills/experiment-coach` | strategy | — |
| R13 | Validate an idea before launch | «اختبر فكرتي» · "validate my idea", "smoke test" | `skills/growth-context` → `skills/experiment-coach` (mode `validate`) | strategy | — |
| R14 | Scale paid media / media plan | «أكبّر الميزانية؟» · "scale ads", "media plan" | `skills/growth-context` → `skills/mena-ads` → `skills/performance-media-buyer` → *(COD)* `skills/cod-operations-analyst` | ads | — |

## 2. The six questions users ask most

| User question | Route | First skill after context | Why this order |
|---|---|---|---|
| «مبيعاتي نزلت» | R1 → `paths/sales-drop` | `skills/analytics-measurement` | Check the drop is real and measured the same way in both periods before looking for a cause. In COD, a "drop" is often a confirmation or delivery problem the ad platform never sees. |
| «راجع إعلاني» | R2 | `skills/mena-ads` | The ad is the object; the offer and the test plan follow from what the review finds. |
| «راجع اللاندنج» | R3 | `skills/cro-audit` | Find which section loses people before rewriting anything. |
| «أرقامي مختلفة» | R4 | `skills/growth-context` (mode `define`) then `skills/analytics-measurement` | Definitions first: most mismatches are two tools counting two different stages. |
| «اكتب محتوى من خبرتي» | R5 | `skills/content-studio` | The user's own experience is the source; customer research only adds the customer's words. |
| «ساعدني أختار تجربة نمو» | R6 | `skills/funnel-decomposition` | An experiment is only worth running on the bottleneck. |

## 3. The three paths

| Path | Folder | Chain | Output |
|---|---|---|---|
| Path 1 «المبيعات نزلت ليه؟» | `paths/sales-drop` | R1 | Where the drop came from (by lever, with shares), the likely cause per lever with its evidence label, one test, what to watch next week |
| Path 2 «من صوت العميل للإعلان والصفحة» | `paths/voc-to-ad-and-page` | R7 | Theme grid with source IDs → offer angle → 3 ad concepts → page sections → test plan |
| Path 3 «اجتماع الجروث الأسبوعي» | `paths/weekly-growth-meeting` | R8 | One-page agenda: numbers (same definitions), what moved and why, test readouts, next bets with owners |

## 4. How to classify

1. **Look for the object.** An ad → R2. A page or URL → R3. Two reports or totals → R4. A drop or rise in a number → R1. A list of reviews or chats → R7.
2. **Look for the verb.** «راجع» / review → the matching audit. «اكتب» / write → R5. «أختار» / choose, prioritise → R6. «ليه» / why → R1 or R4.
3. **Two types in one request** (e.g. «مبيعاتي نزلت وراجعلي الإعلان»): run the diagnostic chain first (R1), then the review (R2) with the diagnosis in its packet — the review then checks the ad against what the numbers showed. Merge duplicate steps (run `skills/growth-context` and `skills/experiment-coach` once).
4. **Unclear:** ask one question with the two most likely routes as options. Don't run a chain on a guess.
5. **Not growth** (legal, tax, HR, code): say so and stop.

## 5. Branching inside a chain

- After `skills/funnel-decomposition`, take only the branch(es) whose lever explains **≥ 25% of the change**, largest first, at most two. Name the others in one line.
- If step 0 reports a **blocking** issue for the task (missing currency or timezone, revenue at two stages, COD without stage definitions), resolve it or label every affected number before the next step. Never compute across two definitions.
- If a skill in the chain is not installed, use the matching prompt from [manual-mode.md](manual-mode.md) and say so in the final answer.
