# Reference output — the full chain, from 40 reviews to a sized test

> **DEMO DATA — fictional, for learning.** Built from [data/reviews.csv](data/reviews.csv), [data/current-ad.md](data/current-ad.md) and [data/product-page.md](data/product-page.md). Every quote ID below exists in `reviews.csv` with exactly that text; [tests/test_path_voc.py](../../tests/test_path_voc.py) checks it. The two command outputs are pasted exactly as they ran.

**Next step in one line:** let customers open the box before they pay, say so on the product page and in the ad, and A/B test it on delivered orders per session for 5 weeks.

## Link 1 — Evidence

First pass with the tagger (from the repo root):

```bash
python3 skills/customer-research/scripts/voc_tag.py paths/voc-to-ad-and-page/data/reviews.csv
```

Output, unedited:

```text
# VOC TAG — keyword first pass (read and correct before you rely on it)

rows: 40 · tagged: 36 · untagged: 4 · dictionary: built-in (references/tags.json)
share = rows with the tag ÷ all rows; one row can carry several tags.

## OBJECTIONS

| tag | count | share | avg rating (rated rows) | segments | quote IDs | sample quote |
|---|---|---|---|---|---|---|
| trust | 9 | 22.5% | 1.0 (n=1) | neck_pain 5, office_worker 3, gift_buyer 1 | R-001, R-006, R-008, R-011, R-012, R-019, R-023, R-033, R-040 | R-001 «هي دي ميموري فوم أصلي ولا تقليد؟ شكلها في الإعلان حلو بس خايف» |
| payment_cod | 5 | 12.5% | — | office_worker 2, neck_pain 2, gift_buyer 1 | R-003, R-006, R-016, R-025, R-028 | R-003 «ينفع أفتح الطرد وأشوفها قبل ما أدفع للمندوب؟» |
| price | 5 | 12.5% | — | neck_pain 3, office_worker 2 | R-004, R-008, R-014, R-017, R-021 (check negation: R-021) | R-004 «650 جنيه كتير عليها، في الصيدلية في مخدة طبية بأقل» |
| size_fit | 4 | 10.0% | 2.3 (n=3) | neck_pain 3, gift_buyer 1 | R-010, R-020, R-027, R-036 | R-010 «هي عالية شوية عليا؟ أنا بنام على جنبي» |
| delivery | 3 | 7.5% | 2.0 (n=2) | office_worker 2, neck_pain 1 | R-005, R-013, R-025 | R-005 «الطلب اتأخر 9 أيام والمندوب مكانش بيرد» |
| support | 3 | 7.5% | 1.7 (n=3) | office_worker 2, gift_buyer 1 | R-013, R-020, R-029 | R-013 «Delivery was late by a week and nobody answered on WhatsApp» |
| quality | 2 | 5.0% | 2.0 (n=2) | neck_pain 1, office_worker 1 | R-018, R-029 | R-018 «كويسة بس ريحتها كانت قوية أول يومين» |
| returns | 2 | 5.0% | 2.0 (n=1) | gift_buyer 2 | R-020, R-037 | R-020 «طلبت استبدال عشان طلعت عالية على والدي ومحدش رد عليا لحد دلوقتي» |

## MOTIVES

| tag | count | share | avg rating (rated rows) | segments | quote IDs | sample quote |
|---|---|---|---|---|---|---|
| comfort_sleep | 6 | 15.0% | 4.2 (n=5) | neck_pain 4, gift_buyer 2 | R-002, R-007, R-010, R-024, R-031, R-036 (check negation: R-036) | R-002 «رقبتي كانت بتوجعني كل يوم الصبح، من أسبوع بنام عليها والوجع خف» |
| pain_relief | 6 | 15.0% | 4.8 (n=5) | neck_pain 4, office_worker 2 | R-002, R-009, R-015, R-021, R-031, R-038 (check negation: R-015) | R-002 «رقبتي كانت بتوجعني كل يوم الصبح، من أسبوع بنام عليها والوجع خف» |
| gift | 4 | 10.0% | 4.3 (n=3) | gift_buyer 4 | R-007, R-012, R-024, R-034 | R-007 «جبتها هدية لماما وعجبتها جدًا، بتقول نومها اتحسن» |
| looks | 2 | 5.0% | 4.0 (n=1) | office_worker 1, gift_buyer 1 | R-033, R-034 | R-033 «Looks nice but I've been scammed before by pages like this» |
| recommendation | 2 | 5.0% | 5.0 (n=1) | office_worker 2 | R-019, R-022 | R-019 «شفتها على تيك توك، حد جربها بجد ولا كله إعلانات؟» |
| value | 2 | 5.0% | 5.0 (n=2) | neck_pain 1, office_worker 1 | R-015, R-038 | R-015 «تستاهل كل جنيه، أول مرة أصحى من غير صداع» |

## ALTERNATIVES

| tag | count | share | avg rating (rated rows) | segments | quote IDs | sample quote |
|---|---|---|---|---|---|---|
| pharmacy_store | 2 | 5.0% | — | neck_pain 2 | R-004, R-040 | R-004 «650 جنيه كتير عليها، في الصيدلية في مخدة طبية بأقل» |
| keep_current | 1 | 2.5% | — | office_worker 1 | R-026 | R-026 «عندي مخدتي القديمة وشغالة، ليه أغيرها؟» |
| marketplaces | 1 | 2.5% | — | office_worker 1 | R-008 | R-008 «Is this legit? Same pillow is on Amazon for half the price» |

## TOP OBJECTION
trust (Trust / is it real · الثقة / هل هو حقيقي): 9 of 40 rows (22.5%)
- supporting IDs: R-001, R-006, R-008, R-011, R-012, R-019, R-023, R-033, R-040
- segments: neck_pain 5, office_worker 3, gift_buyer 1 → most affected: neck_pain
- appears in the same rows as: payment_cod (1), price (1)
- sample: R-001 «هي دي ميموري فوم أصلي ولا تقليد؟ شكلها في الإعلان حلو بس خايف»

## READ BY HAND
Untagged rows (4) — the dictionary missed these; read each one:
- R-030 [whatsapp] «التوصيل للإسكندرية بياخد قد إيه؟»
- R-032 [fb_comment] «فيه ألوان تانية غير الرمادي؟»
- R-035 [whatsapp] «عندكم فرع أشوفها فيه قبل ما أطلب؟»
- R-039 [courier_note] «رفض الاستلام: العميل مكانش موجود والتليفون مقفول»
Possible negation (3) — every hit follows مش / not / ما…; the tag may be wrong:
- R-015 → pain_relief «تستاهل كل جنيه، أول مرة أصحى من غير صداع»
- R-021 → price «مش غالي خالص لو بتحل وجع الرقبة فعلًا»
- R-036 → comfort_sleep «دفعت 650 وبعد أسبوع حسيت إنها واطية ومش مريحة»

Keyword first pass. Read the tagged, untagged and possible-negation rows and correct the tags before drawing conclusions.
```

