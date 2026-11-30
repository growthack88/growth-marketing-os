"""Tests for skills/lifecycle-retention/scripts/retention.py (stdlib unittest)."""
import csv
import datetime as dt
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "lifecycle-retention", "scripts", "retention.py")
EXAMPLES = os.path.join(ROOT, "skills", "lifecycle-retention", "examples")

spec = importlib.util.spec_from_file_location("retention", SCRIPT)
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def write_csv(rows, header, comment="# DEMO DATA — fictional, for learning"):
    fd, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w", newline="") as fh:
        fh.write(comment + "\n")
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    return path


class TestPercentiles(unittest.TestCase):
    def test_hand_checked(self):
        # gaps 10,20,30,40,50 → position (n−1)×p: p25 pos 1 → 20; median pos 2 → 30;
        # p75 pos 3 → 40; p90 pos 3.6 → 40 + 0.6×10 = 46
        g = [50, 10, 40, 20, 30]
        self.assertEqual(R.percentile(g, .25), 20.0)
        self.assertEqual(R.percentile(g, .5), 30.0)
        self.assertEqual(R.percentile(g, .75), 40.0)
        self.assertAlmostEqual(R.percentile(g, .9), 46.0)

    def test_even_count_median(self):
        # 4, 8, 12, 20 → median pos 1.5 → 8 + 0.5×4 = 10
        self.assertEqual(R.percentile([20, 4, 12, 8], .5), 10.0)

    def test_empty(self):
        self.assertIsNone(R.percentile([], .5))


class TestRepeat(unittest.TestCase):
    def setUp(self):
        # Hand-checked set (written in the comments):
        # A: 2026-01-01, 2026-01-11 → gap 10
        # B: 2026-01-05, 2026-01-05 (same day = one order), 2026-01-25 → gap 20
        # C: 2026-01-10, 2026-02-09 → gap 30
        # D: 2026-02-01 only;  E: 2026-02-15 only;  F: 2026-03-01 only
        # Customers 6, repeaters 3 → all-time repeat rate 50%.
        # Gaps 10, 20, 30 → p25 15, median 20, p75 25, p90 28.
        # Cohorts: 2026-01 → 3 customers, 3 repeaters (100%); 2026-02 → 2, 0; 2026-03 → 1, 0.
        rows = [("A", "2026-01-01", 300), ("A", "2026-01-11", 300),
                ("B", "2026-01-05", 200), ("B", "2026-01-05", 100), ("B", "2026-01-25", 300),
                ("C", "2026-01-10", 300), ("C", "2026-02-09", 300),
                ("D", "2026-02-01", 300), ("E", "2026-02-15", 300), ("F", "2026-03-01", 300)]
        self.path = write_csv(rows, ["customer_id", "order_date", "value"])
        self.res = R.repeat_analysis(R.load_orders(self.path), as_of=dt.date(2026, 3, 31), window=30)

    def tearDown(self):
        os.remove(self.path)

    def test_counts(self):
        self.assertEqual(self.res["customers"], 6)
        self.assertEqual(self.res["repeat_customers"], 3)
        self.assertAlmostEqual(self.res["repeat_rate_all_time"], 0.5)

    def test_same_day_merge(self):
        orders = R.load_orders(self.path)
        self.assertEqual(len(orders["B"]), 2)
        self.assertEqual(orders["B"][dt.date(2026, 1, 5)], 300.0)

    def test_gap_percentiles(self):
        self.assertEqual(self.res["gap_days"], {"p25": 15.0, "median": 20.0, "p75": 25.0, "p90": 28.0})

    def test_cohorts(self):
        by = {c["cohort"]: c for c in self.res["cohorts"]}
        self.assertEqual((by["2026-01"]["customers"], by["2026-01"]["repeaters"]), (3, 3))
        self.assertAlmostEqual(by["2026-01"]["repeat_rate"], 1.0)
        self.assertEqual((by["2026-02"]["customers"], by["2026-02"]["repeaters"]), (2, 0))
        # window 30, as-of 2026-03-31: F (age 30) eligible; D, E eligible
        self.assertEqual(by["2026-03"]["eligible"], 1)
        self.assertAlmostEqual(by["2026-01"]["repeat_rate_in_window"], 1.0)

    def test_send_windows_from_percentiles(self):
        days = [w["day"] for w in self.res["send_windows"]]
        self.assertEqual(days, [20, 25, 28])

    def test_young_cohort_marked(self):
        res = R.repeat_analysis(R.load_orders(self.path), as_of=dt.date(2026, 3, 10), window=30)
        march = [c for c in res["cohorts"] if c["cohort"] == "2026-03"][0]
        self.assertEqual(march["eligible"], 0)
        self.assertIsNone(march["repeat_rate_in_window"])

    def test_bad_input(self):
        bad = write_csv([("A", "01/02/2026", 10)], ["customer_id", "order_date", "value"])
        with self.assertRaises(ValueError):
            R.load_orders(bad)
        os.remove(bad)
        missing = write_csv([("A", "2026-01-01")], ["customer_id", "order_date"])
        with self.assertRaises(ValueError):
            R.load_orders(missing)
        os.remove(missing)


