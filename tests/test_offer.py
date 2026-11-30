"""Tests for skills/offer-lab/scripts/offer_calc.py (stdlib unittest)."""
import importlib.util
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "offer-lab", "scripts", "offer_calc.py")
spec = importlib.util.spec_from_file_location("offer_calc", SCRIPT)
oc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oc)

# Hand-checked small case (same as references/formulas.md §4):
# price 300, product cost 120, shipping cost 40, shipping fee charged 30, payment fee 2%,
# return rate 20%, return cost 25, CVR 2%, 1 unit per order, ad cost 1.5 per visit.
#   baseline m = 0.8 × (330 × 0.98 − 120) − 40 − 0.2 × 25 = 0.8 × 203.4 − 45 = 117.72 per order
#   contribution per 100 visits = 2 × 117.72 − 150 = 85.44
#   10% off: unit 270, m = 0.8 × (300 × 0.98 − 120) − 45 = 94.20; K = 188.40 − 150 = 38.40
#           break-even CVR = 0.02 × 117.72 ÷ 94.20 = 0.0249936…; lift needed +24.97%
BASE = {"price": 300, "product_cost": 120, "shipping_cost": 40, "shipping_fee": 30,
        "payment_fee": 0.02, "return_rate": 0.20, "return_cost": 25, "cvr": 0.02,
        "units_per_order": 1, "ad_cost_per_visit": 1.5}


def run(offers, **over):
    return oc.compare({"currency": "EGP", "baseline": dict(BASE, **over), "offers": offers})


class HandChecked(unittest.TestCase):
    def test_baseline(self):
        r = run([{"type": "discount", "percent": 0.10}])
        b = r["baseline"]
        self.assertAlmostEqual(b["margin_per_order"], 117.72, places=9)
        self.assertAlmostEqual(b["orders_per_100"], 2.0, places=12)
        self.assertAlmostEqual(b["contribution_per_100"], 85.44, places=9)
        self.assertAlmostEqual(b["ads_breakeven_cvr"], 1.5 / 117.72, places=12)

    def test_discount_percent(self):
        d = run([{"type": "discount", "percent": 0.10}])["offers"][0]
        self.assertAlmostEqual(d["margin_per_order"], 94.20, places=9)
        self.assertAlmostEqual(d["contribution_per_100"], 38.40, places=9)
        self.assertAlmostEqual(d["delta_vs_baseline_per_100"], -47.04, places=9)
        self.assertAlmostEqual(d["breakeven_cvr"], 0.02 * 117.72 / 94.2, places=12)
        self.assertEqual(d["breakeven_status"], "ok")
        self.assertAlmostEqual(d["required_lift"], 117.72 / 94.2 - 1, places=12)
        self.assertTrue(d["cvr_is_assumption"])

    def test_discount_amount_equals_percent(self):
        a = run([{"type": "discount", "amount": 30}])["offers"][0]
        self.assertAlmostEqual(a["margin_per_order"], 94.20, places=9)

    def test_free_shipping_no_threshold(self):
        # fee charged drops 30 → 0: m = 0.8 × (300 × 0.98 − 120) − 45 = 94.20
        f = run([{"type": "free_shipping"}])["offers"][0]
        self.assertAlmostEqual(f["margin_per_order"], 94.20, places=9)
        self.assertEqual(f["breakeven_aov_status"], "n/a")

    def test_bundle(self):
        # bundle order: 0.8 × (530 × 0.98 − 240) − 45 = 178.52; mix 0.3 × 178.52 + 0.7 × 117.72 = 135.96
        # break-even AOV = ((117.72 + 40 + 5) ÷ 0.8 − 30 × 0.98) ÷ (0.98 − 156/360) = 174 ÷ 0.54667 = 318.29…
        u = run([{"type": "bundle", "bundle_units": 2, "bundle_price": 500, "attach_rate": 0.3}])["offers"][0]
        self.assertAlmostEqual(u["margin_per_order"], 135.96, places=9)
        self.assertAlmostEqual(u["aov"], 360.0, places=9)
        self.assertAlmostEqual(u["breakeven_aov"], 174 / (0.98 - 156 / 360), places=9)
        self.assertEqual(u["breakeven_aov_status"], "ok")

    def test_breakeven_aov_reproduces_baseline(self):
        # A bundle of 1 unit at full price with 100% attach is today's order → break-even AOV = 300.
        u = run([{"type": "bundle", "bundle_units": 1, "bundle_price": 300, "attach_rate": 1}])["offers"][0]
        self.assertAlmostEqual(u["breakeven_aov"], 300.0, places=9)


class Threshold(unittest.TestCase):
    def test_threshold_free_shipping(self):
        # ≥ 500 needs ceil(500/300) = 2 units, value 600, fee 0 → 0.8 × (588 − 240) − 45 = 233.40
        # mix 0.4 × 233.40 + 0.6 × 117.72 = 163.992; AOV = 0.4 × 600 + 0.6 × 300 = 420
        # break-even AOV = (203.4 − 0.6 × 30 × 0.98) ÷ (0.98 − 0.4) = 185.76 ÷ 0.58 = 320.2758…
        f = run([{"type": "free_shipping", "threshold": 500, "qualify_share": 0.4}])["offers"][0]
        self.assertAlmostEqual(f["margin_per_order"], 163.992, places=9)
        self.assertAlmostEqual(f["aov"], 420.0, places=9)
        self.assertAlmostEqual(f["breakeven_aov"], 185.76 / 0.58, places=9)
        self.assertEqual(f["breakeven_status"], "ok")
        self.assertLess(f["breakeven_cvr"], 0.02)

    def test_threshold_needs_share(self):
        f = run([{"type": "free_shipping", "threshold": 500}])["offers"][0]
        self.assertIn("qualify_share", f["error"])

    def test_units_below_threshold(self):
        f = run([{"type": "free_shipping", "threshold": 500, "qualify_share": 0.4, "units_qualifying": 1}])["offers"][0]
        self.assertIn("below the threshold", f["error"])


