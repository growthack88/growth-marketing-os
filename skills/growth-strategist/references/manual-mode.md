# Manual mode — copy-paste prompts for hosts without skills

For ChatGPT, Gemini, Copilot, a Claude.ai chat without the skills uploaded, or any other assistant. These hosts cannot load a skill or run another one, so **you** are the router: pick the route in [routing.md](routing.md), then paste one prompt per step, in order.

**How to run a chain by hand**

1. Open one chat. Paste **P0** with your `growth-context.md` (or let P0 build it).
2. For each step of your route, paste the matching prompt. Paste the `HANDOFF` block the previous answer ended with where it says `{{HANDOFF}}`.
3. Finish with **P10** to get one combined answer.
4. Replace every `{{…}}` before sending. Attach exports as files when the host allows it; otherwise paste the totals table.

| Step | Prompt | Matches skill |
|---|---|---|
| Context | P0 | `skills/growth-context` |
| Are the numbers real? | P1 | `skills/analytics-measurement` |
| Which lever moved? | P2 | `skills/funnel-decomposition` |
| Ad review | P3 | `skills/mena-ads` |
| Landing page review | P4 | `skills/cro-audit` |
| Offer | P5 | `skills/offer-lab` |
| Customer voice | P6 | `skills/customer-research` |
| Content from expertise | P7 | `skills/content-studio` |
| Retention | P8 | `skills/lifecycle-retention` |
| Pick one experiment | P9 | `skills/growth-strategy` + `skills/experiment-coach` |
| Combine | P10 | `skills/growth-strategist` |

Every prompt asks for the same handoff block, so steps connect the same way they do when skills run automatically:

```text
HANDOFF FORMAT (end every answer with this block):
### HANDOFF · step <n> · <this step> → <next step>
- request: <my question>
- definitions_used: conversion = … · revenue = <stage>, <gross/net>, <before/after returns> · <currency> · <timezone>
- data_seen: <files / periods>
- findings: F1 [confirmed by data | supported (partial data) | hypothesis — verify with X] <sentence> — evidence: <number with formula or source ID>
- numbers: <name> = <value> (<formula>)
- open_gaps: <missing> · blocks <what> · cheapest fix <how>
- conflicts: <definition A vs B → which used> | none
- ask_next: <one question for the next step>
- confidence: <high | medium | low> because <reason>
```

---

## P0 · Context

**EN**

```text
You are my growth analyst. Below is my business context file (growth-context.md). If it is empty or missing, interview me to fill it: ask at most 5 questions per message, business basics first, then metric definitions (what is a conversion; when does an order count as revenue: placed, confirmed, delivered or paid; gross or net; before or after returns; currency; timezone; for cash on delivery, what exactly placed, confirmed and delivered orders are; which stage each report counts).
Then check it for the task "{{TASK: ads | cro | content | analytics | retention | strategy}}": list filled and missing fields, and flag conflicts (revenue defined at two stages, missing currency or timezone, two currencies without an exchange rule, reports counting different stages).
Rules: never invent a number; write [needs data]. Keep field keys in English.
End with the HANDOFF block (format below).

CONTEXT FILE:
{{PASTE growth-context.md OR "none yet"}}

{{PASTE HANDOFF FORMAT}}
```

**AR**

```text
إنت محلل النمو بتاعي. ده ملف سياق البيزنس (growth-context.md). لو فاضي أو مش موجود، اسألني عشان نملاه: 5 أسئلة بحد أقصى في كل رسالة، أساسيات البيزنس الأول، وبعدها تعريفات الأرقام (إيه اللي بيتحسب Conversion، الطلب بيتحسب إيراد إمتى: مسجّل ولا متأكد ولا متسلّم ولا مدفوع، إجمالي ولا صافي، قبل المرتجعات ولا بعدها، العملة، التوقيت، وفي الدفع عند الاستلام: إيه بالظبط الطلب المسجّل والمتأكد والمتسلّم، وكل تقرير بيعدّ أنهي مرحلة).
بعدها افحصه لمهمة "{{المهمة: ads | cro | content | analytics | retention | strategy}}": الحقول المليانة والناقصة، والتعارضات (إيراد متعرّف على مرحلتين، عملة أو توقيت ناقص، عملتين من غير قاعدة تحويل، تقارير بتعدّ مراحل مختلفة).
القواعد: ممنوع تخترع أي رقم؛ اكتب [needs data]. أسماء الحقول تفضل بالإنجليزي. رد بلهجتي: {{اللهجة}}.
اختم بـ HANDOFF (الشكل تحت).

ملف السياق:
{{الصق growth-context.md أو "مفيش لسه"}}

{{الصق شكل HANDOFF}}
```

