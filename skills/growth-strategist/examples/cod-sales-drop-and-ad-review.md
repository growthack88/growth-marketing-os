# Worked example — «مبيعاتي نزلت… وراجعلي الإعلان الجديد»

> **DEMO DATA — fictional, for learning.** Fanous Home, its numbers, its ad and its customers are invented. The maths is real: every number below is computed from the demo tables, with the formula shown. Context file: [context/examples/cod-store.growth-context.md](../../../context/examples/cod-store.growth-context.md).

## The request (Egyptian Arabic)

> «مبيعاتي نزلت الشهر ده حوالي الربع رغم إن الإعلانات شغالة زي ما هي وMeta بيقول الـPurchases تقريباً ثابتة. عايز أعرف السبب وأعمل إيه الأسبوع ده. وكمان راجعلي الإعلان الجديد اللي نزلته أول نوفمبر.»

Attached by the user (demo):

**Table A — totals, two equal periods (28 days each)** · EGP · Africa/Cairo

| Metric | 1–28 Oct 2026 | 1–28 Nov 2026 | Source |
|---|---|---|---|
| Ad spend (Meta + TikTok) | 120,000 | 120,000 | Ads Manager exports |
| Platform "Purchases" (Meta + TikTok) | 1,395 | 1,380 | Ads Manager exports |
| Sessions | 48,000 | 47,000 | Shopify analytics |
| Placed orders | 1,440 | 1,410 | Shopify orders export |
| Confirmed orders | 1,152 | 987 | Confirmation sheet |
| Delivered orders | 922 | 701 | Courier export |
| AOV of delivered orders | 650 | 650 | Courier export |

**Table B — November placed orders by ad (UTM)**

| Ad | Running since | Placed | Confirmed |
|---|---|---|---|
| Ad A — chopper video «من غير دموع» | September | 610 | 488 |
| Ad B — new static «خصم 50%» | 2 Nov | 800 | 499 |
| Total | | 1,410 | 987 |

**Table C — November courier refusal reasons** (286 confirmed orders not delivered = 987 − 701; only 141 have a reason)

| Reason (free text, grouped) | Count |
|---|---|
| Price different from what I saw | 58 |
| Didn't order / changed my mind | 39 |
| Not home / no answer | 27 |
| Other | 17 |
| **Total with a reason** | **141** |

**Ad B text:** «خصم 50% لفترة محدودة 🔥 اطلبي دلوقتي والدفع عند الاستلام» — image of the vegetable chopper, no price shown. The product page shows 890 EGP.

---

## 1. Classification

- **Objects:** a drop in a number + an ad. **Verbs:** «أعرف السبب» (why) + «راجعلي» (review).
- **Routes:** R1 Sales dropped (`paths/sales-drop`) first, then R2 Review my ad, with R1's diagnosis in its packet. Shared steps run once.
- **Chain (5 steps):** `skills/growth-context` → `skills/analytics-measurement` → `skills/funnel-decomposition` → `skills/mena-ads` (the lever pointed at the ad) → `skills/experiment-coach`.
- `skills/cod-operations-analyst` was considered for the confirmation/delivery lever; skipped because the cut by ad (Table B) already locates the drop. Named in the answer as the next stop if the test fails.

Plan shown to the user before running (2 lines):

> هنتأكد الأول إن النزول حقيقي ومتقاس بنفس التعريف، وبعدين نشوف أنهي مرحلة في الـFunnel وقعت، ونراجع الإعلان الجديد على ضوء ده، ونطلع بتجربة واحدة للأسبوع ده. محتاجين ربط شيت الكورير برقم الطلب — مش موجود، هنكمل من غيره ونعلّم اللي بيعتمد عليه.

## 2. Step 0 — growth-context

Run:

```bash
python3 skills/growth-context/scripts/context_check.py check context/examples/cod-store.growth-context.md --task analytics,ads --lang ar
```

Result (abridged): analytics 24/24 READY · ads 20/20 READY · 0 blocking · 3 warnings: ads and store count **placed**, revenue counts **delivered**; the owner's sheet calls placed orders "sales".

