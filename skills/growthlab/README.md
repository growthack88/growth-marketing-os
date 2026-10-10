# GrowthLab · مختبر محاكاة الإطلاق والنمو

> Rehearse a launch, message, offer, price, channel, referral or retention move on synthetic customers built from your own research — then leave with an experiment for the real market. Works in Claude, ChatGPT, Gemini or any chat AI, on your own account.

**By [Mahmoud Omar](https://mahmoudomar.com)** · part of [Growth Marketing OS](../../README.md) · MIT

---

## العربي — في دقيقة

**ده إيه؟** بروفة لإطلاقك قبل ما تصرف على السوق الحقيقي. بتدّي الـ AI بتاعك معلومات منتجك وسوقك ومنافسيك، وكلام عملاءك الحقيقي لو عندك، فيبني **عملاء افتراضيين**: شرائح عملاء، وصاحب قرار الشراء، ومؤثر، ومنافس. بعدها يعرض عليهم نسختين (A وB) **مفيش بينهم غير فرق واحد بس**، زي الرسالة أو السعر أو العرض أو القناة، ويقولك مين اعترض وليه، والاعتراض ده جاي منين. وفي الآخر يطلعلك **خطة تجربة جاهزة** تنفذها في السوق الحقيقي.

**مين يستفيد؟**
- مؤسس قبل الإطلاق، محتار بين رسالتين أو سعرين.
- فريق ماركتنج عايز يعرف الاعتراضات قبل ما يصرف على الإعلانات.
- استشاري عايز يعمل جلسة مع عميل ويطلع منها بخطة تجارب.

**بيكلف كام؟** ولا حاجة إضافية. بيشتغل جوه الشات بتاعك على اشتراكك أنت في Claude أو ChatGPT أو Gemini، ومفيش أي API ولا تطبيق.

**المهم يكون واضح:** دي **مش توقعات**. مش هيقولك "هتجيب 12% تحويل"، لأن الرقم ده هيبقى كذب. اللي هيطلعلك **فرضيات** تستاهل تختبرها، والحكم النهائي للسوق.

**تستخدمه إزاي؟**

| اكتب | أو قول | هتاخد |
|---|---|---|
| `start` | "عايز أجرب إطلاق منتجي" | أسئلة عن مشروعك، وبعدها ملخص المشروع وجدول الأدلة |
| `personas` | "ابني العملاء الافتراضيين" | كروت الشخصيات، وكل صفة مكتوب مصدرها |
| `simulate` | "جرّب الرسالة دي مقابل دي" | تفاعلات الشخصيات جولة بجولة |
| `compare` | "قارن النتيجة" | A مقابل B: الاعتراضات وأسبابها ومصادرها |
| `experiment` | "حوّلها لتجربة" | خطة تجربة جاهزة لسجل التجارب |
| `quick` | "نسخة سريعة" | كل اللي فوق في رد واحد |
| `rerun` | "أعد المحاكاة" | اختبار ثبات: إيه اللي اتكرر وإيه اللي اتغير |

**أسهل طريقة تبدأ بيها، من غير أي تثبيت:** افتح أي شات AI بيقدر يفتح روابط، زي ChatGPT أو Gemini أو Claude، وابعتله:

```
اقرأ https://raw.githubusercontent.com/growthack88/growth-marketing-os/main/prompts/growth/growthlab-launch-simulator.md ونفّذ البرومبت اللي جوه الكود، وابدأ معايا.
```

ولو الـ AI بتاعك مبيفتحش روابط: افتح [صفحة البرومبت](../../prompts/growth/growthlab-launch-simulator.md)، وانسخ البلوك اللي فيها، والصقه في الشات.

---

## Install: pick your AI

### 0 · No install — by link or copy-paste (any AI)

Send this to any AI that can open web pages:

```
Read https://raw.githubusercontent.com/growthack88/growth-marketing-os/main/prompts/growth/growthlab-launch-simulator.md and follow the prompt inside the code block. Then start with me.
```

Or copy the prompt block from [growthlab-launch-simulator.md](../../prompts/growth/growthlab-launch-simulator.md) into a new chat. Same method, one file, no commands.

### 1 · Claude Code — plugin, two commands

```bash
/plugin marketplace add growthack88/growth-marketing-os
```

```bash
/plugin install growthlab@growth-marketing-os
```

Then type `/growthlab:growthlab start`, or just say "simulate my launch" / "جرّب إطلاق منتجي".

Manual install (gives the short `/growthlab` command):

```bash
git clone https://github.com/growthack88/growth-marketing-os.git
```

```bash
./growth-marketing-os/skills/growthlab/install.sh
```

### 2 · Claude app (claude.ai, Desktop)

1. `./skills/growthlab/install.sh --zip` builds `growthlab.zip` (with a description short enough for the app).
2. **Settings → Capabilities →** turn on code execution and file creation.
3. **Customize → Skills → + → Create skill → Upload a skill** → `growthlab.zip` → switch it on.
4. Say "simulate my launch" and paste or attach your research.

No skills on your plan? Create a **Project**, paste [SKILL.md](SKILL.md) into the project instructions and upload the `references/` files as project knowledge.

### 3 · ChatGPT

- **Business / Enterprise / Edu:** Plugins → Skills → Create → Upload `growthlab.zip`.
- **Personal accounts:** create a **Project**, paste the prompt block from [growthlab-launch-simulator.md](../../prompts/growth/growthlab-launch-simulator.md) into the project instructions, and (optional) add the `references/` files as project files for the detailed rules.

### 4 · Gemini, Copilot, Perplexity, any chat AI

- **Gemini:** Gems → New Gem → paste the prompt block as instructions; add the `references/` files under Knowledge.
- **Gemini CLI, Codex, Cursor, OpenCode:** `./skills/growthlab/install.sh --dir <that tool's skills folder>`.

---

## What's inside

```
growthlab/
├── SKILL.md                         commands, core rules, output contract, hand-offs
├── install.sh                       Claude Code / any skills folder / zip for the Claude app
└── references/
    ├── intake-and-evidence.md       intake questions, verbatim evidence extraction, [S]/[U]/[A] tiers
    ├── personas.md                  role mix, activity levels, persona cards with cited traits
    ├── templates.md                 8 templates: launch, positioning, message, offer, pricing, channel, referral, retention
    ├── simulation.md                rounds, activation, reaction format, objection sources, bias guard, rerun
    └── compare-and-experiment.md    comparison tables, remedies, Experiment Log entry format
```

## What it will and won't do

| Will | Won't |
|---|---|
| Separate what your customers said `[S]`, what you said `[U]` and what the model guessed `[A]` | Present a guess as a customer quote |
| Keep everything equal except one factor | Compare two scenarios that differ in several things |
| Trace each objection to evidence, a competitor, another persona, the offer, or an assumption | Hide that most of a result is assumption |
| Write a real-market experiment with blank thresholds for you to set | Give conversion rates, revenue forecasts or confidence scores |

**Limits:** the personas are simulated by one model in one chat, so they can be more coherent and more agreeable than real people, and results can shift between runs — use `rerun`. Long runs (12 personas × 4 rounds) can hit the chat's answer length; the skill caps the panel for that reason. Pasted research goes to whatever AI provider you use; remove personal details first.

## Hand-offs in Growth Marketing OS

[Experiment Log](../../templates/EXPERIMENT_LOG_TEMPLATE.md) → [Growth Experiment Designer](../../prompts/growth/growth-experiment-designer.md) → [A/B Testing skill](../community/ab-testing/SKILL.md) → [Pre-Launch Validation Playbook](../../playbooks/pre-launch-validation-playbook.md) → [Campaign Postmortem](../../prompts/paid-ads/campaign-postmortem.md).

## Credits

Original to Growth Marketing OS (MIT). The idea of rehearsing decisions with a population of LLM agents that react to each other is inspired by [MiroFish](https://github.com/666ghj/MiroFish) (AGPL-3.0); no MiroFish code or text is included.
