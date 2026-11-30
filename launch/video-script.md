# Demo video script · Growth Marketing OS v2 (about 85 seconds)

Screen recording of the real build, no slides. Voice-over in Egyptian Arabic. Everything shown on screen comes from the repo as it is: run the commands live on a fresh clone, don't paste outputs. All data on screen is **DEMO DATA — fictional, for learning**; show that label once (shot 3).

**Before recording:** fresh `git clone`, terminal font large, a browser with `tools/if-it-were-your-money/index.html` open (from `file://`), `paths/sales-drop/outputs/report.md` open in a Markdown preview. Vertical 9:16 crop for Reels/Shorts, 16:9 for YouTube and LinkedIn.

## Shot list

| Time | Shot | On-screen action (real commands / pages) | Voice-over (Egyptian) | On-screen text |
|---|---|---|---|---|
| 0:00–0:06 | Terminal, close | Cursor blinking in the repo folder | «مبيعاتك نزلت؟ قبل ما تسأل ليه… اسأل: الأرقام اللي قدامك سليمة أصلًا؟» | «الأرقام سليمة أصلًا؟» |
| 0:06–0:12 | Terminal | Type and run `bash paths/sales-drop/run.sh`; it prints `Wrote …/paths/sales-drop/outputs/report.md` | «أمر واحد، محتاج Python بس، على بيانات تجريبية لمتجر COD.» | `bash paths/sales-drop/run.sh` |
| 0:12–0:24 | Report preview, section 1 | Scroll to **1. Measurement QA**; highlight the FAIL line: 2026-10-20 to 2026-10-23, e.g. «170 sessions vs 39 orders» | «أول حاجة بيعملها: يفحص القياس. 4 أيام الزيارات وقعت والأوردرات مكمّلة. يعني التتبّع وقف، مش الزباين.» | «فحص القياس الأول» · «DEMO DATA — fictional» |
| 0:24–0:32 | Report, section 3b | Highlight «Traffic (sessions) −27.0%» and «Conversion +31.6%» under *do not use* | «لو سبت الأيام دي، هتفتكر إن الزيارات هي المشكلة وتروح تشتري زيارات.» | «القراءة الخام بتلوم الحاجة الغلط» |
| 0:32–0:44 | Report, sections 3a and 4 | Highlight «Delivery rate −7.0%» and «60%» in 3a; then the tiktok row in section 4: delivery rate 70.2% → 41.4% | «بعد ما يشيلها: أكبر جزء من النزول جاي من نسبة التسليم، ومتركّز في قناة واحدة.» | «60% من النزول = نسبة التسليم» |
| 0:44–0:50 | Report, sections 5 and 7 | Highlight the **Hypothesis** line, then «Check (today)» in section 7 | «وبيقولك بصراحة: ده بيوريك المشكلة فين، مش سببها. وأول فحص تعمله النهارده.» | «مكان المشكلة ≠ سببها» |
| 0:50–1:04 | Browser: «لو دي فلوسك؟» | Open case «سيروم بيبيع زي الرز»: dashboard shows ROAS 2.94 · reveal «نسبة التوصيل» and «نسبة التأكيد» · click «كبّر الميزانية» · result: Real ROAS 1, profit after ads −18,764 EGP | «أداة «لو دي فلوسك؟»: المنصة بتقولك ROAS قرب 3. تكشف 3 أرقام بس وتقرر. وبعدها تشوف الحقيقة.» | «لو دي فلوسك؟» · «ROAS 2.94 ← Real ROAS 1» |
| 1:04–1:16 | Terminal | Run `python3 skills/content-studio/scripts/claim_check.py skills/content-studio/examples/linkedin-post.eg.draft.md --source skills/content-studio/examples/founder-notes.eg.md`; zoom on row 11: «40% · UNVERIFIED» and the summary «→ FAIL» | «وفاحص الادعاءات: المسودة بتقول التحصيل زاد 40%، والملاحظات ما فيهاش الرقم ده. الفاحص مسكه.» | «رقم مش في مصادرك = UNVERIFIED» |
| 1:16–1:25 | Browser: README on GitHub | Scroll the «اسأل سؤالك» / *Ask a question* table, then the install lines | «Growth Marketing OS، مفتوح المصدر، بالعربي والإنجليزي. ابدأ بسؤالك. اللينك تحت.» | «github.com/growthack88/growth-marketing-os» · «MIT» |

Captions: burn in the on-screen text in Arabic (RTL), with commands kept in a monospace LTR box. Keep the VO calm and plain; no music drop, no "game changer" lines.

## Claim → where viewers can verify it

| Claim in the video | Where to verify |
|---|---|
| One command, Python only | [paths/sales-drop/run.sh](../paths/sales-drop/README.md) (calls `measure.py`, stdlib only) · [QUICKSTART.md](../QUICKSTART.md) |
| The data is a fictional COD store | [paths/sales-drop/README.md](../paths/sales-drop/README.md): «DEMO DATA — fictional, for learning» |
| 4 days where sessions dropped and orders continued (20–23 Oct) | [outputs/report.md](../paths/sales-drop/outputs/report.md), section 1 |
| Raw reading: traffic −27.0%, conversion +31.6% | same report, section 3b |
| After QA: delivery rate is the largest factor (−7.0%, 60% of the change) | same report, section 3a |
| Concentrated in one channel (tiktok 70.2% → 41.4% delivery rate) | same report, sections 4 and 5 |
| It shows where, not why | same report, section 5 (Hypothesis) and section 6 (Limits) |
| Platform ROAS 2.94 → Real ROAS 1 in case «سيروم بيبيع زي الرز» | [tools/if-it-were-your-money/cases.js](../tools/if-it-were-your-money/index.html) case `k1` (spend 30,000, 210 purchases at 420; 70% confirmed, 50% delivered) |
| You can reveal 3 numbers only | `MAX_REVEALS = 3` in `tools/if-it-were-your-money/cases.js` |
| The claim checker flags the «40%» | [claim-check-report.md](../skills/content-studio/examples/claim-check-report.md), run 1, row 11 |
| Open source, MIT, Arabic and English | [LICENSE](../LICENSE) · [README.ar.md](../README.ar.md) |
