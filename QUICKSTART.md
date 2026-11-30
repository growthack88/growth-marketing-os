# Quick Start · البداية السريعة

Your first result in about five minutes, on ready demo data. Then swap in your own files.

<div dir="rtl">

## بالعربي

### ١. من غير ما تثبّت حاجة (أي جهاز عليه Python 3)

```bash
git clone https://github.com/growthack88/growth-marketing-os.git
cd growth-marketing-os
bash paths/sales-drop/run.sh
```

ده بيشغّل مسار «المبيعات نزلت ليه؟» على بيانات تجريبية: يراجع جودة القياس الأول، وبعدين يفكّك التغيّر بين الزيارات والتحويل ومتوسط الطلب والتسليم. التقرير بيطلع في `paths/sales-drop/outputs/report.md`. علشان تشغّله على متجرك، حط ملفاتك مكان ملفات `paths/sales-drop/data/` بنفس الأعمدة.

### ٢. في Claude Code (الأسهل للاستخدام اليومي)

```text
/plugin marketplace add growthack88/growth-marketing-os
/plugin install growth-os@growth-marketing-os
```

انسخ ملف السياق لمشروعك واملاه مرة واحدة (أو اطلب من Claude يملاه معاك):

```bash
cp context/growth-context.template.md growth-context.md
```

وبعدين اسأل بكلامك:

```text
مبيعاتي نزلت الأسبوعين اللي فاتوا. الملفات في paths/sales-drop/data. قولي السبب وأول حاجة أتأكد منها.
```

Growth Strategist هيختار الـ skills المناسبة بالترتيب ويطلعلك إجابة واحدة: الأدلة، التفسير، حدود الثقة، والخطوة الجاية.

### ٣. في ChatGPT أو Gemini أو أي شات

الشات ده مش بيشغّل skills. افتح [الوضع اليدوي](skills/growth-strategist/references/manual-mode.md)، وانسخ الـ Prompt بتاع الخطوة، والصق معاه ملف السياق وبياناتك.

### ٤. الأدوات التفاعلية (من غير تثبيت)

افتح [`tools/index.html`](tools/index.html) في المتصفح: تحدي «لو دي فلوسك؟»، حاسبة «فاضل كام من الأوردر؟»، و«خصم ولا شحن مجاني ولا Bundle؟». الأرقام الجاهزة تعليمية؛ حط أرقامك.

</div>

## In English

### 1. No install (any machine with Python 3)

```bash
git clone https://github.com/growthack88/growth-marketing-os.git
cd growth-marketing-os
bash paths/sales-drop/run.sh
```

This runs the "why did sales drop?" path on demo data: measurement quality first, then a decomposition into traffic, conversion, order value and delivery. The report lands in `paths/sales-drop/outputs/report.md`. Replace the files in `paths/sales-drop/data/` with yours (same columns) to run it on your store.

### 2. In Claude Code

```text
/plugin marketplace add growthack88/growth-marketing-os
/plugin install growth-os@growth-marketing-os
```

Copy the shared context file into your project and fill it once (or ask Claude to fill it with you):

```bash
cp context/growth-context.template.md growth-context.md
```

Then ask in your own words:

```text
Sales dropped over the last two weeks. The files are in paths/sales-drop/data. Tell me the most likely cause and the first thing to check.
```

The Growth Strategist picks the skills, runs them in order and returns one answer: evidence, interpretation, confidence limits and the next step. Prefer one area only? Install a single plugin instead, e.g. `/plugin install cro-offers@growth-marketing-os`.

### 3. In ChatGPT, Gemini or any chat

These hosts don't run skills. Open [manual mode](skills/growth-strategist/references/manual-mode.md), copy the prompt for the step you need and paste it with your context file and data.

### 4. Interactive tools (no install)

Open [`tools/index.html`](tools/index.html) in a browser. Every tool works offline; demo numbers are educational.

## Try all three paths

| Path | Command | Reference output |
|---|---|---|
| Why did sales drop? | `bash paths/sales-drop/run.sh` | [reference-output.md](paths/sales-drop/reference-output.md) |
| Customer voice → ad → page | `python3 skills/customer-research/scripts/voc_tag.py paths/voc-to-ad-and-page/data/reviews.csv` | [reference-output.md](paths/voc-to-ad-and-page/reference-output.md) |
| Weekly growth meeting | see [the path README](paths/weekly-growth-meeting/README.md) | [week-1](paths/weekly-growth-meeting/outputs/week-1.md) → [week-2](paths/weekly-growth-meeting/outputs/week-2.md) |

Run every check in the repo: `bash scripts/run_tests.sh`

---

📱 **Growth Hack Academy app — free on [App Store](https://apps.apple.com/app/id6833508421) · [Google Play](https://play.google.com/store/apps/details?id=com.growthhackacademy.app)**: tracks, lessons and tools to learn growth on your phone.
<p dir="rtl">📱 حمّل تطبيق Growth Hack Academy مجانًا على <a href="https://apps.apple.com/app/id6833508421">App Store</a> و<a href="https://play.google.com/store/apps/details?id=com.growthhackacademy.app">Google Play</a>: مسارات ودروس وأدوات تتعلّم بيها الـ Growth من موبايلك.</p>
