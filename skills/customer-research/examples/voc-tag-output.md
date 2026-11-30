> Real output of `python3 scripts/voc_tag.py examples/reviews-demo.csv` (run from `skills/customer-research/`), pasted unedited. Input is DEMO DATA — fictional, for learning.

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
