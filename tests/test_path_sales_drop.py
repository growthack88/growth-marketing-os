"""End-to-end test for Path 1 «المبيعات نزلت ليه؟» (paths/sales-drop)."""
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "paths", "sales-drop")


class SalesDropPath(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Run a copy so the committed outputs/report.md is compared, not overwritten.
        cls.tmp = tempfile.mkdtemp()
        dst = os.path.join(cls.tmp, "paths", "sales-drop")
        shutil.copytree(os.path.join(PATH, "data"), os.path.join(dst, "data"))
        shutil.copy(os.path.join(PATH, "run.sh"), dst)
        shutil.copytree(os.path.join(ROOT, "skills", "analytics-measurement", "scripts"),
                        os.path.join(cls.tmp, "skills", "analytics-measurement", "scripts"))
        out = subprocess.run(["bash", os.path.join(dst, "run.sh")], capture_output=True, text=True)
        cls.returncode, cls.stderr = out.returncode, out.stderr
        cls.report = open(os.path.join(dst, "outputs", "report.md"), encoding="utf-8").read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_runs(self):
        self.assertEqual(self.returncode, 0, self.stderr)

    def test_planted_issue_is_reported_first(self):
        qa = self.report.index("## 1. Measurement QA")
        first_bullet = self.report[qa:].split("\n- ", 1)[1]
        self.assertTrue(first_bullet.startswith("**FAIL — tracking gap"), first_bullet[:120])
        for d in ("2026-10-20", "2026-10-21", "2026-10-22", "2026-10-23"):
            self.assertIn(d, first_bullet.split("\n")[0])
        # QA comes before any decomposition
        self.assertLess(qa, self.report.index("## 3. Decomposition"))

    def test_decomposition_present_and_adjusted(self):
        self.assertIn("### 3a. QA-adjusted", self.report)
        self.assertIn("B uses 10 days", self.report)
        for label in ("Traffic (sessions)", "Conversion (orders ÷ sessions)", "AOV (order value ÷ orders)",
                      "Delivery rate (delivered value ÷ order value)"):
            self.assertIn(label, self.report)
        self.assertIn("check: sum − change = 0", self.report)
        self.assertIn("The largest negative factor is **Delivery rate", self.report)
        self.assertIn("concentrated in **tiktok**", self.report)

    def test_committed_report_matches_fresh_run(self):
        committed = open(os.path.join(PATH, "outputs", "report.md"), encoding="utf-8").read()
        self.assertEqual(committed, self.report, "outputs/report.md is stale: run paths/sales-drop/run.sh")

    def test_limits_and_next_step(self):
        self.assertIn("## 6. Limits of this conclusion", self.report)
        self.assertIn("## 7. First check, then first experiment", self.report)


if __name__ == "__main__":
    unittest.main()