**After reading every row** (the script is a first pass; these are the corrections):

| Row | Script tag | Corrected | Why |
|---|---|---|---|
| R-035 | untagged | trust | Wants to see the pillow before ordering: same doubt as the trust rows |
| R-030 | untagged | delivery (question) | Asks how long delivery takes; a pre-purchase question, not a delay |
| R-021 | price | removed (motive: value) | «مش غالي خالص…» is praise; the negation flag was right |
| R-015 | pain_relief (negation flag) | kept | «من غير صداع» means *without* a headache: a real pain-relief motive |
| R-036 | comfort_sleep | removed (complaint: size_fit) | «ومش مريحة» is a complaint |
| R-010 | comfort_sleep | removed | A question about sleeping on the side, not a reason to buy |
| R-025 | delivery | removed (stays payment_cod) | The courier refused to let the customer open the box; no delay |
| R-032, R-039 | untagged | other | Colour question; customer unreachable |

Corrected objection table (denominator: all 40 rows):

| Objection | Script | After reading | Share | Segments (after reading) | Quote IDs |
|---|---|---|---|---|---|
| trust | 9 | **10** | 25.0% | neck_pain 5, office_worker 4, gift_buyer 1 | R-001, R-006, R-008, R-011, R-012, R-019, R-023, R-033, R-035, R-040 |
| payment_cod | 5 | 5 | 12.5% | office_worker 2, neck_pain 2, gift_buyer 1 | R-003, R-006, R-016, R-025, R-028 |
| price | 5 | 4 | 10.0% | neck_pain 2, office_worker 2 | R-004, R-008, R-014, R-017 |
| size_fit | 4 | 4 | 10.0% | neck_pain 3, gift_buyer 1 | R-010, R-020, R-027, R-036 |
| delivery | 3 | 3 | 7.5% | office_worker 2, neck_pain 1 | R-005, R-013, R-030 |
| support | 3 | 3 | 7.5% | office_worker 2, gift_buyer 1 | R-013, R-020, R-029 |