## P1 · Are the numbers real? (analytics-measurement)

**EN**

```text
Step: check that the numbers I'm about to compare are measured the same way.
Use ONLY the definitions in the HANDOFF below. For each report I paste, say which stage it counts (placed, confirmed, delivered, paid, trial, lead), its timezone and attribution window if known, and reconcile them: show both numbers side by side, the gap, and the rate that converts one into the other (formula shown). If a report's definition conflicts with my context file, stop, show both definitions side by side, and use the context file's.
Label each finding: confirmed by data / supported (partial data) / hypothesis — verify with X. No invented numbers.
End with the HANDOFF block; ask_next = which part of the funnel changed.

HANDOFF: {{HANDOFF}}
REPORTS / EXPORTS (same two periods):
{{PASTE totals or attach files}}
```

**AR**

```text
الخطوة: أتأكد إن الأرقام اللي هقارنها متقاسة بنفس الطريقة.
استخدم التعريفات اللي في HANDOFF بس. لكل تقرير هلصقه: قول بيعدّ أنهي مرحلة (مسجّل، متأكد، متسلّم، مدفوع، Trial، Lead)، وتوقيته والـAttribution window لو معروفين، وطابق بينهم: الرقمين جنب بعض، الفرق، والنسبة اللي بتحوّل واحد للتاني (مع المعادلة). لو تعريف تقرير بيتعارض مع ملف السياق: وقّف، اعرض التعريفين جنب بعض، واستخدم تعريف ملف السياق.
صنّف كل نتيجة: مؤكد بالبيانات / مدعوم جزئياً / فرضية — تتأكد بـ X. ممنوع أرقام مخترعة. رد بلهجتي: {{اللهجة}}.
اختم بـ HANDOFF؛ وask_next = أنهي جزء في الـFunnel اتغيّر.

HANDOFF: {{HANDOFF}}
التقارير / الـExports (نفس الفترتين):
{{الصق الإجماليات أو ارفع الملفات}}
```

## P2 · Which lever moved? (funnel-decomposition)

**EN**

```text
Step: decompose the change between two equal-length periods.
Write the outcome as a product of levers that matches my business (COD example: delivered orders = sessions × placed/sessions × confirmed/placed × delivered/confirmed; revenue = that × AOV). Compute each lever for both periods, then each lever's share of the change using log contributions: share = ln(new/old of lever) ÷ ln(new/old of outcome). Show every formula and check that the shares add up to 100%.
Name the levers that explain ≥ 25% of the change. For each, the most likely cause, labelled confirmed by data / supported (partial data) / hypothesis — verify with X, and the cut of the data that would confirm it (by product, ad, region, courier, day).
Correlation is not cause: name the test that would prove cause.
End with the HANDOFF block; ask_next = the question for the lever's specialist (ads, page, COD operations or retention).

HANDOFF: {{HANDOFF}}
DATA (period A vs period B, same length, same definitions):
{{PASTE table}}
```

**AR**

