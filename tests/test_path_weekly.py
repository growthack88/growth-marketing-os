"""Tests for paths/weekly-growth-meeting/weekly.py: two-week carry-over, sections, no empty section."""
import datetime as dt
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "paths", "weekly-growth-meeting")
SCRIPT = os.path.join(PATH, "weekly.py")

spec = importlib.util.spec_from_file_location("weekly", SCRIPT)
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)


def sections(page):
    """Split the page into {heading: body} for the five required sections."""
    out = {}
    for i, h in enumerate(W.SECTIONS):
        start = page.index(h) + len(h)
        nxt = [page.index(x) for x in W.SECTIONS[i + 1:] if x in page]
        end = min(nxt) if nxt else len(page)
        out[h] = page[start:end].strip()
    return out


class TestTwoWeeks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.c1_path = os.path.join(cls.tmp, "carry-over-week-1.json")
        cls.p1, cls.c1 = W.run(os.path.join(PATH, "data"), os.path.join(cls.tmp, "week-1.md"), cls.c1_path,
                               week=1, week_ending=dt.date(2026, 11, 22))
        cls.p2, cls.c2 = W.run(os.path.join(PATH, "data", "week-2"), os.path.join(cls.tmp, "week-2.md"),
                               os.path.join(cls.tmp, "carry-over-week-2.json"), carry_in=cls.c1_path)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_all_sections_present_and_not_empty(self):
        for page in (self.p1, self.p2):
            body = sections(page)
            self.assertEqual(len(body), 5)
            for h, text in body.items():
                self.assertTrue(text, f"empty section {h}")

    def test_week_2_follows_week_1(self):
        self.assertEqual(self.c2["week"], 2)
        self.assertEqual(self.c2["week_ending"], "2026-11-29")
        self.assertIn("week 2 (ending 2026-11-29)", self.p2)

    def test_open_decision_carries_over(self):
        # Week 1 opens D-1-1, D-1-2, D-1-3; week 2's decisions.csv closes 1 and 2 → D-1-3 still open.
        ids = [d["id"] for d in self.c1["open_decisions"]]
        self.assertEqual(ids, ["D-1-1", "D-1-2", "D-1-3"])
        carried = sections(self.p2)[W.SECTIONS[4]]
        self.assertIn("D-1-3", carried)
        self.assertIn("Still open", carried)
        self.assertRegex(carried, r"D-1-1 done")
        self.assertIn("D-1-3", [d["id"] for d in self.c2["open_decisions"]])
        self.assertNotIn("D-1-1", [d["id"] for d in self.c2["open_decisions"]])

    def test_running_experiment_carries_over(self):
        self.assertIn("EXP-09", [e["id"] for e in self.c1["running_experiments"]])
        carried = sections(self.p2)[W.SECTIONS[4]]
        self.assertIn("EXP-09 300→520/700 (running)", carried)
        self.assertIn("EXP-05 5200→9300/9000 (finished)", carried)
        # last week's next experiment is checked
        self.assertEqual(self.c1["next_experiment"]["id"], "EXP-10")
        self.assertIn("EXP-10", carried)
        self.assertIn("started", carried)

    def test_last_week_numbers_from_carry_over(self):
        changed = sections(self.p2)[W.SECTIONS[0]]
        # delivered_orders: week 1 = 236 (carry-over), week 2 = 276 → +40 (+16.9%)
        self.assertIn("| delivered_orders (orders) | 236 ¹ | 276 | +40 (+16.9%)", changed)

    def test_readout_against_rule(self):
        learned1 = sections(self.p1)[W.SECTIONS[1]]
        self.assertIn("**pass** → Roll v2 to all orders", learned1)          # 0.835 ≥ 0.82
        self.assertIn("**in between** → Rerun once with one change", learned1)  # 395 ≤ 402 < 410
        learned2 = sections(self.p2)[W.SECTIONS[1]]
        self.assertIn("EXP-05", learned2)                                      # 2.7 < 2.8 → fail
        self.assertIn("team decision differs", learned2)
        self.assertNotIn("EXP-07", learned2)                                   # reviewed in week 1

    def test_next_experiment_has_owner_and_due(self):
        nxt = sections(self.p2)[W.SECTIONS[3]]
        self.assertIn("EXP-11", nxt)
        self.assertRegex(nxt, r"owner \*\*Hany\*\*, due \*\*2026-12-13\*\*")

    def test_goal_from_carry_over_when_no_goal_file(self):
        self.assertFalse(os.path.exists(os.path.join(PATH, "data", "week-2", "goal.md")))
        self.assertIn("`delivered_orders` to 300 a week", self.p2)

    def test_committed_outputs_match(self):
        for name, page in (("week-1.md", self.p1), ("week-2.md", self.p2)):
            with open(os.path.join(PATH, "outputs", name), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), page, f"outputs/{name} is stale: re-run weekly.py")
        with open(os.path.join(PATH, "outputs", "carry-over-week-1.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), self.c1)


class TestEdgeCases(unittest.TestCase):
    def test_rule_parsing(self):
        self.assertTrue(W.check(">= 82%", 0.82))
        self.assertTrue(W.check("< 395", 394.9))
        with self.assertRaises(ValueError):
            W.check("about 400", 400)

    def test_not_ready_when_sample_short(self):
        r = W.readout({"sample_needed": "1000", "sample_reached": "400", "result": "0.9",
                       "pass_if": ">= 0.8", "fail_if": "< 0.7"})
        self.assertEqual(r["verdict"], "not ready")

    def test_empty_week_has_no_empty_section(self):
        tmp = tempfile.mkdtemp()
        try:
            with open(os.path.join(tmp, "week-metrics.csv"), "w") as fh:
                fh.write("metric,this_week,last_week,unit,better,owner\nsessions,100,100,visits,up,A\n")
            with open(os.path.join(tmp, "experiment-log.csv"), "w") as fh:
                fh.write("id,name,owner,status,pass_if,fail_if\n")
            page, co = W.run(tmp, None, None, week=1, week_ending=dt.date(2026, 1, 4))
            for h, text in sections(page).items():
                self.assertTrue(text, h)
            self.assertIn("[needs data]", page)
            self.assertEqual(co["open_decisions"], [])
        finally:
            shutil.rmtree(tmp)

    def test_cli_selftest(self):
        p = subprocess.run([sys.executable, SCRIPT, "selftest"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)

    def test_first_run_needs_date(self):
        p = subprocess.run([sys.executable, SCRIPT, "run", "--data", os.path.join(PATH, "data")],
                           capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("--week-ending", p.stderr)


if __name__ == "__main__":
    unittest.main()