## Link 2 — Objection

**Trust: "will it really be what I saw in the ad?"** — 10 of 40 rows (25.0%) after reading. Label: **supported (partial data)** — clear across comments, WhatsApp, reviews and courier notes, but 40 rows is a small sample.

- R-001 «هي دي ميموري فوم أصلي ولا تقليد؟ شكلها في الإعلان حلو بس خايف»
- R-011 «اللي وصلني مش زي الصورة خالص، الخامة شكلها مضروب»
- R-008 «Is this legit? Same pillow is on Amazon for half the price»
- R-023 «هي ميموري فوم حقيقي؟ في صفحات بتبيع إسفنج عادي بنفس الشكل»

**The doubt shows up at the door.** Five rows ask to see the pillow before paying or ordering: R-003, R-006, R-025, R-028, R-035. Two of the four courier refusal notes are about exactly that:

- R-006 «رفض الاستلام: العميل قال عايز يفتح الأول ويتأكد إنها زي الصور»
- R-025 «رفض الاستلام: المندوب مسمحش بفتح الطرد»

**Most affected segment:** neck_pain has the most trust rows (5 of its 18 rows, 27.8%); office_worker is almost the same (4 of 15, 26.7%). Treat them as one audience for this change. gift_buyer is lower (1 of 7) — **hypothesis**, too few rows to say.

**What this does not prove:** that trust *causes* the refusals. Two courier notes are suggestive, not proof (**hypothesis — verify with the A/B test in Link 6** and with refusal reasons for all 239 refused orders).

Next objections, not part of this test: price (4 rows, often compared with the pharmacy or Amazon: R-004, R-008) and size/height (4 rows: R-010, R-027, R-036, R-020).

## Link 3 — Selling angle

**«افتحها وشوفها بعينك قبل ما تدفع جنيه»** — *Open it and see it with your own eyes before you pay a pound.*

It answers the customer's question in their own words: «عايز يفتح الأول ويتأكد إنها زي الصور» (R-006), «ينفع أفتح الطرد وأشوفها قبل ما أدفع للمندوب؟» (R-003), «open the box first» (R-028). For a doubt about the photos, the strongest proof is the product itself in the customer's hands, at no risk.

**Offer change it needs — proposal, confirm cost and feasibility with operations:** open-box delivery: the courier waits while the customer opens the parcel; if it doesn't match the photos, the customer hands it back and pays nothing. Courier fee or extra waiting time per order: `[needs data]`. Note R-025: today the courier refuses to allow opening, so nothing below may run until this is agreed with the courier.

## Link 4 — Ad copy

**Runs only after the courier enables open-box for these orders.** Drop «الكمية محدودة» from the current ad: there is no evidence of limited stock, and fake scarcity feeds the exact doubt we are answering. Creative brief and variations: [mena-ads](../../skills/mena-ads/SKILL.md) (`copy`, `creative`).

**Egyptian Arabic**

- Primary text: خايف تطلع مش زي الصور؟ حقك. مخدة Nomi بتوصلك لحد البيت، تفتح الطرد قدام المندوب، تشوفها وتدوس عليها بإيدك. لو مش زي اللي شفته، رجّعها معاه ومتدفعش ولا جنيه.
- Headline: افتحها الأول.. وبعدين ادفع
- Description: الدفع عند الاستلام لكل المحافظات
- Creative: unedited phone video of a real parcel being opened, the pillow pressed by hand and slowly rising back (answers R-023 too).