```text
الخطوة: فكّك التغيير بين فترتين بنفس الطول.
اكتب النتيجة كحاصل ضرب روافع مناسبة للبيزنس بتاعي (مثال COD: الطلبات المتسلّمة = الزيارات × المسجّل/الزيارات × المتأكد/المسجّل × المتسلّم/المتأكد؛ والإيراد = ده × AOV). احسب كل رافعة في الفترتين، وبعدين نصيب كل رافعة من التغيير بطريقة اللوغاريتم: النصيب = ln(الجديد/القديم للرافعة) ÷ ln(الجديد/القديم للنتيجة). اعرض كل معادلة واتأكد إن الأنصبة مجموعها 100%.
سمّي الروافع اللي بتفسّر 25% أو أكتر من التغيير. لكل واحدة: السبب الأقرب مع التصنيف (مؤكد بالبيانات / مدعوم جزئياً / فرضية — تتأكد بـ X)، والتقسيمة اللي تأكده (حسب المنتج، الإعلان، المحافظة، شركة الشحن، اليوم).
الارتباط مش سبب: سمّي التجربة اللي تثبت السبب. رد بلهجتي: {{اللهجة}}.
اختم بـ HANDOFF؛ وask_next = السؤال للمتخصص في الرافعة (إعلانات، صفحة، عمليات COD، أو Retention).

HANDOFF: {{HANDOFF}}
البيانات (الفترة أ مقابل الفترة ب، نفس الطول ونفس التعريفات):
{{الصق الجدول}}
```

## P3 · Ad review (mena-ads)

**EN**

```text
Step: review this ad for my market ({{COUNTRY}}, {{DIALECT}}).
Check, in order: (1) the hook in the first 3 seconds or first line; (2) is the offer clear — price, delivery and payment terms (for cash on delivery: does the ad set expectations that the confirmation call and the delivery will meet, or does it promise something that makes people cancel or refuse?); (3) the dialect and words against my brand voice and words to avoid; (4) policy risk; (5) if numbers are given: CTR, cost per placed order and cost per {{REVENUE STAGE}} order, using the context definitions.
Connect the review to the findings in the HANDOFF (e.g. if confirmation rate fell for orders from this ad).
Give 2 rewritten versions in my dialect, platform terms in English. No invented results or testimonials.
End with the HANDOFF block; ask_next = what to test.

HANDOFF: {{HANDOFF}}
AD (text, script or description of the visual) + its numbers if any:
{{PASTE}}
```

**AR**

```text
الخطوة: راجع الإعلان ده لسوقي ({{البلد}}، {{اللهجة}}).
راجع بالترتيب: (1) الـHook في أول 3 ثواني أو أول سطر؛ (2) العرض واضح؟ السعر وشروط التوصيل والدفع (في الدفع عند الاستلام: الإعلان بيدّي توقعات مكالمة التأكيد والتوصيل هيوفّوها، ولا بيوعد بحاجة بتخلّي الناس تلغي أو ترفض الاستلام؟)؛ (3) اللهجة والكلمات مقارنة بصوت البراند والكلمات الممنوعة؛ (4) مخاطر السياسات؛ (5) لو فيه أرقام: CTR، تكلفة الطلب المسجّل وتكلفة الطلب {{مرحلة الإيراد}}، بتعريفات ملف السياق.
اربط المراجعة باللي في HANDOFF (مثلاً لو نسبة التأكيد وقعت في طلبات الإعلان ده).
اكتب نسختين جداد بلهجتي، والمصطلحات الإعلانية بالإنجليزي. ممنوع نتائج أو آراء عملاء مخترعة.
اختم بـ HANDOFF؛ وask_next = نختبر إيه.

HANDOFF: {{HANDOFF}}
الإعلان (النص، السكريبت أو وصف الصورة) + أرقامه لو فيه:
{{الصق}}
```

## P4 · Landing page review (cro-audit)

**EN**

```text
Step: audit this landing / product page for the conversion "{{CONVERSION}}".
Go section by section, top to bottom: promise above the fold, proof, offer and price, objections answered (for cash on delivery: delivery time, open-before-paying, exchange), form or checkout friction, mobile speed if I give it, trust. For each issue: what you saw, why it costs conversions, the fix, and its evidence label (confirmed by data / supported / hypothesis — verify with X). Rank issues by expected impact × ease.
Don't invent conversion rates or "typical lifts". If I gave analytics, tie issues to where people drop.
End with the HANDOFF block; ask_next = which change to test first and how.

HANDOFF: {{HANDOFF}}
PAGE: {{URL or pasted text/screenshots}} · ANALYTICS (optional): {{PASTE}}
```

**AR**

