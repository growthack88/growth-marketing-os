# Simulation templates · قوالب المحاكاة

Used by `simulate` to set up scenario A (baseline) and scenario B (one factor changed).

Each template lists the fields that describe a scenario, the factor to vary by default, how to frame the situation for personas, and the metric the real experiment will target (a metric **name**, never a value).

| Template | Fields | Default factor | Framing for personas | Target metric (EN · AR) |
|---|---|---|---|---|
| **launch** · إطلاق منتج | message, offer, price, channel | message | A new product is launching in your market. | Launch-page signup / waitlist rate · معدل التسجيل في صفحة الإطلاق أو قائمة الانتظار |
| **positioning** · التموضع | positioning statement, message, channel | positioning | The company describes who it is for and why it is different. | Landing-page click-through to signup · النقر من صفحة الهبوط إلى التسجيل |
| **messaging** · الرسالة | message, channel, offer | message | You see this marketing message. | Ad / email click-through rate · معدل النقر على الإعلان أو البريد |
| **offer** · العرض | offer, price, message, channel | offer | You receive a commercial offer. | Offer acceptance (checkout start) rate · معدل قبول العرض |
| **pricing** · التسعير | price, offer, message, channel | price | You see the price and pricing model. | Pricing page → paid conversion · التحويل من صفحة الأسعار إلى الدفع |
| **acquisition** · قناة الاستحواذ | channel, message, offer | channel | This is how the product reaches you. | Cost per qualified signup by channel · تكلفة التسجيل المؤهل لكل قناة |
| **referral** · الإحالات | referral incentive, message, channel | incentive | You're an existing customer invited to refer others. | Referral invites sent per active customer · دعوات الإحالة لكل عميل نشط |
| **retention** · الاحتفاظ | retention intervention, message, channel, offer | intervention | You're an existing customer; the company tries to keep you active. | Week-4 retention of the treated cohort · الاحتفاظ في الأسبوع الرابع |

## Setup table (show before simulating)

| Field | A — `<label>` | B — `<label>` |
|---|---|---|
| Message | Dinner decided in 2 minutes. | Tried by 200 families in our beta: plan 5 healthy dinners a week. ← **only change** |
| Offer | 14-day free trial | same as A |
| Price | 99 EGP / month | same as A |
| Channel | Instagram ads | same as A |

Check before running:
- exactly **one** row differs → otherwise ask which one is the test;
- the changed value is concrete (real copy, a real number), not a description of copy;
- if a field is empty in both, leave it out rather than inventing it.

For `referral` and `retention`, all personas are treated as **existing customers**; competitor personas react as rivals trying to win those customers back.
