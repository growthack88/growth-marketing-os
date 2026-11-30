"""Tests for skills/analytics-measurement/scripts/measure.py (stdlib unittest)."""
import csv
import importlib.util
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "analytics-measurement")
spec = importlib.util.spec_from_file_location("measure", os.path.join(SKILL, "scripts", "measure.py"))
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)
EX = os.path.join(SKILL, "examples")


def write_csv(folder, name, header, rows):
    path = os.path.join(folder, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        f.write("# DEMO DATA — fictional, for learning\n")
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path


class PurchasesFixture(unittest.TestCase):
    def setUp(self):
        self.r = measure.purchases_qa(measure.read_csv(os.path.join(EX, "ga4_purchases.csv")), "EGP", 2.0)

    def test_known_duplicate_and_exact_impact(self):
        # Hand check: ORD-1004 appears twice at 1,250.00 → +1 purchase, +1,250.00 revenue.
        # Reported: 16 rows, 11,210.00 → de-duplicated 15 rows, 9,960.00.
        self.assertEqual(self.r["inflated_count"], 1)
        self.assertEqual([d["transaction_id"] for d in self.r["duplicates"]], ["ORD-1004"])
        self.assertAlmostEqual(self.r["inflated_revenue"], 1250.00)
        self.assertAlmostEqual(self.r["reported_revenue"], 11210.00)
        self.assertEqual(self.r["deduplicated_purchases"], 15)
        self.assertAlmostEqual(self.r["deduplicated_revenue"], 9960.00)

    def test_other_planted_issues(self):
        self.assertEqual(self.r["missing_id_count"], 1)
        self.assertAlmostEqual(self.r["missing_id_revenue"], 610.00)
        self.assertEqual(self.r["currency_mismatch_by_currency"], {"USD": {"count": 1, "value_in_that_currency": 39.0}})
        self.assertEqual(sorted(d["transaction_id"] for d in self.r["day_shifted"]), ["ORD-1006", "ORD-1012"])
        self.assertAlmostEqual(self.r["day_shifted_revenue"], 1090.00)

    def test_no_tz_no_shift_report(self):
        r = measure.purchases_qa(measure.read_csv(os.path.join(EX, "ga4_purchases.csv")))
        self.assertEqual(r["day_shifted_count"], 0)
        self.assertEqual(r["currency_mismatch"], [])


class Decompose(unittest.TestCase):
    A = {"sessions": 28000, "orders": 560, "order_value": 364000, "delivered_value": 273000}
    B = {"sessions": 28280, "orders": 540, "order_value": 340200, "delivered_value": 221130}

    def test_lmdi_sums_to_delta(self):
        r = measure.decompose(self.A, self.B, "lmdi")
        self.assertEqual(r["method"], "lmdi")
        self.assertAlmostEqual(r["delta"], -51870.0)
        self.assertAlmostEqual(sum(r["contributions"].values()), r["delta"], places=3)
        # Hand-checked rounded parts: +2,449 / −11,401 / −7,693 / −35,225
        self.assertEqual([round(v) for v in r["contributions"].values()], [2449, -11401, -7693, -35225])

    def test_sequential_sums_to_delta(self):
        r = measure.decompose(self.A, self.B, "sequential")
        self.assertAlmostEqual(sum(r["contributions"].values()), r["delta"], places=6)
        # first step: sessions only → 28,280 × 0.02 × 650 × 0.75 − 273,000 = +2,730
        self.assertAlmostEqual(r["contributions"]["sessions"], 2730.0, places=6)

    def test_zero_factor_falls_back_to_sequential(self):
        b = dict(self.B, delivered_value=0)
        r = measure.decompose(self.A, b, "lmdi")
        self.assertEqual(r["method"], "sequential")
        self.assertAlmostEqual(sum(r["contributions"].values()), -273000.0, places=6)

    def test_unchanged_is_zero(self):
        r = measure.decompose(self.A, self.A)
        self.assertEqual(r["delta"], 0.0)
        self.assertTrue(all(abs(v) < 1e-9 for v in r["contributions"].values()))


class Reconcile(unittest.TestCase):
    def test_tiny_hand_checked_set(self):
        # store:     S1 100, S2 200, S3 300                      → 3 orders, 600
        # analytics: S1 100, S1 100 (dup), S2 210, X9 40, no-id 25 → 5 rows, 475
        # matched S1,S2; only-store S3 (300); only-analytics X9 (40); dup 100; diff +10; no-id 25
        # gap 475 − 600 = −125 = 100 + 40 + 10 − 300 (= −150 located) + 25 unexplained
        with tempfile.TemporaryDirectory() as d:
            s = write_csv(d, "s.csv", ["order_id", "date", "value", "status"],
                          [["S1", "2026-10-01", 100, "delivered"], ["S2", "2026-10-01", 200, "returned"], ["S3", "2026-10-02", 300, "delivered"]])
            a = write_csv(d, "a.csv", ["event_date", "transaction_id", "value"],
                          [["20261001", "S1", 100], ["20261001", "S1", 100], ["20261001", "S2", 210], ["20261002", "X9", 40], ["20261002", "", 25]])
            p = write_csv(d, "p.csv", ["date", "purchases", "purchase_value"], [["2026-10-01", 3, 330], ["2026-10-02", 2, 350]])
            r = measure.reconcile(measure.read_csv(s), measure.read_csv(a), measure.read_csv(p))
        self.assertEqual((r["matched"], r["only_in_store"], r["only_in_analytics"]), (2, 1, 1))
        self.assertEqual(r["only_in_store_ids"], ["S3"])
        self.assertEqual(r["only_in_analytics_ids"], ["X9"])
        self.assertEqual((r["analytics_duplicates"], r["analytics_duplicate_value"]), (1, 100.0))
        self.assertEqual(r["value_diff_on_matched"], 10.0)
        self.assertEqual(r["gap_analytics_minus_store"], -125.0)
        self.assertEqual(r["gap_located_by_id"], -150.0)
        self.assertEqual(r["gap_unexplained"], 25.0)
        self.assertEqual(r["platform_value"], 680.0)
        self.assertEqual(r["gap_platform_minus_store"], 80.0)
        day1 = [x for x in r["per_day"] if x["date"] == "2026-10-01"][0]
        self.assertEqual((day1["store_n"], day1["analytics_n"], day1["matched_n"]), (2, 3, 2))

    def test_status_filter(self):
        r = measure.reconcile(measure.read_csv(os.path.join(EX, "store_orders.csv")),
                              measure.read_csv(os.path.join(EX, "ga4_purchases.csv")), statuses={"delivered"})
        self.assertEqual(r["store_orders"], 12)  # 16 orders − ORD-1003, 1008, 1011, 1014 (not delivered)

    def test_fixture_identity(self):
        r = measure.reconcile(measure.read_csv(os.path.join(EX, "store_orders.csv")),
                              measure.read_csv(os.path.join(EX, "ga4_purchases.csv")))
        self.assertAlmostEqual(r["gap_analytics_minus_store"], -1800.0)
        self.assertAlmostEqual(r["gap_located_by_id"] + r["gap_unexplained"], r["gap_analytics_minus_store"])
        self.assertAlmostEqual(r["gap_unexplained"], 610.0)


class CohortWeekly(unittest.TestCase):
    def test_cohort_tiny(self):
        # a: Jan + Feb, b: Jan only, c: Feb → Jan cohort [100%, 50%], Feb cohort [100%]
        with tempfile.TemporaryDirectory() as d:
            f = write_csv(d, "o.csv", ["customer_id", "date", "order_id", "value", "status"],
                          [["a", "2026-01-05", 1, 10, "delivered"], ["b", "2026-01-09", 2, 10, "delivered"],
                           ["a", "2026-02-07", 3, 10, "delivered"], ["c", "2026-02-10", 4, 10, "returned"]])
            r = measure.cohort(measure.read_csv(f))
            r2 = measure.cohort(measure.read_csv(f), {"delivered"})
        self.assertEqual([t["retention"] for t in r["table"]], [[1.0, 0.5], [1.0]])
        self.assertEqual([t["cohort"] for t in r2["table"]], ["2026-01"])

    def test_weekly_flags_and_ratios(self):
        md, r = measure.weekly(measure.read_csv(os.path.join(EX, "weekly_metrics.csv")))
        self.assertEqual(r["week"], "2026-11-02")
        self.assertIn("## Data checks", md)
        self.assertIn("CVR (orders ÷ sessions)", md)
        # delivered_orders: 178 vs avg(229, 227, 209, 190) = 213.75 → −16.7%, flagged vs the 4-week average (±15%)
        self.assertTrue(any(m[0] == "delivered_orders" for m in r["moves"]))

    def test_weekly_zero_metric_is_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            f = write_csv(d, "w.csv", ["week", "sessions", "orders"], [["2026-10-05", 100, 5], ["2026-10-12", 0, 4]])
            md, r = measure.weekly(measure.read_csv(f))
        self.assertTrue(any("fell to 0" in c for c in r["checks"]))


class SelfTestAndCli(unittest.TestCase):
    def test_selftest(self):
        ok, msg = measure.selftest()
        self.assertTrue(ok, msg)

    def test_cli_error_is_clean(self):
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = measure.main(["--json", "purchases", "--file", "/nonexistent.csv"])
        self.assertEqual(code, 2)
        self.assertIn('"error"', out.getvalue())


if __name__ == "__main__":
    unittest.main()
