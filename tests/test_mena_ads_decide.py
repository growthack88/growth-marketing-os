"""Tests for skills/mena-ads/scripts/ads_calc.py v2: decide, reconcile, selftest, and v1 back-compat.

Stdlib only. Run: python3 -m unittest tests/test_mena_ads_decide.py
"""
import importlib.util
import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "mena-ads")
SCRIPT = os.path.join(SKILL, "scripts", "ads_calc.py")
spec = importlib.util.spec_from_file_location("ads_calc", SCRIPT)
ads_calc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ads_calc)

ECON = dict(price=499, cogs=150, shipping=45, fees=3, other=0, confirm=0.85, deliver=0.78, return_cost=30)
ECON_FLAGS = "--price 499 --cogs 150 --shipping 45 --fees 3 --confirm 0.85 --deliver 0.78 --return-cost 30"

# v1 outputs captured BEFORE the v2 edit (the examples in SKILL.md and README.md). They must not change.
BASELINE = json.loads(r'''[
 {
  "args": "breakeven --price 499 --cogs 150 --shipping 45 --fees 3 --confirm 0.85 --deliver 0.78 --return-cost 30",
  "text": "BREAK-EVEN\n  Margin per delivered order ........ 289.03\n  Placed orders that become cash .... 66.3%  (confirm 85.0% x deliver 78.0%)\n  Profit per PLACED order before ads  177.60\n  Break-even CPA (placed order) ..... 177.60\n  Break-even CPA (delivered order) .. 267.88\n  Break-even ROAS as platforms show it (placed revenue) ... 2.81\n  Break-even REAL ROAS (delivered revenue) ............... 1.86\n  Suggested working target (break-even / 1.2): CPA <= 148.00 -> platform ROAS >= 3.37\n  Use the suggested target as --target-cpa in `verdict`. Below break-even, every sale loses money.\n",
  "json": {
   "cash_rate_of_placed_orders": 0.663,
   "margin_per_delivered_order": 289.03,
   "profit_per_placed_order_before_ads": 177.6,
   "breakeven_cpa_per_placed_order": 177.6,
   "breakeven_cpa_per_delivered_order": 267.88,
   "breakeven_platform_roas": 2.81,
   "breakeven_real_roas": 1.86,
   "suggested_target_cpa_placed": 148.0,
   "suggested_target_platform_roas": 3.37
  }
 },
 {
  "args": "cod --spend 20000 --orders 400 --aov 499 --confirm 0.85 --deliver 0.78 --cogs 150 --ship-out 45 --return-cost 30",
  "text": "COD REAL ECONOMICS\n  Orders placed 400 → confirmed 340 (85.0%) → delivered 265 (78.0%)\n  End-to-end: 66.3% of placed orders become cash\n  ROAS   platform 9.98  →  REAL 6.62\n  CPA    platform 50.00  →  REAL 75.41 per delivered order\n  RTO tax (shipping out + return on 75 failed) ........ 5,610.00\n  Net profit after ads + RTO ......... 55,010.80\n  Break-even delivery rate at this spend: 35.3%  (now 78.0%) → delivery economics allow scaling (now run `verdict` per campaign and check tracking)\n  Optimise and report on delivered orders. Placed-order ROAS is a forecast, not revenue.\n",
  "json": {
   "confirmed": 340.0,
   "delivered": 265.2,
   "failed": 74.8,
   "platform_roas": 9.98,
   "real_roas": 6.62,
   "platform_cpa": 50.0,
   "real_cpa": 75.41,
   "rto_tax": 5610.0,
   "end_to_end_rate": 0.663,
   "net_profit": 55010.8,
   "breakeven_delivery_rate": 0.3531,
   "delivery_verdict": "delivery economics allow scaling (now run `verdict` per campaign and check tracking)"
  }
 },
 {
  "args": "learning --platform meta --cpa 120",
  "text": "LEARNING PHASE — meta\n  Rule: ~50 optimisation events per ad set within 7 days of the last significant edit (verify — platforms change this)\n  At CPA 120.00: minimum ≈ 857.14/day per ad set\n  Comfortable (+30% buffer) ≈ 1,114.29/day\n  If the budget can't reach this: optimise for a higher-volume event (AddToCart / InitiateCheckout /\n  confirmed lead), consolidate ad sets, or widen the audience — don't fragment.\n",
  "json": {
   "platform": "meta",
   "unit": "ad set",
   "min_daily_budget": 857.14,
   "comfortable_daily_budget": 1114.29,
   "rule": "~50 optimisation events per ad set within 7 days of the last significant edit"
  }
 },
 {
  "args": "verdict --spend 3000 --conversions 4 --target-cpa 400 --days 5 --frequency 3.2 --ctr-drop 25",
  "text": "VERDICT: REDUCE\n  - Spent 7.5x target CPA at 1.88x target. Cut ~20% and fix the weakest layer; pause if it doesn't recover within 3-5 days.\n  - Fatigue: frequency 3.2 with CTR down 25.0% → REFRESH creative (new angle, not a new font).\n",
  "json": {
   "verdict": "REDUCE",
   "cpa": 750.0,
   "target_cpa": 400.0,
   "reasons": [
    "Spent 7.5x target CPA at 1.88x target. Cut ~20% and fix the weakest layer; pause if it doesn't recover within 3-5 days.",
    "Fatigue: frequency 3.2 with CTR down 25.0% → REFRESH creative (new angle, not a new font)."
   ]
  }
 },
 {
  "args": "vat --budget 10000 --country SA",
  "text": "VAT — Saudi Arabia (15.0%, verify current rate)\n  Media budget 10,000.00 → invoice ≈ 11,500.00 incl. VAT\n  State in every plan whether CPA/ROAS targets are ex- or incl. VAT.\n",
  "json": {
   "country": "Saudi Arabia",
   "vat_rate": 0.15,
   "budget_ex_vat": 10000.0,
   "total_inc_vat": 11500.0
  }
 },
 {
  "args": "split --budget 30000 --goal sales --market KSA",
  "text": "BUDGET SPLIT — sales / KSA — 30,000.00 per month (starting hypothesis, not a benchmark)\n  10% test budget (new platform / angle) ... 3,000.00\n  Meta                      30.0%  8,100.00\n  Snapchat                  25.0%  6,750.00\n  TikTok                    20.0%  5,400.00\n  Google                    25.0%  6,750.00\n  Funnel: prospecting 30.0% · consideration 25.0% · conversion/retargeting 45.0%\n  Re-weight after 2-4 weeks toward the platform with the best REAL CPA, never by CPM.\n",
  "json": {
   "goal": "sales",
   "market": "KSA",
   "test_budget": 3000.0,
   "platforms": {
    "Meta": 8100.0,
    "Snapchat": 6750.0,
    "TikTok": 5400.0,
    "Google": 6750.0
   },
   "funnel": {
    "prospecting": 8100.0,
    "consideration": 6750.0,
    "conversion_retargeting": 12150.0
   }
  }
 },
 {
  "args": "verdict --spend 12000 --conversions 40 --target-cpa 400 --days 14 --frequency 3.4 --ctr-drop 25",
  "text": "VERDICT: SCALE + REFRESH\n  - CPA 300.00 is 25.0% better than target on 40 conversions.\n  - +15-20% budget per step, one step per 72h (vertical), or duplicate into a new campaign/geo (horizontal). Roll back if CPA runs >20% over target for 3 days.\n  - Fatigue: frequency 3.4 with CTR down 25.0% → REFRESH creative (new angle, not a new font).\n",
  "json": {
   "verdict": "SCALE + REFRESH",
   "cpa": 300.0,
   "target_cpa": 400.0,
   "reasons": [
    "CPA 300.00 is 25.0% better than target on 40 conversions.",
    "+15-20% budget per step, one step per 72h (vertical), or duplicate into a new campaign/geo (horizontal). Roll back if CPA runs >20% over target for 3 days.",
    "Fatigue: frequency 3.4 with CTR down 25.0% → REFRESH creative (new angle, not a new font)."
   ]
  }
 },
 {
  "args": "split --budget 50000 --goal sales --market KSA",
  "text": "BUDGET SPLIT — sales / KSA — 50,000.00 per month (starting hypothesis, not a benchmark)\n  10% test budget (new platform / angle) ... 5,000.00\n  Meta                      30.0%  13,500.00\n  Snapchat                  25.0%  11,250.00\n  TikTok                    20.0%  9,000.00\n  Google                    25.0%  11,250.00\n  Funnel: prospecting 30.0% · consideration 25.0% · conversion/retargeting 45.0%\n  Re-weight after 2-4 weeks toward the platform with the best REAL CPA, never by CPM.\n",
  "json": {
   "goal": "sales",
   "market": "KSA",
   "test_budget": 5000.0,
   "platforms": {
    "Meta": 13500.0,
    "Snapchat": 11250.0,
    "TikTok": 9000.0,
    "Google": 11250.0
   },
   "funnel": {
    "prospecting": 13500.0,
    "consideration": 11250.0,
    "conversion_retargeting": 20250.0
   }
  }
 }
]''')


