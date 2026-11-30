# Customer Research · أبحاث العملاء والسوق

> Turns reviews, comments, WhatsApp questions, courier notes and interviews into evidence you can act on: which objection costs you the most orders, which segment it hurts, what customers compare you with, and what to change in the offer, the ad and the page. Every conclusion links back to the quote ID it came from.

**By [Mahmoud Omar](https://mahmoudomar.com)** · part of [Growth Marketing OS](../../README.md) · MIT

<div dir="rtl">

**بتعمل إيه؟** بتقرا كلام عملائك (ريفيوهات، كومنتات، رسايل واتساب، ملاحظات المندوب) وتطلعلك جدول أدلة: كل اعتراض ودافع وبديل بعدده ونسبته والشرائح اللي بيأثر فيها، وكل سطر مربوط بالـ ID بتاع الكلام الأصلي. وبعدين تقولك تغيّر إيه في العرض والإعلان والصفحة، وتجهزلك الاختبار.

**بصراحة:** الـ script بيعمل أول فرز بالكلمات المفتاحية بس. مش بيفهم السخرية ولا النفي ولا الكلمات الجديدة، عشان كده الموديل بيقرا الصفوف ويصحح قبل أي استنتاج.

</div>

| Type a command | …or just say | You get |
|---|---|---|
| `/customer-research voc` | "حلل الريفيوهات دي" | Evidence table with quote IDs, top objection, rows to read by hand |
| `/customer-research motives` | "ليه الناس مش بتشتري؟" | Drivers, objections, alternatives, one Job to Be Done per segment |
| `/customer-research segments` | "مين العميل المثالي؟" | Segment table, ICP card for targeting and messaging, negative ICP |
| `/customer-research competitors` | "قارن عرضي بالمنافسين" | Sourced offer comparison, positioning gaps, pricing assumptions to test |
| `/customer-research apply` | "أغيّر إيه في العرض؟" | Objection → angle → ad → page edit → test card |

The tagger runs anywhere Python 3 runs, no installs:

```bash
python3 scripts/voc_tag.py examples/reviews-demo.csv
python3 scripts/voc_tag.py your-reviews.csv --json
python3 scripts/voc_tag.py selftest
```

Full instructions: [SKILL.md](SKILL.md). Worked example: [examples/](examples/voc-tag-output.md) and [Path 2 «من صوت العميل للإعلان والصفحة»](../../paths/voc-to-ad-and-page/README.md).
