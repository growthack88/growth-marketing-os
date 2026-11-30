<div dir="rtl">

<div align="center">

<img src="_brand/social-preview.png" alt="Growth Marketing OS: مرجع مفتوح المصدر للنمو والتسويق من محمود عمر، فيه Claude Plugins وSkills وأدوات تفاعلية وأدلة عملية بالعربي والإنجليزي" width="100%">

# Growth Marketing OS

**مرجع عملي مفتوح المصدر للنمو والتسويق، لمؤسسي الشركات والمسوقين وأصحاب المتاجر وفرق الوكالات، بالعربي والإنجليزي.**
تدخل بسؤال تجاري وبياناتك، وتطلع بتحليل أو مادة جاهزة أو قرار تقدر تختبره، وتعرف هتقيس النتيجة إزاي.

[البداية السريعة](QUICKSTART.md) · [اسأل سؤالك](#اسأل-سؤالك) · [سبع Plugins](#سبع-plugins) · [ثلاث مسارات](#ثلاث-مسارات-كاملة) · [الأدوات](#الأدوات-التفاعلية) · [كتالوج الأصول](#كتالوج-الأصول) · [رخصة MIT](LICENSE) · [English](README.md)

</div>

---

## المحتويات

- [اسأل سؤالك](#اسأل-سؤالك)
- [البداية السريعة](#البداية-السريعة)
- [سبع Plugins](#سبع-plugins)
- [ثلاث مسارات كاملة](#ثلاث-مسارات-كاملة)
- [الأدوات التفاعلية](#الأدوات-التفاعلية)
- [السياق المشترك وGrowth Strategist](#السياق-المشترك-وgrowth-strategist)
- [ماذا ستجد هنا](#ماذا-ستجد-هنا)
- [ابدأ من هنا](#ابدأ-من-هنا)
- [مركز قيادة الإعلانات](#مركز-قيادة-الإعلانات)
- [مدرب التجارب](#مدرب-التجارب)
- [كتالوج الأصول](#كتالوج-الأصول) (للمستخدم المتقدم)
- [خريطة الريبو](#خريطة-الريبو)
- [كيف يبنى كل أصل](#كيف-يبنى-كل-أصل)
- [ما الذي لم يكتمل بعد](#ما-الذي-لم-يكتمل-بعد)
- [المساهمة](#المساهمة)
- [الترخيص والإسناد](#الترخيص-والإسناد)
- [عن المؤلف](#عن-المؤلف)

## اسأل سؤالك

ابدأ من السؤال اللي عندك فعلًا. كل سطر بيشتغل مع Growth Strategist (هو اللي بيختار الطريق) أو مع الـ Skill المكتوبة قدامه مباشرة.

| سؤالك | اللي بيشتغل | جرّبه على بيانات تجريبية |
|---|---|---|
| **«مبيعاتي نزلت»** | فحص القياس الأول ← تفكيك التغيّر (الزيارات × التحويل × متوسط الطلب × التسليم) ← أقوى سبب البيانات بتدعمه ← أول فحص أو تجربة | [المسار 1](paths/sales-drop/README.md) · `bash paths/sales-drop/run.sh` |
| **«راجع إعلاني»** | أمر `decide` في [MENA Ads](skills/mena-ads/SKILL.md): كبّر / ثبّت / افحص / وقّف على أساس الأوردرات المُسلَّمة، مع الدليل المطلوب ووصف الـ Creative الجاي | [مثال](skills/mena-ads/examples/) |
| **«راجع صفحة الـ Landing»** | الـ Skill ‏[CRO Audit](skills/cro-audit/SKILL.md): لقطات الموبايل، تطابق الإعلان مع الصفحة، الصفحة والـ Checkout، وكل ملاحظة متصنّفة «ملاحظة من الشكل» أو «مدعومة بالبيانات»، وبتتحوّل لتغيير + مقياس + حماية | [مثال](skills/cro-audit/examples/demo-audit-output.md) |
| **«أرقامي مش راكبة على بعض»** | الـ Skill ‏[Analytics & Measurement](skills/analytics-measurement/SKILL.md): مشتريات متكررة، عملة وتوقيت، مطابقة المنصة مع المتجر مع GA4، والفرق اللي مالوش تفسير بيتقال بوضوح | [أمثلة](skills/analytics-measurement/examples/) |
| **«اكتب محتوى من خبرتي»** | الـ Skill ‏[Content Studio](skills/content-studio/SKILL.md): أفكار من ملاحظاتك أو تفريغ رسالة صوتية، مسودات بصوتك (مصري، عربي أبيض، إنجليزي)، وفاحص ادعاءات بيعلّم على أي رقم أو قصة مش موجودة في مصادرك | [أمثلة](skills/content-studio/examples/) |
| **«ساعدني أختار تجربة نمو»** | ‏[Growth Strategy](skills/growth-strategy/SKILL.md) ← [Experiment Coach](skills/experiment-coach/SKILL.md): عنق الزجاجة، قائمة تجارب مرتّبة، وتجربة واحدة بجمهورها وفرضيتها ومسؤولها وتكلفتها وقاعدة قرارها | [شرح خطوة بخطوة](skills/growth-strategy/examples/demo-walkthrough.md) |

## البداية السريعة

<div dir="ltr">

```text
/plugin marketplace add growthack88/growth-marketing-os
/plugin install growth-os@growth-marketing-os
```

</div>

بعدها انسخ ملف `context/growth-context.template.md` لمشروعك باسم `growth-context.md`، واسأل بكلامك. مش بتستخدم Claude Code؟ بعد ما تعمل Clone للريبو شغّل `bash paths/sales-drop/run.sh`، أو استخدم [الوضع اليدوي (انسخ والصق)](skills/growth-strategist/references/manual-mode.md) في ChatGPT أو Gemini. الخطوات كاملة بالعربي والإنجليزي: **[QUICKSTART.md](QUICKSTART.md)**.

## سبع Plugins

ثبّت كل حاجة مرة واحدة بـ `growth-os`، أو مجال واحد بس بـ `/plugin install <name>@growth-marketing-os`. كل Plugin معاها الـ Skill المشتركة [growth-context](skills/growth-context/SKILL.md).

| المجال | الـ Plugin | الـ Skills | بتديك إيه |
|---|---|---|---|
| أ. أبحاث العميل والسوق | `customer-research` | ‏[customer-research](skills/customer-research/SKILL.md) + 5 Skills من المجتمع | صوت العميل وكل استنتاج مربوط برقم الاقتباس بتاعه، الدوافع، الاعتراضات، البدائل، JTBD، العميل المثالي (ICP)، عروض المنافسين، وافتراضات التسعير |
| ب. استوديو المحتوى | `content-studio` | ‏[content-studio](skills/content-studio/SKILL.md)، [arabic-copy-localizer](skills/arabic-copy-localizer/SKILL.md)، [conversion-copywriter](skills/conversion-copywriter/SKILL.md) | استراتيجية مربوطة بهدف، من ملاحظاتك لـ LinkedIn ونشرة بريدية وScript فيديو وصفحة SEO، ملف صوتك ككاتب، وفحص الادعاءات |
| ج. تحسين التحويل والعروض | `cro-offers` | ‏[cro-audit](skills/cro-audit/SKILL.md)، [offer-lab](skills/offer-lab/SKILL.md)، [funnel-decomposition](skills/funnel-decomposition/SKILL.md) | مراجعة الصفحة والـ Checkout، تطابق الإعلان مع الصفحة، والخصم مقابل الشحن المجاني مقابل الـ Bundle على أساس الهامش لكل 100 زيارة |
| د. الإعلانات المدفوعة والـ Creative | `mena-ads` | ‏[mena-ads](skills/mena-ads/SKILL.md) + Skills الـ COD والكتابة والشراء الإعلاني والأرقام المرجعية | مراجعات، كبّر / ثبّت / افحص / وقّف، تشبّع الإعلان، كلمات البحث، ROAS على الأوردرات المُسلَّمة، CTWA، ونص إعلاني عربي حسب اللهجة |
| هـ. التحليلات والقياس | `analytics-measurement` | ‏[analytics-measurement](skills/analytics-measurement/SKILL.md) | خطة تتبّع، قاموس الأحداث (Events)، مشتريات متكررة، مطابقة الأرقام، نوافذ الإسناد (Attribution)، الشرائح الزمنية (Cohorts)، وتقرير أسبوعي |
| و. دورة حياة العميل والاحتفاظ | `lifecycle-retention` | ‏[lifecycle-retention](skills/lifecycle-retention/SKILL.md) + Skills الـ Churn والـ Onboarding | حدث التفعيل، الوقت لتاني شراء، الوقت لأول قيمة، Email وWhatsApp وPush، واسترجاع العملاء بمجموعة Holdout |
| ز. استراتيجية النمو والتوزيع | `growth-strategy` | ‏[growth-strategy](skills/growth-strategy/SKILL.md)، [partner-map](skills/partner-map/SKILL.md)، [experiment-coach](skills/experiment-coach/SKILL.md) | عنق الزجاجة، اقتصاديات كل قناة، الشركاء والـ White-label، تجارب مرتّبة، وتجربة جاية واحدة واضحة |

ثبّت مجال واحد في خطوة واحدة (Claude Code إصدار 2.1.275 أو أحدث):

<div dir="ltr">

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

</div>

في الإصدارات الأقدم: ضيف الـ Marketplace الأول (`/plugin marketplace add growthack88/growth-marketing-os`)، وبعدين `/plugin install <name>@growth-marketing-os`.

اللي مثبّت عنده نسخة قديمة مش هيتأثر: `mena-ads` و`experiment-coach` لسه بنفس الأسماء ونفس الأوامر.

## ثلاث مسارات كاملة

كل مسار فيه نقطة بداية، وملفات تجريبية، وطريقة واحدة لتشغيله، ونتيجة مرجعية، وروابط للـ Skills اللي بيستخدمها. جرّبه على الملفات التجريبية، وبعدين حط ملفاتك مكانها.

| المسار | بتدخّل | بتطلع |
|---|---|---|
| [«المبيعات نزلت ليه؟»](paths/sales-drop/README.md) | الأوردرات، صرف كل قناة، الزيارات، فترتين | فحص القياس الأول، التغيّر متقسّم على الزيارات والتحويل ومتوسط الطلب والتسليم، أقوى تفسير البيانات بتدعمه، حدوده، وأول فحص |
| [«من صوت العميل للإعلان والصفحة»](paths/voc-to-ad-and-page/README.md) | تقييمات أو مقابلات، الإعلان الحالي، صفحة المنتج | اعتراض بأرقام الاقتباسات ← زاوية بيع ← نص إعلان ← تعديل مطابق في الصفحة ← اختبار محسوب حجمه |
| [«اجتماع الجروث الأسبوعي»](paths/weekly-growth-meeting/README.md) | الهدف، أرقام الأسبوع، سجل التجارب | صفحة واحدة: إيه اللي اتغيّر، اتعلمنا إيه، القرارات، التجربة الجاية ومسؤولها وميعادها، وملف بينقل المفتوح للأسبوع اللي بعده |

## الأدوات التفاعلية

صفحات ثابتة في [`tools/`](tools/index.html): افتحها في المتصفح، من غير تسجيل، ومفيش حاجة بتخرج من جهازك. الأرقام الجاهزة فيها تعليمية.

| الأداة | بتعمل إيه |
|---|---|
| [«لو دي فلوسك؟»](tools/if-it-were-your-money/index.html) | بتشوف حملة، تختار الأرقام الزيادة اللي محتاجها، تقرر تكبّر ولا توقّف ولا تطلب بيانات أكتر، وبعدها يبان التسليم والتكاليف. ابعت الحالة لصاحبك من غير الإجابة وقارنوا قراراتكم |
| [«فاضل كام من الأوردر؟»](tools/order-profit/index.html) | هامش المساهمة في الـ COD بعد الإعلانات، أقصى تكلفة تستحملها لكل أوردر مسجّل، وأثر نسبة التسليم |
| [«خصم ولا شحن مجاني ولا Bundle؟»](tools/offer-compare/index.html) | مقارنة العروض على أساس الهامش لكل 100 زيارة، مع التحويل ومتوسط الطلب اللي عندهم تتعادل، وبعدها تبعتها لـ Experiment Coach |
| [بنك التجارب الفاشلة](failed-experiments/README.md) | تجارب ما نجحتش، فيها الفرضية والتغيير والنتيجة والتفسيرات التانية الممكنة. [ضيف تجربتك](failed-experiments/README.md) |
| [تقرير الوكالة على n8n](workflows/n8n/agency-report/README.md) | تستورد Workflow، تحط ملف الأداء وملف الأوردرات، وتطلع بمسودة تقرير للعميل: إيه اللي اتغيّر، الأسباب المدعومة، المجهول، والقرار المطلوب |

## السياق المشترك وGrowth Strategist

- **ملف [growth-context.md](context/growth-context.template.md):** ملف واحد فيه منتجك وسوقك وعميلك المثالي وعرضك وهدفك وقنواتك وقيودك وصوتك ومصادر بياناتك، ومعناهم عندك لكلمات زي *تحويل* و*إيراد* و*عميل نشط* (وفي الـ COD: الأوردر المسجّل والمؤكد والمُسلَّم). كل Skill بتقراه وبتسأل بس عن الناقص. أمثلة: [متجر COD](context/examples/cod-store.growth-context.md) · [SaaS](context/examples/saas.growth-context.md) · [وكالة](context/examples/agency.growth-context.md).
- **الـ Skill ‏[Growth Strategist](skills/growth-strategist/SKILL.md):** نقطة الدخول. بيقرا سؤالك بالعربي أو الإنجليزي، يختار الـ Skills وترتيبها، يمرّر النتايج من واحدة للتانية، ويرجّعلك إجابة واحدة فيها الدليل وحدود الثقة والخطوة الجاية. وبيقولك بصراحة إيه اللي الأداة اللي بتستخدمها تقدر تشغّله لوحدها، ويديك [Prompts جاهزة للنسخ](skills/growth-strategist/references/manual-mode.md) في الحالات اللي ما تقدرش.

## ماذا ستجد هنا

جنب الـ Plugins والمسارات والأدوات اللي فوق، الريبو فيه أصول تقدر تستخدمها لوحدها، ومعاها موارد من المجتمع مرخّصة ترخيص مفتوح ومضافة بذكر مصادرها كاملة.

| النوع | يناسب |
|---|---|
| ‏[الـ Prompts](prompts/) | مهمة واحدة وإجابة واحدة: انسخ والصق في Claude أو ChatGPT أو Gemini |
| ‏[الـ Skills](skills/) | سير عمل متكرر يشغّله مساعدك الذكي عند الطلب (الأصلية + 11 من المجتمع) |
| ‏[الوكلاء](agents/) و[الـ GPTs](gpts/) | مستشار دائم تجهّزه مرة واحدة كـ System Prompt أو Project أو Custom GPT |
| ‏[الأرقام المرجعية](benchmarks/) | سؤال "هل هذا الرقم جيد؟"، وكل رقم منسوب لدراسة باسمها |
| ‏[ملفات الإلهام (Swipe Files)](swipe-files/) | افتتاحيات وعناوين رسائل وعبارات CTA ورسائل WhatsApp بالعربي والإنجليزي |
| ‏[الأدلة العملية](playbooks/) و[الأطر](frameworks/) | خطوات إطلاق عملية، والنماذج الذهنية اللي وراها |
| ‏[أمثلة تطبيقية](worked-examples/) | شرح كامل لمسار القرار (سيناريوهات افتراضية بأرقام مرجعية حقيقية) |
| ‏[وصفات MCP](mcps/) و[الأتمتة](workflows/) | ربط الذكاء الاصطناعي بمتجرك وبخط إنتاج المحتوى |
| ‏[موارد المجتمع](resources/) | دليل أدوات ومجموعة Prompts منقولة بترخيصها (MIT / CC0) |

## ابدأ من هنا

| لو عايز… | افتح |
|---|---|
| تاخد رأي السوق الحقيقي قبل ما تطلق | [دليل التحقق قبل الإطلاق](playbooks/pre-launch-validation-playbook.md) + [قالب سجل التجارب](templates/EXPERIMENT_LOG_TEMPLATE.md) |
| نتيجة واحدة في 10 دقائق من غير أي إعداد | [مسار المبتدئين](HOW-TO-USE.md#-beginner-path--i-use-chatgptclaude-sometimes-im-not-technical) ← [Meta Ads Creative Diagnosis](prompts/paid-ads/meta-ads-creative-diagnosis.md) |
| تعرف ليه المبيعات نزلت | [Funnel Decomposition Analyst](skills/funnel-decomposition/SKILL.md) |
| تتأكد إن الرقم سيئ فعلًا | [الأرقام المرجعية](benchmarks/) + [Benchmark Analyst](skills/benchmark-analyst/SKILL.md) |
| تراجع أو تكبّر إعلاناتك في العالم العربي | [مركز قيادة الإعلانات](skills/mena-ads/README.md) |
| تشوف هل ChatGPT وClaude وGemini بيرشّحوا البراند بتاعك | [GEO LLM Visibility Audit](prompts/seo/geo-llm-visibility-audit.md) |
| تكتب Copy عربي مش باين إنه مترجم | [Arabic Copy Localizer](skills/arabic-copy-localizer/SKILL.md) + [Bilingual Hook Bank](swipe-files/hooks/bilingual-hook-bank.md) |
| تدير متجر دفع عند الاستلام (COD) بربح حقيقي | [COD Profit Funnel](frameworks/cod-profit-funnel.md) + [COD Operations Analyst](skills/cod-operations-analyst/SKILL.md) |
| تبني أنظمة بدل Prompts متفرقة | [المسار المتوسط](HOW-TO-USE.md#-intermediate-path--i-run-campaignsfunnels-and-use-ai-weekly) |
| تربط الأصول بأدواتك وخط عملك | [المسار المتقدم](HOW-TO-USE.md#-advanced-path--i-build-automations-agents-or-run-a-team) |
| تختبر فكرة أو تدير تجارب بمجرد ما تسأل الـ AI بتاعك | [مدرب التجارب](skills/experiment-coach/README.md) |

> دليل الاستخدام [HOW-TO-USE.md](HOW-TO-USE.md) متاح بالإنجليزية حاليًا.

## مركز قيادة الإعلانات

مركز قيادة الإعلانات (**MENA Ads Command Center**) هو Skill متكامل للإعلانات المدفوعة في العالم العربي. يغطي مراجعة الحسابات بنظام نقاط، وخطط الميديا، وقرارات التكبير والإيقاف، وكتابة إعلانات عربية حسب اللهجة، وحساب العائد الحقيقي على الطلبات المُسلَّمة في متاجر COD، وأدلة Snapchat وClick-to-WhatsApp، والتخطيط لرمضان. يعمل على Meta وGoogle وTikTok وSnapchat وLinkedIn وX.

للتثبيت في Claude Code:

<div dir="ltr">

```
/plugin marketplace add growthack88/growth-marketing-os
/plugin install mena-ads@growth-marketing-os
```

</div>

تستخدم ChatGPT أو Gemini أو Cursor أو Codex؟ ← [دليل التثبيت لكل أداة](skills/mena-ads/README.md#install-pick-your-ai) · [إعداد ChatGPT وGemini](gpts/mena-ads-gpt.md)

## مدرب التجارب

مدرب التجارب (**Experiment Coach**) مسؤول تجارب نمو موجود جوه الشات بتاعك. قوله "عندي فكرة وعايز أتأكد منها قبل ما أبنيها"، وهو يطلّع الافتراض الأخطر، ويكتب سكريبت المقابلات، ويحسب حد النجاح والعينة والميزانية من أرقامك، ويكتب صفحة الاختبار والإعلانات، ويحكم على النتيجة بقاعدة مكتوبة قبل البيانات. وبعد الإطلاق يرتّب التجارب، ويحسب اختبارات A/B ويقرأ نتايجها. بيشتغل كمان مع ملفات محاكاة GrowthLab، ومش بيخترع أرقام مرجعية.

للتثبيت في Claude Code:

<div dir="ltr">

```
/plugin marketplace add growthack88/growth-marketing-os
/plugin install experiment-coach@growth-marketing-os
```

</div>

تستخدم ChatGPT أو Gemini أو أداة تانية؟ ← [دليل التثبيت لكل أداة](skills/experiment-coach/README.md#install-pick-your-ai) · [إعداد ChatGPT وGemini](gpts/experiment-coach-gpt.md)

## كتالوج الأصول

المستوى: 🟢 مبتدئ · 🟡 متوسط · 🔴 متقدم. اللغة: إنجليزي، أو عربي + إنجليزي للأصول التي لها نسخة عربية أصلية (مكتوبة بالعربي، مش مترجمة). أسماء الأصول بالإنجليزية كما هي في الملفات.

<details open>
<summary><b>قوالب Prompts: الإعلانات المدفوعة</b> (6)</summary>

| الـ Prompt | استخدمه لما | المستوى | اللغة |
|---|---|:---:|:---:|
| [Meta Ads Creative Diagnosis](prompts/paid-ads/meta-ads-creative-diagnosis.md) | إعلانات Meta بطّلت تحوّل وعايز تعرف السبب | 🟡 | إنجليزي |
| [Ad Angle Matrix](prompts/paid-ads/ad-angle-matrix.md) | محتاج 12 زاوية مختلفة لمنتج واحد حسب مستوى وعي الجمهور | 🟡 | إنجليزي |
| [Competitor Ads Teardown](prompts/paid-ads/competitor-ads-teardown.md) | عايز تفهم الاستراتيجية ورا مكتبة إعلانات منافس | 🟡 | إنجليزي |
| [Google Ads Search Terms Audit](prompts/paid-ads/google-ads-search-terms-audit.md) | ميزانية البحث بتتسرّب على كلمات غلط | 🟡 | إنجليزي |
| [Retargeting Ladder Builder](prompts/paid-ads/retargeting-ladder-builder.md) | الريتارجتنج بيعرض نفس الرسالة على الكل | 🟡 | إنجليزي |
| [Campaign Postmortem](prompts/paid-ads/campaign-postmortem.md) | حملة خلصت وعايز الحملة الجاية تستفيد من دروسها | 🟡 | إنجليزي |

</details>

<details>
<summary><b>قوالب Prompts: SEO وGEO</b> (4)</summary>

| الـ Prompt | استخدمه لما | المستوى | اللغة |
|---|---|:---:|:---:|
| [GEO LLM Visibility Audit](prompts/seo/geo-llm-visibility-audit.md) | عايز تعرف هل ChatGPT وClaude وGemini بيرشّحوا البراند بتاعك | 🟢 | عربي + إنجليزي |
| [llms.txt Generator](prompts/seo/llms-txt-generator.md) | موقعك محتاج ملف <code>llms.txt</code> عشان مساعدات الذكاء الاصطناعي تستشهد بيه | 🟢 | إنجليزي |
| [AI Citation Optimizer](prompts/seo/ai-citation-optimizer.md) | عايز تعيد كتابة محتوى موجود بحيث النماذج تقتبس منه | 🟡 | إنجليزي |
| [Entity Schema Builder](prompts/seo/entity-schema-builder.md) | محتاج JSON-LD للشخص والمؤسسة | 🔴 | إنجليزي |

</details>

<details>
<summary><b>قوالب Prompts: الإيميل</b> (3)</summary>

| الـ Prompt | استخدمه لما | المستوى | اللغة |
|---|---|:---:|:---:|
| [Abandoned Cart Recovery Sequence](prompts/email/abandoned-cart-recovery-sequence.md) | عندك متجر (حتى لو COD) والسلات بتتساب | 🟢 | عربي + إنجليزي |
| [Welcome Sequence Builder](prompts/email/welcome-sequence-builder.md) | المشتركين الجداد محتاجين 5 إيميلات من التسجيل لأول شراء | 🟡 | عربي + إنجليزي |
| [Win-Back and Reactivation Sequence](prompts/email/winback-reactivation-sequence.md) | جزء من قائمتك بقى خامل | 🟡 | عربي + إنجليزي |

</details>

<details>
<summary><b>قوالب Prompts: تحسين معدل التحويل (CRO)</b> (3)</summary>

| الـ Prompt | استخدمه لما | المستوى | اللغة |
|---|---|:---:|:---:|
| [Review Mining Copy Bank](prompts/cro/review-mining-copy-bank.md) | عايز تحوّل تقييمات العملاء لـ Copy تقدر تستخدمه | 🟢 | عربي + إنجليزي |
| [Landing Page CRO Teardown](prompts/cro/landing-page-cro-teardown.md) | صفحة أداؤها ضعيف وعايز تلاقي التسريب قبل ما تعيد تصميمها | 🟡 | إنجليزي |
| [Pricing Page Optimizer](prompts/cro/pricing-page-optimizer.md) | الباقات أو الأسعار المرجعية أو زر الفوترة محتاجين مراجعة | 🔴 | إنجليزي |

</details>

<details>
<summary><b>قوالب Prompts: المحتوى والسوشيال</b> (6)</summary>

| الـ Prompt | استخدمه لما | المستوى | اللغة |
|---|---|:---:|:---:|
| [Content Repurposing Matrix](prompts/content/content-repurposing-matrix.md) | قطعة محتوى رئيسية واحدة لازم تغذي شهر توزيع | 🟢 | عربي + إنجليزي |
| [Lead Magnet Designer](prompts/content/lead-magnet-designer.md) | محتاج هدية مجانية تمهّد لبيع المنتج المدفوع | 🟢 | إنجليزي |
| [Case Study Writer](prompts/content/case-study-writer.md) | عندك نتايج بس مفيش دراسة حالة الناس تصدقها | 🟢 | عربي + إنجليزي |
| [YouTube Script Outline](prompts/content/youtube-script-outline.md) | الفيديوهات التعليمية بتخسر المشاهدين في أول دقايق | 🟡 | عربي + إنجليزي |
| [Arabic LinkedIn Content Engine](prompts/social/arabic-linkedin-content-engine.md) | فكرة واحدة لازم تبقى أسبوع بوستات بالعامية | 🟡 | عربي + إنجليزي |
| [UGC Brief Generator](prompts/social/ugc-brief-generator.md) | صنّاع المحتوى بيبعتوا تصوير مش صالح للاستخدام | 🟡 | عربي + إنجليزي |

</details>

<details>
<summary><b>قوالب Prompts: النمو والعروض</b> (3)</summary>

| الـ Prompt | استخدمه لما | المستوى | اللغة |
|---|---|:---:|:---:|
| [Growth Experiment Designer](prompts/growth/growth-experiment-designer.md) | "خلّينا نجرب حاجات" لازم تتحول لقائمة تجارب مرتبة بالأولوية | 🟡 | إنجليزي |
| [Offer Stack Builder](prompts/growth/offer-stack-builder.md) | منتجك كويس بس لسه مش عرض الناس عايزاه | 🟡 | إنجليزي |
| [Referral Program Designer](prompts/growth/referral-program-designer.md) | عايز برنامج إحالة مربوط بلحظات حقيقية في رحلة العميل | 🔴 | إنجليزي |

</details>

<details>
<summary><b>الـ Skills والوكلاء والـ GPTs</b> (13 أصلية)</summary>

| الأصل | وظيفته | اللغة |
|---|---|:---:|
| ⭐ [MENA Ads Command Center](skills/mena-ads/README.md) | Skill كامل للإعلانات في العالم العربي: مراجعات، خطط ميديا، Creative، تتبّع، وعائد COD الحقيقي | عربي + إنجليزي |
| ⭐ [Experiment Coach](skills/experiment-coach/README.md) | يختبر الأفكار قبل الإطلاق ويدير التجارب بعده: مقابلات، اختبار دخان، بيع مسبق، حجم العينة، قراءة نتايج A/B، وسجل تجارب | عربي + إنجليزي |
| [Funnel Decomposition Analyst](skills/funnel-decomposition/SKILL.md) | تشخيص بالأرقام لسؤال "ليه المبيعات نزلت؟" من البيانات الخام | إنجليزي |
| [Benchmark Analyst](skills/benchmark-analyst/SKILL.md) | يجاوب "هل الرقم ده كويس؟" بأرقام مرجعية مطابقة وموثّقة | إنجليزي |
| [COD Operations Analyst](skills/cod-operations-analyst/SKILL.md) | الإيراد الحقيقي، وتكلفة المرتجعات، ونسبة التسليم اللي عندها تتعادل في متاجر COD | إنجليزي |
| [Arabic Copy Localizer](skills/arabic-copy-localizer/SKILL.md) | يحوّل Copy إنجليزي لعامية طبيعية بقواعد واضحة للمزج بين اللغتين | عربي + إنجليزي |
| [Conversion Copywriter](skills/conversion-copywriter/SKILL.md) | كتابة إعلانية مباشرة بـ 5 أوضاع: كتابة، إعادة كتابة، مراجعة، افتتاحيات، تعليم | إنجليزي، يراعي العربي |
| [Performance Media Buyer](skills/performance-media-buyer/SKILL.md) | الإعلانات المدفوعة بـ 6 أوضاع: تخطيط، بناء، تحسين، تشخيص، مراجعة، تقارير | إنجليزي |
| [Growth Strategist Agent](agents/growth-strategist-agent.md) | System Prompt لمستشار نمو خبير | إنجليزي |
| [CRO Teardown Agent](agents/cro-teardown-agent.md) | System Prompt لمتخصص مراجعة معدلات التحويل | إنجليزي |
| [Growth Strategist GPT](gpts/growth-strategist-gpt.md) | إعداد Custom GPT جاهز للصق في ChatGPT | إنجليزي |
| [MENA Ads GPT](gpts/mena-ads-gpt.md) | مركز قيادة الإعلانات كـ ChatGPT Project أو Gemini Gem | عربي + إنجليزي |
| [Experiment Coach GPT](gpts/experiment-coach-gpt.md) | مدرب التجارب كـ ChatGPT Project أو Gemini Gem | عربي + إنجليزي |

وكمان **11 Skill من المجتمع** (MIT) لاختبارات A/B، والحد من فقدان العملاء، والـ Onboarding، والتموضع، وأبحاث العميل المثالي، وبطاقات المنافسين وغيرها ← [skills/community](skills/community/README.md).

</details>

<details>
<summary><b>الأرقام المرجعية</b> (7)</summary>

كل رقم منسوب لدراسة باسمها وسنتها ورابطها، ومعها بيانات خاصة بمنطقة MENA لما تكون متاحة.

| الملف | يغطي |
|---|---|
| [Paid Ads](benchmarks/paid-ads-benchmarks.md) | CTR وCPC وCPM وROAS على Meta وGoogle وTikTok حسب المجال |
| [CRO and E-commerce](benchmarks/cro-ecommerce-benchmarks.md) | التحويل في كل مرحلة من القمع، ومتوسط قيمة الطلب، وأسواق COD |
| [Email, SMS and WhatsApp](benchmarks/email-whatsapp-benchmarks.md) | الحملات، والتسلسلات الآلية، واسترجاع السلات، وأسواق COD |
| [SEO and GEO](benchmarks/seo-geo-benchmarks.md) | CTR حسب الترتيب، وأثر AI Overviews، والبحث بدون نقرات، واستشهادات النماذج |
| [Social Media](benchmarks/social-media-benchmarks.md) | التفاعل حسب المنصة، وأشكال محتوى LinkedIn، والاستخدام في MENA |
| [Content Marketing](benchmarks/content-marketing-benchmarks.md) | المدونات، والنشرات البريدية، والمؤثرين، والبودكاست، والويبينار |
| [SaaS and Growth](benchmarks/growth-saas-benchmarks.md) | التحويل من التجربة المجانية، والتفعيل، وفقدان العملاء، وNRR، واقتصاديات الوحدة |

</details>

<details>
<summary><b>الأدلة العملية والأطر والأمثلة التطبيقية</b> (9)</summary>

| الأصل | النوع | استخدمه لما |
|---|---|---|
| [Pre-Launch Validation](playbooks/pre-launch-validation-playbook.md) | دليل عملي | عايز رأي حقيقي (تسجيلات وبعدها فلوس) قبل ما تبني أو تطلق، والدليل بالعربي والإنجليزي |
| [Lifetime Deal Launch](playbooks/lifetime-deal-launch-playbook.md) | دليل عملي | تطلق منتج رقمي أو SaaS بسعر المؤسسين |
| [Shopify Direct-Checkout Offer](playbooks/shopify-direct-checkout-offer-playbook.md) | دليل عملي | تبني صفحات هبوط بتتخطى السلة |
| [COD Profit Funnel](frameworks/cod-profit-funnel.md) | إطار | الـ ROAS شكله كويس بس ربح الدفع عند الاستلام لأ |
| [Bilingual Content System](frameworks/bilingual-content-system.md) | إطار | تدير تسويق بالعربي والإنجليزي من غير ما تعمل كل حاجة مرتين |
| [COD Store ROAS Collapse](worked-examples/cod-store-roas-collapse-turnaround.md) | مثال تطبيقي | تتعلم تشخّص حساب إعلانات بينهار خطوة بخطوة |
| [SaaS Trial at 2%](worked-examples/saas-trial-conversion-turnaround.md) | مثال تطبيقي | تفهم ليه التفعيل قبل الإقناع |
| [Monetizing an 8K Newsletter](worked-examples/newsletter-monetization-launch.md) | مثال تطبيقي | تقارن بين الاشتراك المدفوع والرعاية والمنتجات بالحسابات |
| [Validating Before Launch](worked-examples/pre-launch-validation-walkthrough.md) | مثال تطبيقي | تشوف خطوات التحقق شغالة على فكرة واحدة، ومعاها نتيجتين "في النص" |

الأمثلة التطبيقية سيناريوهات افتراضية، ومكتوب عليها كده بوضوح، ومبنية على أرقام مرجعية حقيقية.

</details>

<details>
<summary><b>ملفات الإلهام وMCP والأتمتة</b> (6)</summary>

| الأصل | ما هو | اللغة |
|---|---|:---:|
| [Bilingual Hook Bank](swipe-files/hooks/bilingual-hook-bank.md) | 30 افتتاحية للإعلانات والمحتوى | عربي + إنجليزي |
| [Bilingual Subject Line Bank](swipe-files/subject-lines/bilingual-subject-line-bank.md) | 24 صيغة لعناوين الإيميل | عربي + إنجليزي |
| [Arabic CTA Bank](swipe-files/ctas/arabic-cta-bank.md) | 20 عبارة للأزرار والخواتيم في أسواق MENA | عربي + إنجليزي |
| [COD WhatsApp Script Bank](swipe-files/whatsapp/cod-whatsapp-script-bank.md) | رسايل تأكيد الطلب واسترجاعه والبيع الإضافي | عربي + إنجليزي |
| [Shopify MCP Growth Audits](mcps/shopify-mcp-growth-audits.md) | 5 وصفات لمراجعة متجر Shopify متصل بـ Claude عبر MCP | إنجليزي |
| [Repo-to-Content Flywheel](workflows/n8n/repo-to-content-flywheel.md) | خريطة n8n تحوّل كل Commit لمسودات بوستات وإيميلات (مواصفات فقط، ملف JSON لم يُنشر بعد) | إنجليزي |

</details>

<details>
<summary><b>موارد المجتمع</b> (2)</summary>

| المورد | ما هو | المصدر |
|---|---|---|
| [Awesome AI Marketing](resources/awesome-ai-marketing.md) | دليل أدوات تسويق بالذكاء الاصطناعي مع متى تستخدم كل أداة | [jmedia65/awesome-ai-marketing](https://github.com/jmedia65/awesome-ai-marketing) (MIT) |
| [Marketing prompts from prompts.chat](resources/marketing-prompts-from-prompts-chat.md) | 38 Prompt تسويقي منتقاة من مجموعة المجتمع | [f/prompts.chat](https://github.com/f/prompts.chat) (CC0) |

</details>

## خريطة الريبو

<div dir="ltr">

```
growth-marketing-os/
├── QUICKSTART.md     first result in about five minutes (AR + EN)
├── context/          growth-context.md template + examples (COD store, SaaS, agency)
├── skills/           Claude / agent skills (SKILL.md) — community/ = curated MIT skills
├── paths/            3 end-to-end paths: sales-drop · voc-to-ad-and-page · weekly-growth-meeting
├── tools/            static interactive tools (open index.html, works offline)
├── failed-experiments/  bank of failed growth experiments + template + browser index
├── workflows/        n8n / Make blueprints — n8n/agency-report/ is an importable workflow
├── prompts/          paid-ads · seo · email · cro · content · social · growth
├── agents/           system prompts for marketing agents
├── gpts/             Custom GPT, ChatGPT Project and Gemini Gem configs
├── benchmarks/       sourced market benchmarks
├── playbooks/        step-by-step launches and funnels
├── frameworks/       growth and mental models
├── swipe-files/      hooks, subject lines, CTAs, WhatsApp scripts (EN + AR)
├── worked-examples/  labeled teaching scenarios
├── mcps/             MCP recipes for marketers
├── case-studies/     real results (template ready, first entries pending)
├── resources/        vendored community resources
├── templates/        asset, case-study and experiment-log templates
├── tests/            Python (unittest) and JS (node:test) tests
├── scripts/          run_tests.sh, validate_repo.py, check_links.py
├── docs/             AUTHORING.md: the authoring contract every new asset follows
├── launch/           v2 release notes, launch posts, demo video script
└── llms.txt          machine-readable summary for AI assistants
```

</div>

## كيف يبنى كل أصل

- **قالب واحد.** كل أصل أصلي ماشي على [قالب الأصول](templates/ASSET_TEMPLATE.md)، ويبدأ ببيانات YAML (<code>title</code> و<code>category</code> و<code>type</code> و<code>level</code> و<code>works_with</code> و<code>language</code> و<code>last_verified</code>). البيانات دي مقروءة آليًا، فتقدر تحوّل الريبو لأدواتك الخاصة. والـ Skills الجديدة في v2 ماشية على [عقد الكتابة](docs/AUTHORING.md).
- **قسم "When I use it".** كل أصل أصلي بيقول جه من أنهي موقف، وإمتى تستخدمه.
- **أرقام موثّقة وبس.** الأرقام المرجعية منسوبة لدراسة باسمها وسنتها ورابطها، والأمثلة التطبيقية والبيانات التجريبية مكتوب عليها إنها افتراضية.
- **عربي أصلي، مش ترجمة.** الأصول ثنائية اللغة مكتوبة بالعامية المصرية أو الفصحى، والمصطلحات الإنجليزية بتتكتب بالإنجليزي زي ما هي.
- **المصدر واضح.** أي حاجة مش مكتوبة هنا موجودة في [`skills/community/`](skills/community/) أو [`resources/`](resources/) ومعاها مصدرها وترخيصها.
- **الحسابات ليها اختبارات.** الحسابات اللي في Scripts الـ Skills وفي الأدوات ليها اختبارات. شغّلها كلها بأمر واحد: `bash scripts/run_tests.sh` (فحص الريبو، اختبارات Python وJS، الاختبارات الذاتية للـ Scripts، وفحص الروابط).
- **الروابط بتتفحص.** فيه [فحص آلي](.github/workflows/link-check.yml) بيوقف أي Pull Request فيه رابط داخلي مكسور.

## ما الذي لم يكتمل بعد

الصراحة في النواقص جزء من طريقة الشغل هنا:

- **أول تجربة فاشلة حقيقية:** [بنك التجارب الفاشلة](failed-experiments/README.md) فيه حالة تعليمية واحدة (افتراضية ومكتوب عليها كده). أول حالة حقيقية محتاجة أرقام حقيقية من صاحب الريبو وإذن بنشرها.
- **ملفات ZIP لـ Claude.ai:** موجودة بس لـ `experiment-coach` و`mena-ads` (عن طريق `install.sh --zip`). الـ Skills الجديدة لسه ما لهاش ملف جاهز للرفع.
- **مفيش ربط مباشر بالـ APIs:** الـ Skills والأدوات بتشتغل على ملفات بتصدّرها بنفسك (CSV، لقطات شاشة، نصوص)، مش على حسابات إعلانية أو متاجر متوصّلة.
- **الأدوات مش منشورة على GitHub Pages لسه:** افتح `tools/index.html` من نسختك على جهازك.
- **دراسات الحالة:** [القالب](templates/CASE_STUDY_TEMPLATE.md) جاهز، لكن أول دراسات حالة حقيقية (من غير أسماء العملاء) لسه ما اتنشرتش. لحد ما تنزل، شوف [الأمثلة التطبيقية](worked-examples/).
- **ملفات JSON للأتمتة:** فيه Workflow واحد جاهز للاستيراد ([تقرير الوكالة](workflows/n8n/agency-report/README.md)). باقي [الـ Workflows](workflows/) لسه خرايط ومواصفات، وملف JSON بيتضاف بس بعد ما الـ Workflow يشتغل فعلًا.

عايز أصل معيّن؟ [اطلبه من هنا](https://github.com/growthack88/growth-marketing-os/issues/new?template=asset-request.md)، أو [بلّغ عن حاجة قديمة](https://github.com/growthack88/growth-marketing-os/issues/new?template=broken-or-outdated.md).

## المساهمة

المساهمات مرحّب بيها، والمستوى المطلوب عالي: كل أصل لازم يمشي على [القالب الرئيسي](templates/ASSET_TEMPLATE.md) وفيه سيناريو استخدام حقيقي. اقرأ [CONTRIBUTING.md](CONTRIBUTING.md) و[قواعد السلوك](CODE_OF_CONDUCT.md) الأول.

## الترخيص والإسناد

الشغل الأصلي مرخّص بـ [MIT](LICENSE): مجاني لشغل العملاء والكورسات والوكالات. نقدّر ذكر المصدر بصيغة *Growth Marketing OS by Mahmoud Omar (mahmoudomar.com)*، وتفاصيله في [CITATION.cff](CITATION.cff).
الـ Skills والموارد اللي من المجتمع محتفظة بتراخيصها الأصلية (MIT أو CC0)، ونسخة الترخيص جنب كل ملف.

## عن المؤلف

**محمود عمر**: Growth Cofounder وFractional Head of Growth لشركات في مصر والخليج وMENA، ومؤسس Read to Lead.

الموقع: [mahmoudomar.com](https://mahmoudomar.com) · [يوتيوب: Growth Hack Academy](https://www.youtube.com/@GrowthHackAcademy?sub_confirmation=1) · [ماكينة النمو (Building Growth Machine)](https://buildinggrowthmachine.com) · [Growth OS: 17 أداة نمو](https://growthduckup.com) · [StartupKit Pro](https://startupkit.pro) · [DuckDoro](https://duckdoro.com)

لو الريبو وفّر عليك وقت، النجمة ⭐ بتساعد مسوقين تانيين يلاقوه.

</div>

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