def run(args, cwd=SKILL):
    p = subprocess.run([sys.executable, SCRIPT] + shlex.split(args), cwd=cwd, capture_output=True, text=True)
    return p


def row(**kw):
    return {k: str(v) for k, v in kw.items()}


class BackCompat(unittest.TestCase):
    def test_v1_outputs_unchanged(self):
        for case in BASELINE:
            with self.subTest(args=case["args"]):
                p = run(case["args"])
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(p.stdout, case["text"])
                pj = run(case["args"] + " --json")
                self.assertEqual(json.loads(pj.stdout), case["json"])

    def test_v1_subcommands_still_listed(self):
        p = run("--help")
        for cmd in ("breakeven", "cod", "learning", "verdict", "vat", "split", "decide", "reconcile", "selftest"):
            self.assertIn(cmd, p.stdout)


class Economics(unittest.TestCase):
    def test_targets_hand_checked(self):
        # margin = 499 - 150 - 45 - 0.03*499 = 289.03 ; cash = 0.85*0.78 = 0.663
        # profit/placed = 0.663*289.03 - 0.85*0.22*(45+30) = 191.627 - 14.025 = 177.602
        # per delivered = 177.602/0.663 = 267.876 ; targets = /1.2 -> 148.00 and 223.23
        t = ads_calc.economics_targets(**ECON)
        self.assertAlmostEqual(t["breakeven_cpa_placed"], 177.60, places=2)
        self.assertAlmostEqual(t["breakeven_cpa_delivered"], 267.88, places=2)
        self.assertAlmostEqual(t["target_cpa_placed"], 148.00, places=2)
        self.assertAlmostEqual(t["target_cpa_delivered"], 223.23, places=2)

    def test_targets_match_breakeven_command(self):
        be = json.loads(run("breakeven " + ECON_FLAGS + " --json").stdout)
        t = ads_calc.economics_targets(**ECON)
        self.assertEqual(t["breakeven_cpa_placed"], be["breakeven_cpa_per_placed_order"])
        self.assertEqual(t["breakeven_cpa_delivered"], be["breakeven_cpa_per_delivered_order"])

    def test_negative_margin_raises(self):
        with self.assertRaises(ValueError):
            ads_calc.economics_targets(100, 120)