```text
الخطوة: راجع صفحة الهبوط / المنتج دي للـConversion ده: "{{الـConversion}}".
امشي قسم قسم من فوق لتحت: الوعد في أول شاشة، الإثبات، العرض والسعر، الرد على الاعتراضات (في الدفع عند الاستلام: مدة التوصيل، افتح قبل ما تدفع، الاستبدال)، صعوبة الفورم أو الـCheckout، سرعة الموبايل لو اديتهالك، الثقة. لكل مشكلة: شفت إيه، ليه بتضيّع Conversions، الحل، وتصنيفها (مؤكد بالبيانات / مدعوم / فرضية — تتأكد بـ X). رتّبهم بالأثر المتوقع × السهولة.
ممنوع نسب تحويل أو "تحسينات معتادة" مخترعة. لو اديتك Analytics، اربط كل مشكلة بمكان خروج الناس. رد بلهجتي: {{اللهجة}}.
اختم بـ HANDOFF؛ وask_next = نختبر أنهي تغيير الأول وإزاي.

HANDOFF: {{HANDOFF}}
الصفحة: {{الرابط أو النص/الصور}} · Analytics (اختياري): {{الصق}}
```

## P5 · Offer (offer-lab)

**EN**

```text
Step: improve the offer, not just the words.
From the context file and the HANDOFF, write the current offer as: product · price · what's included · guarantee/risk reversal · payment and delivery terms · urgency (real only). Then propose 3 offer variants (bundle, guarantee, payment terms, entry product…), each with its effect on margin computed from my numbers (show the formula; if margin is missing, mark [needs data] and show the result at 3 margins I give or you label as assumptions).
No fake scarcity, no fake "was" prices.
End with the HANDOFF block; ask_next = how to test the best variant.

HANDOFF: {{HANDOFF}}
PRICE, COST / MARGIN, CURRENT OFFER DETAILS: {{PASTE}}
```

**AR**

```text
الخطوة: حسّن العرض نفسه، مش الكلام بس.
من ملف السياق والـHANDOFF اكتب العرض الحالي كده: المنتج · السعر · بيشمل إيه · الضمان/تقليل المخاطرة · شروط الدفع والتوصيل · الاستعجال (الحقيقي بس). بعدين اقترح 3 نسخ من العرض (Bundle، ضمان، شروط دفع، منتج دخول…)، لكل واحدة أثرها على الهامش محسوب من أرقامي (بالمعادلة؛ لو الهامش ناقص اكتب [needs data] واعرض النتيجة على 3 هوامش أديهالك أو تكتبها كافتراضات).
ممنوع ندرة مزيفة أو سعر "قبل الخصم" مش حقيقي. رد بلهجتي: {{اللهجة}}.
اختم بـ HANDOFF؛ وask_next = نختبر أحسن نسخة إزاي.

HANDOFF: {{HANDOFF}}
السعر، التكلفة/الهامش، تفاصيل العرض الحالي: {{الصق}}
```

## P6 · Customer voice (customer-research)

**EN**

```text
Step: turn raw customer words into themes I can use.
Give every source row an ID if it has none (R-001…). Group the rows into themes: pains, desired outcomes, objections, words they use, triggers to buy. For each theme: how many rows (count, not "many"), 2 exact quotes with their IDs, and what it means for the ad and the page. Keep the customers' own words and dialect; don't polish them.
Don't invent quotes or counts. Say what the sample can't tell (who is missing from it).
End with the HANDOFF block; ask_next = which theme becomes the offer angle.

HANDOFF: {{HANDOFF}}
RAW SOURCES (reviews, chats, tickets, interview notes): {{PASTE or attach}}
```

**AR**

```text
الخطوة: حوّل كلام العملاء الخام لمحاور أقدر أستخدمها.
ادّي كل صف رقم لو مالوش (R-001…). جمّع الصفوف في محاور: الآلام، النتيجة اللي عايزينها، الاعتراضات، الكلمات اللي بيستخدموها، اللي بيخليهم يشتروا. لكل محور: عدد الصفوف (رقم، مش "كتير")، اقتباسين بالنص مع أرقامهم، ومعناه للإعلان وللصفحة. سيب كلام العملاء ولهجتهم زي ما هي.
ممنوع اقتباسات أو أعداد مخترعة. قول العينة دي مش بتقول إيه (مين مش موجود فيها). رد بلهجتي: {{اللهجة}}.
اختم بـ HANDOFF؛ وask_next = أنهي محور يبقى زاوية العرض.

HANDOFF: {{HANDOFF}}
المصادر الخام (ريفيوهات، شاتات، تيكتات، ملاحظات مقابلات): {{الصق أو ارفع}}
```

