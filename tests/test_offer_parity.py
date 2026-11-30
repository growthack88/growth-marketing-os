"""Parity: tools/offer-compare/offer.js must give the same numbers as offer_calc.py (within 1e-9)."""
import importlib.util
import json
import os
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "offer-lab", "scripts", "offer_calc.py")
JS = os.path.join(ROOT, "tools", "offer-compare", "offer.js")
spec = importlib.util.spec_from_file_location("offer_calc", SCRIPT)
oc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oc)

BASE = {"price": 300, "product_cost": 120, "shipping_cost": 40, "shipping_fee": 30, "payment_fee": 0.02,
        "return_rate": 0.20, "return_cost": 25, "cvr": 0.02, "units_per_order": 1, "ad_cost_per_visit": 1.5}
SCENARIOS = [
    {"currency": "EGP", "baseline": BASE, "offers": [
        {"name": "10% off", "type": "discount", "percent": 0.10},
        {"name": "Free ship 500+", "type": "free_shipping", "threshold": 500, "qualify_share": 0.4},
        {"name": "2 for 500", "type": "bundle", "bundle_units": 2, "bundle_price": 500, "attach_rate": 0.3}]},
    {"currency": "SAR", "baseline": dict(BASE, price=149, product_cost=61, shipping_cost=22, shipping_fee=0,
                                         payment_fee=0.025, return_rate=0.08, return_cost=18, cvr=0.031,
                                         units_per_order=1.3, ad_cost_per_visit=0),
     "offers": [{"type": "discount", "amount": 20, "cvr": 0.036, "return_rate": 0.05, "payment_fee": 0.03},
                {"type": "free_shipping", "cvr": 0.034},
                {"type": "bundle", "bundle_units": 3, "bundle_price": 380, "attach_rate": 0.22, "cvr": 0.029}]},
    {"currency": "EGP", "baseline": dict(BASE, shipping_fee=0, shipping_cost=200),
     "offers": [{"type": "discount", "percent": 0.6},
                {"type": "bundle", "bundle_units": 3, "bundle_price": 900, "attach_rate": 1},
                {"type": "free_shipping", "threshold": 1000, "qualify_share": 0.1, "return_rate": 1},
                {"type": "coupon"}]},
]

NODE_PROG = """
const oc = require(process.argv[1]);
const scenarios = JSON.parse(require('fs').readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(scenarios.map(s => { const r = oc.compare(s); return {r, p: oc.experimentPlan(r)}; })));
"""


def assert_close(tc, a, b, path="$"):
    if isinstance(a, dict):
        tc.assertEqual(set(a), set(b), path)
        for k in a:
            assert_close(tc, a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        tc.assertEqual(len(a), len(b), path)
        for i, (x, y) in enumerate(zip(a, b)):
            assert_close(tc, x, y, f"{path}[{i}]")
    elif isinstance(a, bool) or a is None or isinstance(a, str):
        if path.endswith("exp_calc_command") and a and b:
            return  # number formatting of the command string may differ (e.g. 1e-05); numbers are checked
        tc.assertEqual(a, b, path)
    else:
        tc.assertIsInstance(b, (int, float), path)
        tc.assertLessEqual(abs(a - b), 1e-9, f"{path}: py {a} vs js {b}")


@unittest.skipUnless(shutil.which("node"), "node not installed")
class Parity(unittest.TestCase):
    def test_three_scenarios(self):
        out = subprocess.run(["node", "-e", NODE_PROG, JS], input=json.dumps(SCENARIOS),
                             capture_output=True, text=True, check=True)
        js = json.loads(out.stdout)
        for i, sc in enumerate(SCENARIOS):
            r = oc.compare(sc)
            py = {"r": r, "p": oc.experiment_plan(r)}
            assert_close(self, py, js[i], f"scenario{i}")


if __name__ == "__main__":
    unittest.main()