```text
### HANDOFF · step 1/5 · growth-context → analytics-measurement
- request: «مبيعاتي نزلت الشهر ده… وراجعلي الإعلان الجديد»
- route: R1 Sales dropped (paths/sales-drop) + R2 Review my ad
- context: context/examples/cod-store.growth-context.md · checked for analytics, ads · 0 blocking, 3 warnings
- definitions_used: conversion = placed order · revenue = delivered, net of discounts excl. delivery fees, after returns · EGP · Africa/Cairo
- data_seen: Tables A, B, C (1–28 Oct vs 1–28 Nov 2026)
- findings:
  - F1 [confirmed by data] The user's "sales" in the request is ambiguous: Meta "Purchases" = placed orders, finance "sales" = delivered orders (context file, declared conflict).
- open_gaps:
  - Courier export has no order ID → UTM link · blocks delivery rate by ad · cheapest fix: VLOOKUP courier tracking number → Shopify order number
  - Product margin not in the file · blocks a profit-based pass line · cheapest fix: one number from the owner (landed cost per unit)
- conflicts: platform Purchases (placed) vs revenue (delivered) → revenue uses delivered, per context file
- ask_next: Is the drop real on the delivered definition, and is tracking the same in both periods?
- do_not_redo: definitions above
- confidence: high because the file is complete for these tasks
```

## 3. Step 1 — analytics-measurement

Reconcile each report on one definition, same 28 days, same timezone.

| | Oct | Nov | Change | Formula |
|---|---|---|---|---|
| Platform Purchases ÷ placed orders | 96.9% | 97.9% | stable | 1,395 ÷ 1,440 · 1,380 ÷ 1,410 |
| Placed orders | 1,440 | 1,410 | −2.1% | (1,410 − 1,440) ÷ 1,440 |
| Delivered orders | 922 | 701 | −24.0% | (701 − 922) ÷ 922 |
| Delivered revenue (EGP) | 599,300 | 455,650 | −143,650 | 922 × 650 · 701 × 650 |
| Ad cost per delivered order (EGP) | 130.15 | 171.18 | +31.5% | 120,000 ÷ 922 · 120,000 ÷ 701 |

```text
### HANDOFF · step 2/5 · analytics-measurement → funnel-decomposition
- definitions_used: (unchanged from step 1)
- data_seen: Table A
- findings:
  - F2 [confirmed by data] The drop is real on the revenue definition: delivered orders −24.0% (922 → 701), delivered revenue −143,650 EGP.
  - F3 [confirmed by data] Platform tracking did not change: Purchases ÷ placed = 96.9% vs 97.9%. Meta looks flat because it counts placed orders, which fell only 2.1%.
- numbers: cost per delivered order = 130.15 → 171.18 EGP (120,000 ÷ delivered)
- open_gaps: none new
- conflicts: Meta "Purchases" (placed) ≠ revenue (delivered) → used delivered; Meta numbers kept only as a tracking check
- ask_next: Which stage between session and delivery lost the 221 orders?
- confidence: high because all four sources cover the same 28 days in one timezone
```

## 4. Step 2 — funnel-decomposition

Delivered orders = sessions × (placed ÷ sessions) × (confirmed ÷ placed) × (delivered ÷ confirmed).
Share of the change = ln(Nov ÷ Oct of the lever) ÷ ln(701 ÷ 922), with ln(701 ÷ 922) = −0.2740.

| Lever | Oct | Nov | ln(Nov ÷ Oct) | Share | ≈ orders |
|---|---|---|---|---|---|
| Sessions | 48,000 | 47,000 | −0.0211 | 7.7% | −17 |
| Placed ÷ sessions | 3.00% | 3.00% | 0.0000 | 0.0% | 0 |
| Confirmed ÷ placed | 80.0% | 70.0% | −0.1335 | 48.7% | −108 |
| Delivered ÷ confirmed | 80.0% | 71.0% | −0.1195 | 43.6% | −96 |
| **Total** | 922 | 701 | −0.2740 | 100% | −221 |

(≈ orders = share × −221; rounded.) Two levers pass the 25% line: confirmation and delivery. Cut by ad (Table B): Ad A confirms 488 ÷ 610 = 80.0% (same as October); Ad B confirms 499 ÷ 800 = 62.4%.

