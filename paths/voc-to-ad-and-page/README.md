# من صوت العميل للإعلان والصفحة · From customer voice to ad and page

> Path 2 of Growth Marketing OS. Take what your customers already wrote (reviews, comments, WhatsApp questions, courier refusal notes), find the objection that costs you the most orders, and turn it into one offer change, one ad, one product-page edit and one sized A/B test. Every step points back to the quote IDs it rests on.

**By [Mahmoud Omar](https://mahmoudomar.com)** · part of [Growth Marketing OS](../../README.md) · MIT

<div dir="rtl">

## في دقيقة

**المسار ده بيعمل إيه؟** بتديله كلام عملائك في ملف CSV، وإعلانك الحالي، ونص صفحة المنتج. بيطلعلك:

1. **جدول أدلة:** كل اعتراض ودافع وبديل، بعدد الصفوف والنسبة والشرائح، وكل رقم مربوط بـ IDs الريفيوهات.
2. **الاعتراض الأول** بالاقتباسات بتاعته والشريحة الأكتر تأثرًا.
3. **زاوية بيع** بترد على الاعتراض بكلام العميل نفسه.
4. **نص إعلان** بالمصري وبالإنجليزي.
5. **تعديل في صفحة المنتج:** النص قبل وبعد.
6. **كارت اختبار:** الفرضية، والمقياس الأساسي، والحماية، وقاعدة القرار، وحجم العينة محسوب فعلًا.

**مفيش أرقام مخترعة:** الأرقام كلها من ملفاتك أو محسوبة بالـ scripts، وأي حاجة ناقصة بتتكتب `[needs data]`.

</div>

## Starter: copy these 3 files and replace them with yours

| File | What to put in it |
|---|---|
| [data/reviews.csv](data/reviews.csv) | One customer statement per row: `id, source, text` (+ optional `rating, segment, date`). Mix sources: ad comments, WhatsApp questions, 1–3 star reviews, courier refusal reasons. Keep the dialect as written. Lines starting with `#` are comments. |
| [data/current-ad.md](data/current-ad.md) | Your running ad, word for word: primary text, headline, CTA, what the creative shows. |
| [data/product-page.md](data/product-page.md) | Your product page text by section, plus last-30-days numbers: sessions, orders placed, shipped, delivered, refused. |

The three files here are **DEMO DATA — fictional** (a made-up COD pillow, «Nomi», in Egypt). See what the finished chain looks like in [reference-output.md](reference-output.md).

## Run it in Claude Code

Install the plugins once (customer-research, mena-ads, cro-offers, experiment-coach, or `growth-os` for everything), put your three files in `data/`, then paste:

```text
Run Path 2 "voc-to-ad-and-page" on the files in paths/voc-to-ad-and-page/data/.
1. Run: python3 skills/customer-research/scripts/voc_tag.py paths/voc-to-ad-and-page/data/reviews.csv
   Paste the output unedited, then read every untagged and possible-negation row and give a corrected table (script count vs after reading).
2. Use customer-research `apply`: top objection with every quote ID, 2–4 verbatim quotes, the most affected segment, and a label (confirmed / supported / hypothesis).
3. Selling angle in the customers' own words, and the one offer change it needs (mark it a proposal if it costs money or needs operations).
4. Ad copy with mena-ads in my dialect and in English, only claims that are true today; say what must be true before it runs.
5. The product-page edit as exact before/after text for one section (use cro-audit if the page needs more).
6. A test card with experiment-coach: hypothesis, primary metric (delivered orders per session if I sell COD), guardrail, decision rule, and the sample size from
   python3 skills/experiment-coach/scripts/exp_calc.py ab --baseline <my rate> --mde <relative %> --relative --daily-visitors <my daily sessions>
   Paste the real command and output. No invented numbers; anything missing is [needs data].
Write the result to paths/voc-to-ad-and-page/my-output.md with the headings "Link 1 — Evidence" to "Link 6 — Test card".
```

## Run it in any chat (ChatGPT, Gemini, Claude.ai) without code

Paste the three files' contents after this prompt:

```text
You are a customer researcher for a store in [country]. Below are customer statements (each with an ID), my current ad and my product page.
1. Tag each statement: objections (price, trust, delivery, quality, size/fit, payment/COD, support, returns), motives, alternatives. Show a table: tag, count, share of all rows, segments, quote IDs, one verbatim quote with its ID. Tagging is a first pass: re-read and correct it, and say what you changed.
2. Name the top objection with all its quote IDs and the segment it hurts most. Label it confirmed / supported / hypothesis.
3. Give one selling angle in the customers' words and the one offer change it needs.
4. Write the ad in [dialect] and English. Only claims that are true today.
5. Rewrite one section of my product page: exact before/after text.
6. Write a test card: hypothesis, primary metric, guardrail, decision rule. For the sample size, show the two-proportion formula and every step with my numbers. Never invent numbers or testimonials; write [needs data] when something is missing.
```

## Skills used

| Step | Skill | What it does here |
|---|---|---|
| 1–3 | [customer-research](../../skills/customer-research/SKILL.md) | `voc` evidence table with the tagger [voc_tag.py](../../skills/customer-research/scripts/voc_tag.py), then `apply` |
| 4 | [mena-ads](../../skills/mena-ads/SKILL.md) | Ad copy and creative in the right dialect ([creative-system](../../skills/mena-ads/references/creative-system.md)) |
| 5 | [cro-audit](../../skills/cro-audit/SKILL.md) | The page edit, and a full page audit if needed |
| 6 | [experiment-coach](../../skills/experiment-coach/SKILL.md) | Test card and sample size with [exp_calc.py](../../skills/experiment-coach/scripts/exp_calc.py) |

## Checks

[tests/test_path_voc.py](../../tests/test_path_voc.py) checks that every quote ID in [reference-output.md](reference-output.md) exists in `reviews.csv` with that exact text, that the chain has all six links, and that the pasted command outputs match a fresh run.

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