**English**

- Primary text: Worried it won't look like the photos? Fair. Open the box in front of the courier, see it, press it. Not what you saw? Hand it back and pay nothing.
- Headline: Open it first. Pay after.
- Description: Cash on delivery, all governorates.

## Link 5 — Page edit

Section: **Payment and delivery** in [data/product-page.md](data/product-page.md), moved up to sit directly under the price and the order button (the doubt comes before the click, R-003, R-035). Full page review: [cro-audit](../../skills/cro-audit/SKILL.md).

**Before**

> الدفع عند الاستلام متاح لكل المحافظات. التوصيل من 3 لـ 5 أيام عمل.

**After**

> **افتح الطرد قبل ما تدفع.** المندوب هيستنى لحد ما تفتح وتشوف المخدة بنفسك. لو مش زي الصور، رجّعها معاه ومتدفعش حاجة.
> الدفع عند الاستلام متاح لكل المحافظات. التوصيل من 3 لـ 5 أيام عمل.

Same line in the WhatsApp order-confirmation message, so the promise reaches the customer again before the courier arrives. Not in this test (next): an FAQ answer to «هي Memory Foam حقيقي؟» with the foam spec `[needs data: density from the supplier]`, and showing 1–3 star reviews with replies.

## Link 6 — Test card

| Field | Value |
|---|---|
| **Hypothesis** | Because 10 of 40 rows doubt the pillow matches the photos (Link 2) and 2 of 4 courier refusal notes are about checking before paying (R-006, R-025), promising and honouring open-box delivery will raise delivered orders per product-page session. |
| **Change (one)** | Variant B: the open-box block on the page (Link 5) + the same line in the confirmation message + open-box allowed at the door. A: page as today. |
| **Split** | 50/50 by session with the store's A/B tool; every order carries its variant tag so the courier knows which orders may be opened. Check the split with `exp_calc.py srm` before reading results. |
| **Primary metric** | Delivered and paid orders ÷ product-page sessions (COD: placed orders that get refused don't count). Baseline 551 ÷ 27,000 = **2.04%** (30 days, [product-page.md](data/product-page.md)). |
| **Minimum detectable effect** | +25% relative (2.04% → 2.55%). `[assumption]`: replace with the lift that covers the courier's open-box cost once that fee is known. |
| **Guardrail** | Refused-at-the-door share of shipped orders in B must not exceed A by more than 5 points (baseline 239 ÷ 790 = 30.3%). Also watch placed orders per session: if B is lower, the promise is scaring people off. |
| **Decision rule (written before the test)** | If B's delivered-per-session beats A with the 95% interval above zero (`exp_calc.py significance`) after 13,532 sessions per arm and the guardrail holds → keep open-box for all orders and roll out the ad in Link 4. If B is at or below A → revert. In between (B ahead but the interval includes zero) → one change (add the unedited video to the page), rerun once. |
| **Duration** | 31 days of traffic → 5 full weeks, then wait 10 more days so the last orders are delivered or refused before reading. |

Sample size, as run (from the repo root):

```bash
python3 skills/experiment-coach/scripts/exp_calc.py ab --baseline 0.0204 --mde 25 --relative --daily-visitors 900
```

```text
A/B SAMPLE SIZE (two-sided, two arms, equal split)
  baseline 2.04% → variant 2.55% (detecting a 0.51-point absolute change)
  alpha 0.05, power 0.8 → 13,532 visitors PER ARM, 27,064 total
  at 900 eligible visitors/day: 31 days → run 5 full week(s) to cover weekday cycles
```

Skills used: [customer-research](../../skills/customer-research/SKILL.md) (`voc`, `apply`) → [mena-ads](../../skills/mena-ads/SKILL.md) → [cro-audit](../../skills/cro-audit/SKILL.md) → [experiment-coach](../../skills/experiment-coach/SKILL.md).