```text
### HANDOFF · step 3/5 · funnel-decomposition → mena-ads
- findings:
  - F4 [confirmed by data] 92% of the drop is after the order is placed: confirmation 48.7% + delivery 43.6% of the change. Traffic 7.7%, page conversion 0%.
  - F5 [confirmed by data] The confirmation drop is in Ad B's orders: Ad B 62.4% (499 ÷ 800) vs Ad A 80.0% (488 ÷ 610), and Ad A = October's 80.0%.
  - F6 [supported (partial data)] 58 of 141 refusals with a reason (41.1%) say "price different from what I saw". Ad B shows "50% off" and no price.
  - F7 [hypothesis — verify with the courier ↔ order-ID join] The delivery drop comes from the same Ad B orders. Can't be cut by ad yet.
- numbers: if Ad B confirmed at Ad A's 80.0%: 800 × 0.80 − 499 = +141 confirmed ≈ +100 delivered at Nov's 71.0% delivery rate [assumption: same delivery rate]
- open_gaps:
  - delivery rate by ad · blocks F7 · cheapest fix: join courier tracking no. → order no. (one sheet formula)
- conflicts: none
- ask_next: Does Ad B set a price expectation that the confirmation call and the doorstep can't meet — and what should it say instead?
- do_not_redo: the decomposition; the cut by ad
- confidence: medium because the cause (price expectation) is partly inferred; the location of the drop (Ad B, after placing) is measured
```

## 5. Step 3 — mena-ads (review of Ad B, with the diagnosis)

- **Hook:** «خصم 50% لفترة محدودة 🔥» stops the scroll — and placed orders held up (3.00% of sessions), so the hook works.
- **Offer clarity — the problem:** no price, no "was" price. A customer imagines her own price; the confirmation call says 890 EGP. This fits F5 and F6. COD lens: the ad created an expectation the call and the doorstep can't meet.
- **Policy and law:** «خصم 50%» is only allowed if 1,780 EGP was a real past price (context file, compliance). `[needs data]` — the owner must confirm; if it wasn't, the ad must change regardless of the test.
- **Voice:** «لفترة محدودة» with no end date reads as fake urgency; not in the brand words. «افتحي وعايني قبل ما تدفعي» (a brand phrase) is missing.

Rewrites (Egyptian, for the test):

1. «قطّاعة الخضار بـ 890 جنيه — افتحي الكرتونة وعايني قبل ما تدفعي. توصيل مجاني القاهرة والجيزة.»
2. «بـ 890 جنيه بدل 1,780» *(only if 1,780 was a real price)* «— وتدفعي لما تستلمي وتجرّبي.»

```text
### HANDOFF · step 4/5 · mena-ads → experiment-coach
- findings:
  - F8 [supported (partial data)] Ad B's missing price is the most likely reason its orders confirm at 62.4%: consistent with F5 and F6; not yet proven as cause.
  - F9 [needs data] Whether "50% off" is a real discount (compliance risk if not).
- numbers: Ad B ≈ 29.6 placed orders/day (800 ÷ 27 days, 2–28 Nov)
- open_gaps: the 1,780 EGP "was" price — owner to confirm
- ask_next: Design one test that proves or kills "showing the price raises Ad B's confirmation rate" without losing placed orders.
- do_not_redo: the two rewrites above
- confidence: medium
```

## 6. Step 4 — experiment-coach

Test: Ad B (no price) vs Ad B v2 (rewrite 1, price shown), 50/50 budget, same audience, 4 full weeks.

```bash
python3 skills/experiment-coach/scripts/exp_calc.py ab --baseline 0.624 --mde 0.10 --daily-visitors 30
# → 344 placed orders PER ARM, 688 total; at 30/day: 23 days → run 4 full weeks
```

- **Primary metric:** confirmed ÷ placed for orders from each version (fast to read).
- **Guardrail:** placed ÷ sessions (showing the price may cut orders); stop if v2 falls below 2.5% for 7 days. *(2.5% is a judgement line set with the owner, not a benchmark.)*
- **Business check:** ad cost per **delivered** order — the context file's revenue stage — vs October's 130.15 EGP.

```text
### HANDOFF · step 5/5 · experiment-coach → final answer
- findings:
  - F10 [computed] 344 placed orders per arm (baseline 62.4%, detect +10 points, alpha 0.05, power 0.80) ≈ 23 days at 30/day → 4 weeks
- numbers: decision rule below
- open_gaps: margin per unit (for a profit pass line); courier ↔ order-ID join (to read delivery rate by version)
- ask_next: none
- confidence: medium — the test itself will settle F8
```

---

## 7. The final combined answer (what the user receives)

## الخلاصة: الإعلانات مش هي اللي وقعت — الطلبات اللي جاية من الإعلان الجديد (Ad B) بتتلغي في مكالمة التأكيد وعلى الباب، غالباً لأن الإعلان مش كاتب السعر.

