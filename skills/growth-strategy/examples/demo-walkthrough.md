# Walkthrough — channels + prioritize → one experiment

> **DEMO DATA — fictional, for learning.** A made-up Egyptian COD skincare store. The numbers below are inputs to show the maths; they are not benchmarks or results anyone achieved.

**User:** «إحنا براند سكين كير في مصر، COD. بنصرف على ميتا وجوجل وجربنا كريتورز. أصرف فين الشهر الجاي؟ وعندنا أفكار كتير، نبدأ بأنهي؟»

`growth-context.md` (fictional) says: ICP women 22-35 in Cairo/Giza, contribution margin per delivered first order 150 EGP, repeat buyers order about monthly at 60 EGP margin, cash allows a payback of up to 3 months. Retention months: **no cohort data** → 4 months is an `[assumption]`.

## 1 · Channel economics

Input: [demo-channels.csv](demo-channels.csv) (delivered customers, not platform purchases).

```bash
python3 scripts/growth_calc.py channels examples/demo-channels.csv
```

```
channel             CAC     payback (mo)  LTV     LTV:CAC  verdict
Meta ads            250.00  1.67          390.00  1.56x    pays back within the assumed customer life
Google Search       300.00  2.50          390.00  1.30x    pays back within the assumed customer life
Creators (3 posts)  500.00  5.83          390.00  0.78x    does not pay back within the assumed customer life
WhatsApp list       50.00   0.00          390.00  7.80x    pays back within the assumed customer life
```

Working for Meta: CAC = 30,000 ÷ 120 = 250. Payback = (250 − 150) ÷ 60 = 1.67 months. LTV = 150 + 60 × 4 = 390. LTV:CAC = 390 ÷ 250 = 1.56.

Reading (labels per the evidence rules):
- Meta and Google pay back inside the 3-month cash limit — **supported (partial data)**: one month of spend, retention assumed.
- Creators: 18 customers from 3 posts is too few to judge the format — **hypothesis — verify with** 2-3 more creators at a fixed budget.
- WhatsApp list is cheap because it reaches existing buyers; it can't grow beyond the list. Not a new-customer channel.
- Rerun at retention 2 and 6 months before deciding; if the verdict flips, retention is the thing to measure first.

## 2 · Prioritize the backlog

Input: [demo-backlog.csv](demo-backlog.csv). Default weights impact 2, evidence 1, cost 1, speed 1.

```bash
python3 scripts/growth_calc.py prioritize examples/demo-backlog.csv
```

```
rank  score  impact  evidence  cost  speed  idea                             
1     4.00   4       4         4     4      Prepaid discount at checkout     
2     3.60   4       3         4     3      Referral credit for repeat buyers
3     3.20   5       2         2     2      TikTok creator series            
4=    2.60   3       2         2     3      New landing page design          
5=    2.60   3       2         3     2      Gym partnership bundle           
(= tied score; order set by the tie-break)
```

Working for rank 1: (2×4 + 4 + 4 + 4) ÷ 5 = 4.00. Ranks 4 and 5 tie at 2.60; the tie-break (impact equal, evidence equal, then speed 3 > 2) puts the landing page first.

## 3 · The one experiment

```markdown
### The one experiment · التجربة الواحدة
- Title: Prepaid discount at checkout
- Audience: New COD buyers in Cairo and Giza, Egyptian Arabic
- Hypothesis: We believe new COD buyers in Cairo and Giza will choose to pay online if checkout offers a small prepaid discount, because [evidence: refused-delivery reasons from the order log, IDs needed].
- Owner: Omar
- Cost: discount cost per prepaid order + 1 day of checkout work [cap: needs data]
- Primary metric: share of orders prepaid · Guardrail: margin per delivered order
- Sample and deadline: [n orders per arm from experiment-coach `calc ab`] by [date]
- Decision threshold (written before it runs):
  - Pass: if prepaid share ≥ [line where the saved COD refusals pay for the discount] after [n] by [date] → keep it and roll out to all governorates
  - Stop: if prepaid share < [line] or margin per delivered order falls → stop, log it
  - In between: change the discount size only, rerun once
- Next step (this week): Omar pulls last month's refused-delivery count and cost so Experiment Coach can compute the pass line.
```

The pass line is left in brackets on purpose: it comes from the store's real refusal cost, computed with Experiment Coach, not from a guess.