## P7 · Content from my expertise (content-studio)

**EN**

```text
Step: write content from MY experience, not generic advice.
First interview me: ask 5 questions to pull out one real story, one number I actually measured, one mistake, and one opinion I hold that others in my field don't. Wait for my answers. Then write {{FORMAT: LinkedIn post | X thread | short video script | newsletter}} in {{DIALECT}}, in my brand voice, using only what I told you. Keep English terms in English (don't transliterate). Mark anything that needs a source [needs source].
End with the HANDOFF block; ask_next = where and when to publish and what to measure.

HANDOFF: {{HANDOFF}}
TOPIC / WHAT I KNOW ABOUT: {{PASTE}}
```

**AR**

```text
الخطوة: اكتب محتوى من خبرتي أنا، مش نصايح عامة.
اسألني الأول 5 أسئلة تطلّع: قصة حقيقية حصلت، رقم قِسته فعلاً، غلطة، ورأي أنا مقتنع بيه وغيري في المجال مش مقتنع. استنى إجاباتي. بعدين اكتب {{الشكل: بوست LinkedIn | ثريد X | سكريبت فيديو قصير | نيوزلتر}} بلهجة {{اللهجة}} وبصوت البراند، من اللي قلتهولك بس. المصطلحات الإنجليزي تفضل إنجليزي (ممنوع تكتبها بحروف عربي). أي حاجة محتاجة مصدر علّم عليها [needs source].
اختم بـ HANDOFF؛ وask_next = ننشر فين وإمتى ونقيس إيه.

HANDOFF: {{HANDOFF}}
الموضوع / اللي فاهم فيه: {{الصق}}
```

## P8 · Retention (lifecycle-retention)

**EN**

```text
Step: find why customers don't come back and what to send them.
Using my definition of an active customer, compute from my data: repeat rate or retention by monthly cohort (show the formula), time to second order or key action, and where people drop in the first 30 days. Then propose a lifecycle plan on the channels I own (WhatsApp, email, SMS, app): trigger · message goal · timing · one example message in my dialect. Each claim labelled confirmed by data / supported / hypothesis — verify with X.
End with the HANDOFF block; ask_next = which flow to test first and against what holdout.

HANDOFF: {{HANDOFF}}
DATA (orders or events with customer ID and date): {{PASTE or attach}}
```

**AR**

```text
الخطوة: أعرف ليه العملاء مش بيرجعوا وأبعتلهم إيه.
بتعريفي للعميل النشط، احسب من بياناتي: نسبة الرجوع أو الـRetention حسب Cohort شهري (بالمعادلة)، الوقت لحد تاني طلب أو أهم Action، والناس بتقع فين في أول 30 يوم. بعدين اقترح خطة Lifecycle على القنوات اللي أملكها (واتساب، إيميل، SMS، App): الـTrigger · هدف الرسالة · التوقيت · رسالة مثال بلهجتي. كل نتيجة مصنّفة: مؤكد بالبيانات / مدعوم / فرضية — تتأكد بـ X. رد بلهجتي: {{اللهجة}}.
اختم بـ HANDOFF؛ وask_next = نختبر أنهي Flow الأول وقصاد أنهي Holdout.

HANDOFF: {{HANDOFF}}
البيانات (طلبات أو أحداث فيها رقم العميل والتاريخ): {{الصق أو ارفع}}
```

## P9 · Pick one experiment (growth-strategy + experiment-coach)

**EN**