class Decide(unittest.TestCase):
    T = {"target_cpa_placed": 148.0, "target_cpa_delivered": 223.23, "cash_rate": 0.663}

    def test_scale_on_delivered(self):
        # real CPA = 18000/100 = 180.00 ; 180/223.23 = 0.806 <= 0.85 ; 140 purchases >= 30 ; 21 days ; no fatigue
        r = ads_calc.decide_row(row(campaign="a", spend=18000, platform_purchases=140, delivered_orders=100,
                                    frequency=1.9, ctr_now=1.4, ctr_prev=1.5, days_live=21), 1, self.T)
        self.assertEqual(r["decision"], "scale")
        self.assertEqual(r["basis"], "delivered")
        self.assertAlmostEqual(r["metrics"]["real_cpa"], 180.0)
        self.assertAlmostEqual(r["cost_vs_target"], 0.81, places=2)
        self.assertTrue(r["evidence_needed"])
        self.assertEqual(r["next_brief"]["kind"], "scale")

    def test_missing_delivered_caps_scale_at_investigate(self):
        # platform CPA = 12000/110 = 109.09 = 0.74x target 148 -> would scale, but no delivered data
        r = ads_calc.decide_row(row(campaign="b", spend=12000, platform_purchases=110, frequency=2.1,
                                    ctr_now=1.3, ctr_prev=1.35, days_live=14), 1, self.T)
        self.assertEqual(r["decision"], "investigate")
        self.assertEqual(r["basis"], "platform")
        self.assertIn("delivered", " ".join(r["reasons"]))

    def test_fatigue_turns_scale_into_hold(self):
        # real CPA = 9000/48 = 187.5 (0.84x) but freq 4.1 and CTR 1.4 -> 0.9 (-35.7%)
        r = ads_calc.decide_row(row(campaign="c", spend=9000, platform_purchases=70, delivered_orders=48,
                                    frequency=4.1, ctr_now=0.9, ctr_prev=1.4, days_live=35), 1, self.T)
        self.assertEqual(r["decision"], "hold")
        self.assertEqual(r["next_brief"]["kind"], "fatigue")

    def test_investigate_cpa_over_target_with_delivery_gap(self):
        # real CPA = 15000/38 = 394.74 = 1.77x ; delivered share 38/95 = 40% < 0.85*66.3% = 56.4%
        r = ads_calc.decide_row(row(campaign="d", spend=15000, platform_purchases=95, delivered_orders=38,
                                    returned_orders=30, frequency=2.4, ctr_now=1.1, ctr_prev=1.2, days_live=18), 1, self.T)
        self.assertEqual(r["decision"], "investigate")
        self.assertAlmostEqual(r["metrics"]["real_cpa"], 394.74, places=2)
        self.assertAlmostEqual(r["metrics"]["return_rate"], 30 / 68, places=4)
        self.assertEqual(r["next_brief"]["kind"], "delivery")

    def test_stop_over_2x(self):
        # real CPA = 6000/6 = 1000 = 4.48x ; spend 6000 >= 3*148
        r = ads_calc.decide_row(row(campaign="e", spend=6000, platform_purchases=12, delivered_orders=6,
                                    days_live=12), 1, self.T)
        self.assertEqual(r["decision"], "stop")

    def test_stop_zero_purchases_after_3x(self):
        r = ads_calc.decide_row(row(campaign="f", spend=450, platform_purchases=0, days_live=10), 1, self.T)
        self.assertEqual(r["decision"], "stop")
        r = ads_calc.decide_row(row(campaign="f2", spend=440, platform_purchases=0, days_live=10), 1, self.T)
        self.assertEqual(r["decision"], "hold")

    def test_learning_phase_hold(self):
        r = ads_calc.decide_row(row(campaign="g", spend=2500, platform_purchases=14, days_live=4), 1, self.T)
        self.assertEqual(r["decision"], "hold")
        self.assertIn("learning", r["reasons"][0])

    def test_zero_delivered_from_many_purchases(self):
        r = ads_calc.decide_row(row(campaign="h", spend=3000, platform_purchases=25, delivered_orders=0,
                                    days_live=10), 1, self.T)
        self.assertEqual(r["decision"], "investigate")
        self.assertIsNone(r["cost_vs_target"])

    def test_no_target_is_an_error(self):
        with self.assertRaises(ValueError):
            ads_calc.decide_row(row(campaign="x", spend=100, platform_purchases=3), 1, {})

    def test_bad_number_is_an_error(self):
        with self.assertRaises(ValueError):
            ads_calc.decide_row(row(campaign="x", spend="abc", platform_purchases=3, target_cpa=100), 1, {})
        with self.assertRaises(ValueError):
            ads_calc.decide_row(row(campaign="x", spend=-5, platform_purchases=3, target_cpa=100), 1, {})

    def test_demo_csv_end_to_end(self):
        p = run("decide --csv examples/demo-campaigns.csv " + ECON_FLAGS + " --json")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        calls = {r["campaign"]: r["decision"] for r in data["rows"]}
        self.assertEqual(calls, {
            "EG_meta_sales_broad_summer": "scale", "EG_meta_sales_lookalike": "investigate",
            "EG_tiktok_sales_ugc": "investigate", "EG_meta_sales_retarget_offer": "hold",
            "EG_snap_sales_test": "stop", "EG_meta_sales_new_bundle": "hold"})
        self.assertEqual(data["summary"], {"scale": 1, "hold": 2, "investigate": 2, "stop": 1})

    def test_example_output_file_is_current(self):
        p = run("decide --csv examples/demo-campaigns.csv " + ECON_FLAGS)
        with open(os.path.join(SKILL, "examples", "decide-output.md"), encoding="utf-8") as fh:
            self.assertIn(p.stdout.strip(), fh.read())

    def test_missing_column_message(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as fh:
            fh.write("campaign,spend\nx,100\n")
        try:
            p = run(f"decide --csv {fh.name} --target-cpa 100")
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("platform_purchases", p.stderr)
        finally:
            os.unlink(fh.name)


class Reconcile(unittest.TestCase):
    def test_hand_checked_row(self):
        # 100 platform, 80 placed, 68 confirmed, 50 delivered, 10 returned, spend 5000, revenue 25000
        # tracking gap = (100-80)/80 = 25% ; real CPA = 5000/50 = 100 ; real ROAS = 25000/5000 = 5
        # gap = (100-50)/100 = 50% ; confirmation 68/80 = 85% ; delivery 50/68 = 73.5% ; pending 68-50-10 = 8
        r = ads_calc.reconcile_row(row(campaign="r", spend=5000, platform_purchases=100, placed=80, confirmed=68,
                                       delivered=50, returned=10, revenue_delivered=25000))
        self.assertEqual(r["tracking_gap_pct"], 25.0)
        self.assertEqual(r["real_cpa"], 100.0)
        self.assertEqual(r["real_roas"], 5.0)
        self.assertEqual(r["gap_pct"], 50.0)
        self.assertEqual(r["confirmation_rate"], 0.85)
        self.assertAlmostEqual(r["delivery_rate"], 0.7353, places=4)
        self.assertEqual(r["pending"], 8)
        self.assertTrue(any("20%" in f for f in r["flags"]))

    def test_aov_fallback_and_zero_delivered(self):
        r = ads_calc.reconcile_row(row(campaign="r", spend=1000, platform_purchases=10, placed=10, confirmed=8,
                                       delivered=0), aov=200)
        self.assertIsNone(r["real_cpa"])
        self.assertEqual(r["real_roas"], 0.0)

    def test_inconsistent_counts_rejected(self):
        with self.assertRaises(ValueError):
            ads_calc.reconcile_row(row(campaign="r", spend=1, platform_purchases=1, placed=5, confirmed=6, delivered=1))
        with self.assertRaises(ValueError):
            ads_calc.reconcile_row(row(campaign="r", spend=1, platform_purchases=1, placed=5, confirmed=4,
                                       delivered=3, returned=2))

    def test_demo_csv_totals(self):
        p = run("reconcile --csv examples/demo-reconcile.csv --json")
        self.assertEqual(p.returncode, 0, p.stderr)
        total = json.loads(p.stdout)["total"]
        # spend 60000 ; delivered 100+61+38+48+6 = 253 ; real CPA 60000/253 = 237.15
        self.assertEqual(total["spend"], 60000)
        self.assertEqual(total["delivered"], 253)
        self.assertAlmostEqual(total["real_cpa"], 237.15, places=2)
        # revenue 49900+30439+18962+23952+2994 = 126247 ; /60000 = 2.10
        self.assertAlmostEqual(total["real_roas"], 2.10, places=2)


class SelfTest(unittest.TestCase):
    def test_selftest_passes(self):
        p = run("selftest")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("SELFTEST OK", p.stdout)


if __name__ == "__main__":
    unittest.main()