class ZeroAndNegative(unittest.TestCase):
    def test_negative_margin_has_no_breakeven(self):
        d = run([{"type": "discount", "percent": 0.6}])["offers"][0]
        self.assertLess(d["margin_per_order"], 0)
        self.assertIsNone(d["breakeven_cvr"])
        self.assertEqual(d["breakeven_status"], "no_breakeven")
        self.assertIsNone(d["required_lift"])

    def test_zero_margin_exactly(self):
        # No fees, no returns, no shipping: price 100, cost 50, discount 50 off → m = 50 − 50 = 0 exactly
        d = run([{"type": "discount", "amount": 50}], price=100, product_cost=50, shipping_cost=0,
                shipping_fee=0, payment_fee=0, return_rate=0, return_cost=0)["offers"][0]
        self.assertEqual(d["margin_per_order"], 0.0)
        self.assertEqual(d["breakeven_status"], "no_breakeven")
        self.assertIsNone(d["breakeven_cvr"])

    def test_tiny_margin_is_impossible_not_infinite(self):
        # 10% off leaves a margin of a few cents → break-even CVR far above 100%, reported as such
        d = run([{"type": "discount", "percent": 0.10}], shipping_cost=134.19)["offers"][0]
        self.assertEqual(d["breakeven_status"], "above_100")

    def test_baseline_losing_money_any_cvr(self):
        # Baseline loses money (shipping fee 0, shipping cost 200), free bundle uplift wins at any CVR
        r = run([{"type": "bundle", "bundle_units": 3, "bundle_price": 900, "attach_rate": 1}],
                shipping_fee=0, shipping_cost=200)
        self.assertLess(r["baseline"]["margin_per_order"], 0)
        self.assertEqual(r["offers"][0]["breakeven_status"], "any_cvr")
        self.assertEqual(r["offers"][0]["breakeven_cvr"], 0.0)

    def test_all_returned_no_breakeven_aov(self):
        r = run([{"type": "bundle", "bundle_units": 2, "bundle_price": 500, "attach_rate": 0.3}], return_rate=1)
        self.assertEqual(r["offers"][0]["breakeven_aov_status"], "no_breakeven")
        self.assertIsNone(r["offers"][0]["breakeven_aov"])

    def test_bad_inputs_return_error_object(self):
        for over in ({"price": 0}, {"price": -5}, {"cvr": 0}, {"cvr": 1.5}, {"return_rate": -0.1},
                     {"product_cost": None}, {"price": float("nan")}):
            res = run([{"type": "discount", "percent": 0.1}], **over)
            self.assertIn("error", res, over)
        self.assertIn("error", oc.compare({"baseline": BASE, "offers": []}))
        self.assertIn("error", oc.compare({}))
        self.assertIn("error", run([{"type": "coupon"}])["offers"][0])
        self.assertIn("error", run([{"type": "discount", "amount": 300}])["offers"][0])

    def test_no_nan_or_inf_in_output(self):
        r = run([{"type": "discount", "percent": 0.6}, {"type": "bundle", "bundle_units": 2,
                 "bundle_price": 500, "attach_rate": 0.3}], return_rate=1)
        text = json.dumps(r)
        self.assertNotIn("NaN", text)
        self.assertNotIn("Infinity", text)


class Rates(unittest.TestCase):
    def test_to_rate(self):
        self.assertAlmostEqual(oc.to_rate("7%"), 0.07)
        self.assertAlmostEqual(oc.to_rate(7), 0.07)
        self.assertAlmostEqual(oc.to_rate(0.07), 0.07)
        self.assertAlmostEqual(oc.to_rate("1%"), 0.01)


class Experiment(unittest.TestCase):
    def test_plan_and_command(self):
        r = run([{"type": "discount", "percent": 0.10}])
        p = oc.experiment_plan(r, 0, 800)
        self.assertEqual(p["direction"], "rise")
        self.assertAlmostEqual(p["mde_absolute"], 0.02 * 117.72 / 94.2 - 0.02, places=12)
        self.assertIn("exp_calc.py ab --baseline 0.02 --mde 0.00499363 --daily-visitors 800", p["exp_calc_command"])

    def test_command_runs_in_exp_calc(self):
        r = run([{"type": "discount", "percent": 0.10}])
        cmd = oc.experiment_plan(r, 0)["exp_calc_command"].split()
        out = subprocess.run([sys.executable] + cmd[1:], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("PER ARM", out.stdout)

    def test_no_plan_for_losing_offer(self):
        r = run([{"type": "discount", "percent": 0.6}])
        self.assertIn("error", oc.experiment_plan(r))

    def test_cli_selftest_and_json(self):
        out = subprocess.run([sys.executable, SCRIPT, "selftest"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        out = subprocess.run([sys.executable, SCRIPT, "compare", "--json", "--price", "300", "--product-cost", "120",
                              "--shipping-cost", "40", "--cvr", "2%", "--offer", "discount percent=10%"],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("offers", json.loads(out.stdout))


if __name__ == "__main__":
    unittest.main()