class TestActivation(unittest.TestCase):
    def test_hand_checked(self):
        # 4 activated (3 retained) → 75%; 4 not activated (1 retained) → 25%; gap 50 pts.
        # One user with blank retained_d30 is excluded. TTV days: 0, 1, 2, 5 → median 1.5.
        rows = [("U1", "2026-09-01", "2026-09-01", 1, 1), ("U2", "2026-09-01", "2026-09-02", 1, 1),
                ("U3", "2026-09-01", "2026-09-03", 1, 1), ("U4", "2026-09-01", "2026-09-06", 1, 0),
                ("U5", "2026-09-01", "", 0, 1), ("U6", "2026-09-01", "", 0, 0),
                ("U7", "2026-09-01", "", 0, 0), ("U8", "2026-09-01", "", 0, 0),
                ("U9", "2026-10-20", "", 0, "")]
        path = write_csv(rows, ["user_id", "signup_date", "first_value_date", "activated", "retained_d30"])
        res = R.activation_analysis(R.load_users(path), mde_points=0.05)
        os.remove(path)
        r = res["retention"]
        self.assertEqual((r["activated_n"], r["not_activated_n"], r["unknown_too_young"]), (4, 4, 1))
        self.assertAlmostEqual(r["activated_d30"], 0.75)
        self.assertAlmostEqual(r["not_activated_d30"], 0.25)
        self.assertAlmostEqual(r["gap_points"], 0.50)
        self.assertIn("CORRELATION", r["label"])
        self.assertEqual(res["ttv"]["median"], 1.5)
        # baseline 4/8 = 50%, +5 pts at 50/50 → per-arm n from the formula, total = 2n
        row = res["holdout"]["rows"][0]
        self.assertEqual(row["per_arm_equal"], R.n_per_arm(0.5, 0.55))
        self.assertEqual(row["total"], 2 * row["per_arm_equal"])

    def test_unequal_holdout_total(self):
        # N = n × (1/h + 1/(1−h)) ÷ 2 → n=1000, h=0.2 → 1000 × (5 + 1.25) ÷ 2 = 3125
        self.assertEqual(R.total_for_share(1000, 0.2), 3125)

    def test_first_value_before_signup_rejected(self):
        path = write_csv([("U1", "2026-09-05", "2026-09-01", 1, 1)],
                         ["user_id", "signup_date", "first_value_date", "activated", "retained_d30"])
        with self.assertRaises(ValueError):
            R.load_users(path)
        os.remove(path)


class TestWinback(unittest.TestCase):
    def test_hand_checked(self):
        # segment 1,000, holdout 20% → treated 800, holdout 200.
        # baseline 5% → 800 × 0.05 = 40 orders anyway; lift +40% → 7% → 56 orders.
        # incremental = 16; profit = 16 × 100 − 800 × 1 − 0 = 800.
        # break-even lift = (1 + 0) ÷ (0.05 × 100) = 20%.
        m = R.winback_model(1000, 0.05, 0.40, 100, holdout_share=0.2, cost_per_contact=1)
        self.assertEqual((m["treated"], m["holdout"]), (800, 200))
        self.assertAlmostEqual(m["baseline_orders_in_treated"], 40)
        self.assertAlmostEqual(m["expected_orders_in_treated"], 56)
        self.assertAlmostEqual(m["incremental_orders"], 16)
        self.assertAlmostEqual(m["incremental_profit"], 800)
        self.assertAlmostEqual(m["break_even_relative_lift"], 0.20)

    def test_discount_paid_on_baseline_returners(self):
        # Same case + 10 discount per order: discount cost = 56 × 10 = 560 → profit 800 − 560 = 240.
        # break-even = (1 + 10 × 0.05) ÷ (0.05 × (100 − 10)) = 1.5 ÷ 4.5 = 33.3%
        m = R.winback_model(1000, 0.05, 0.40, 100, 0.2, 1, discount_per_order=10)
        self.assertAlmostEqual(m["discount_cost"], 560)
        self.assertAlmostEqual(m["incremental_profit"], 240)
        self.assertAlmostEqual(m["break_even_relative_lift"], 1.5 / 4.5)

    def test_lift_points(self):
        # +2 pts on 5% → 7%, same as +40% relative
        m = R.winback_model(1000, 0.05, 0.02, 100, 0.2, 1, lift_is_points=True)
        self.assertAlmostEqual(m["incremental_orders"], 16)

    def test_detectability_small_segment(self):
        m = R.winback_model(1000, 0.05, 0.40, 100, 0.2, 1)
        self.assertFalse(m["detectability"]["detectable"])

    def test_bad_inputs(self):
        for args in [(0, 0.05, 0.4, 100), (1000, 0, 0.4, 100), (1000, 0.05, 0.4, 0)]:
            with self.assertRaises(ValueError):
                R.winback_model(*args)
        with self.assertRaises(ValueError):
            R.winback_model(1000, 0.05, 0.4, 100, holdout_share=1.0)


class TestCLI(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)

    def test_selftest(self):
        p = self.run_cli("selftest")
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)

    def test_examples_run_and_json(self):
        p = self.run_cli("repeat", "--orders", os.path.join(EXAMPLES, "store", "orders.csv"), "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn('"gap_days"', p.stdout)
        p = self.run_cli("activation", "--users", os.path.join(EXAMPLES, "subscription", "users.csv"))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("CORRELATION", p.stdout)

    def test_examples_match_committed_output(self):
        p = self.run_cli("repeat", "--orders", os.path.join(EXAMPLES, "store", "orders.csv"))
        with open(os.path.join(EXAMPLES, "store", "repeat-output.txt"), encoding="utf-8") as fh:
            self.assertIn(p.stdout.strip(), fh.read())

    def test_demo_header(self):
        for f in ("store/orders.csv", "subscription/users.csv"):
            with open(os.path.join(EXAMPLES, f), encoding="utf-8") as fh:
                self.assertIn("DEMO DATA — fictional", fh.readline())

    def test_clean_error(self):
        p = self.run_cli("winback", "--segment", "0", "--baseline-return", "5", "--expected-lift", "20",
                         "--margin-per-order", "100")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("error:", p.stderr)


if __name__ == "__main__":
    unittest.main()