### الأدلة
- النزول حقيقي: الطلبات المتسلّمة نزلت من 922 لـ 701 (−24.0%)، والإيراد المتسلّم نقص 143,650 جنيه (701 × 650 مقابل 922 × 650). **[مؤكد بالبيانات]**
- Meta شايف الدنيا ثابتة لأنه بيعدّ الطلبات المسجّلة، ودي نزلت 2.1% بس (1,440 → 1,410). التتبّع نفسه ما اتغيّرش: Purchases ÷ المسجّل = 96.9% و97.9%. **[مؤكد بالبيانات]**
- 92% من النزول بعد ما الطلب اتسجّل: التأكيد 48.7% من التغيير، والتسليم 43.6%، والزيارات 7.7%، ونسبة التحويل في الصفحة 0%. **[مؤكد بالبيانات]** (حساب النصيب: ln(الجديد ÷ القديم) لكل مرحلة ÷ ln(701 ÷ 922))
- طلبات Ad B بتتأكد 62.4% (499 ÷ 800)، وطلبات Ad A القديم 80.0% (488 ÷ 610) — نفس نسبة أكتوبر بالظبط. **[مؤكد بالبيانات]**
- 58 من 141 رفض ليهم سبب (41.1%) قالوا "السعر غير اللي شفته". **[مدعوم جزئياً]** — نص الرفض بس عنده سبب.

### المعنى
المشكلة مش في الإعلانات بتجيب ناس ولا في الصفحة: الناس بتطلب بنفس المعدل. المشكلة إن Ad B بيقول «خصم 50%» من غير سعر، فالعميلة بتتخيّل سعر، ومكالمة التأكيد بتقولها 890 فبتلغي، واللي عدّى التأكيد بيرفض على الباب. ده ارتباط قوي ومتسق، بس لسه مش سبب مثبت: ممكن جمهور Ad B نفسه مختلف. اللي يثبت السبب تجربة A/B على نفس الجمهور، الفرق الوحيد بينها هو ظهور السعر.

### حدود الثقة
- نسبة التسليم حسب الإعلان مش متقاسة (شيت الكورير مافيهوش رقم الطلب) → ممكن جزء من نزول التسليم يكون من شركة الشحن مش من الإعلان → أرخص حل: معادلة VLOOKUP من رقم الشحنة لرقم الطلب في الشيت.
- «خصم 50%» قانوني بس لو 1,780 كان سعر حقيقي قبل كده → لو مش حقيقي الإعلان لازم يتغيّر حتى من غير تجربة → محتاج تأكيدك.
- هامش الربح للقطعة مش في ملف السياق → عشان كده خط النجاح متربط بتكلفة أكتوبر (130.15 جنيه للطلب المتسلّم) مش بالربح.
- لو Ad B اتأكد بنسبة Ad A كنا هنكسب حوالي 100 طلب متسلّم في الشهر — ده **[افتراض]** إن نسبة التسليم تفضل 71.0%.

### الخطوة الجاية (الأسبوع ده)
شغّل Ad B قصاد نسخة فيها السعر («قطّاعة الخضار بـ 890 جنيه — افتحي الكرتونة وعايني قبل ما تدفعي»)، ميزانية 50/50، نفس الجمهور، 4 أسابيع كاملة (344 طلب مسجّل لكل نسخة).

> **لو** نسبة التأكيد في النسخة الجديدة ≥ 72% **وتكلفة الطلب المتسلّم** ≤ 130 جنيه في 4 أسابيع → وقّف Ad B القديم ونقل ميزانيته كلها للنسخة الجديدة.
> **لو** النسخة الجديدة ≤ 65% → السعر مش هو السبب: افتح شيت التأكيد واسأل `skills/cod-operations-analyst` عن أسباب الإلغاء.
> **في النص** → غيّر حاجة واحدة (ضيف «توصيل مجاني القاهرة والجيزة» في أول سطر) وعيد مرة واحدة.
> **وقف بدري** لو نسبة التحويل في الصفحة للنسخة الجديدة نزلت تحت 2.5% لمدة 7 أيام.

### Assets
- النسختين الجداد للإعلان (فوق، في خطوة mena-ads).
- كارت التجربة: الفرضية، المقياس، العينة، وقاعدة القرار (فوق، في خطوة experiment-coach).

<sub>Chain: growth-context → analytics-measurement → funnel-decomposition → mena-ads → experiment-coach · context: context/examples/cod-store.growth-context.md · host: Claude Code (skills installed) · DEMO DATA — fictional</sub>