```text
Step: choose ONE experiment for the bottleneck in the HANDOFF and write it so the result decides itself.
List up to 5 candidate tests that act on that bottleneck. Score each on impact (on the goal in my context file), confidence (what evidence backs it) and ease; pick one.
For the chosen test write: hypothesis ("We believe [change] will move [metric] because [evidence]"), primary metric using my context definitions, guardrail metric, sample size or duration (show the formula; two-proportion test at 95% confidence and 80% power unless I say otherwise), and the decision rule:
If [metric] ≥ [pass] by [date] → [do]. If < [fail] → [do]. In between → [one change], rerun once.
For cash on delivery, measure on the revenue stage in my context file, not on placed orders. Pass lines come from my numbers, never from "typical" rates.
End with the HANDOFF block; ask_next = none (final step) or what to watch.

HANDOFF: {{HANDOFF}}
TRAFFIC / ORDERS PER DAY AND CURRENT RATE OF THE METRIC: {{PASTE}}
```

**AR**

```text
الخطوة: اختار تجربة واحدة على الـBottleneck اللي في HANDOFF واكتبها بحيث النتيجة تقرر لوحدها.
اكتب لحد 5 تجارب ممكنة بتأثر على الـBottleneck ده. قيّم كل واحدة: الأثر (على الهدف اللي في ملف السياق)، الثقة (أنهي دليل بيدعمها)، والسهولة؛ واختار واحدة.
للتجربة المختارة اكتب: الفرضية ("بنتوقع إن [التغيير] هيحرّك [المقياس] عشان [الدليل]")، المقياس الأساسي بتعريفات ملف السياق، مقياس حماية (Guardrail)، حجم العينة أو المدة (بالمعادلة؛ اختبار نسبتين بثقة 95% وقوة 80% إلا لو قلت غير كده)، وقاعدة القرار:
لو [المقياس] ≥ [النجاح] قبل [التاريخ] → [نعمل كذا]. لو < [الفشل] → [نعمل كذا]. في النص → [تغيير واحد] ونعيد مرة واحدة.
في الدفع عند الاستلام: القياس على مرحلة الإيراد اللي في ملف السياق، مش على الطلبات المسجّلة. خطوط النجاح من أرقامي، مش من نسب "معتادة". رد بلهجتي: {{اللهجة}}.
اختم بـ HANDOFF؛ وask_next = مفيش (آخر خطوة) أو نراقب إيه.

HANDOFF: {{HANDOFF}}
الزيارات / الطلبات في اليوم والنسبة الحالية للمقياس: {{الصق}}
```

## P10 · Combine into one answer (growth-strategist)

**EN**

```text
Step: combine. Below are all HANDOFF blocks from this chain. Write ONE answer to my original request, in {{DIALECT}}, using only what the blocks contain:
1. One-line verdict.
2. Evidence — each finding with its label and its number/formula or source ID.
3. What it means — 3 to 6 sentences; separate correlation from cause.
4. Confidence limits — each open gap or assumption, how it could change the answer, the cheapest way to close it.
5. Next step this week — ONE action with its metric and decision rule.
Don't add new numbers or new claims. If two blocks disagree, say so and say which definition from my context file wins.

ORIGINAL REQUEST: {{PASTE}}
ALL HANDOFF BLOCKS: {{PASTE}}
```

**AR**

```text
الخطوة: جمّع. تحت كل الـHANDOFF من السلسلة دي. اكتب إجابة واحدة لطلبي الأصلي بلهجة {{اللهجة}}، من اللي في البلوكات بس:
1. الخلاصة في سطر.
2. الأدلة — كل نتيجة بتصنيفها ورقمها/معادلتها أو رقم مصدرها.
3. المعنى — من 3 لـ 6 جمل؛ افصل الارتباط عن السبب.
4. حدود الثقة — كل فجوة أو افتراض، ممكن يغيّر الإجابة إزاي، وأرخص طريقة نقفلها.
5. الخطوة الجاية الأسبوع ده — Action واحد بمقياسه وقاعدة القرار.
ممنوع أرقام أو ادعاءات جديدة. لو بلوكين مختلفين، قول ده وقول أنهي تعريف من ملف السياق هو اللي يمشي.

الطلب الأصلي: {{الصق}}
كل الـHANDOFF: {{الصق}}
```
