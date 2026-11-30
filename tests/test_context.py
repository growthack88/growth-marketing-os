"""Tests for skills/growth-context/scripts/context_check.py (stdlib unittest)."""
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "growth-context", "scripts", "context_check.py")
EXAMPLES = os.path.join(ROOT, "context", "examples")
TEMPLATE = os.path.join(ROOT, "context", "growth-context.template.md")

spec = importlib.util.spec_from_file_location("context_check", SCRIPT)
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


# A COD store file with a revenue conflict and missing fields.
# Hand-checked expectations for --task analytics:
#   required = 7 common + 14 analytics + 3 COD stage fields = 24
#   filled   = product, business_type, country, language, conversion,
#              revenue_counts_at (filled but conflicting), order_placed, ads_report_uses = 8
#   missing  = 24 - 8 = 16
#   blocking = revenue at two stages + no currency + no timezone + COD stages missing = 4
#   warnings = the declared conflict + the typo field "curency" = 2
BROKEN = """# Growth context — broken (test fixture)

## Business
- product: Phone cases
- business_type: cod-ecommerce
- country: Egypt
- language: Arabic

## Metric definitions
- conversion: order placed
- revenue_counts_at: placed and delivered
- currency:
- curency: EGP
- order_placed: Shopify order created
- ads_report_uses: placed

## Known gaps / conflicts
- conflict: ads say 300 sales, courier says 190
"""


class TestExamples(unittest.TestCase):
    def test_three_examples_exist(self):
        names = sorted(f for f in os.listdir(EXAMPLES) if f.endswith(".growth-context.md"))
        self.assertEqual(names, ["agency.growth-context.md", "cod-store.growth-context.md",
                                 "saas.growth-context.md"])

    def test_examples_are_demo_data(self):
        for fn in os.listdir(EXAMPLES):
            self.assertIn("DEMO DATA — fictional", read(os.path.join(EXAMPLES, fn)), fn)

    def test_examples_ready_for_every_task_and_no_blocking(self):
        for fn in os.listdir(EXAMPLES):
            r = cc.check_text(read(os.path.join(EXAMPLES, fn)))
            self.assertEqual(r["blocking"], 0, (fn, r["issues"]))
            self.assertEqual(r["missing_sections"], [], fn)
            for task, rep in r["tasks"].items():
                self.assertTrue(rep["ready"], (fn, task, rep["missing"]))
            self.assertEqual(r["questions"], [], fn)
            self.assertFalse(any(i["kind"] == "unknown-field" for i in r["issues"]), fn)

    def test_cod_example_hand_checked(self):
        # COD rules on; ads + store count placed, revenue counts delivered -> 2 mismatch warnings,
        # plus 1 declared conflict = 3 issues. analytics = 7 + 14 + 3 COD = 24 fields.
        r = cc.check_text(read(os.path.join(EXAMPLES, "cod-store.growth-context.md")))
        self.assertTrue(r["cod_rules"])
        self.assertEqual(r["tasks"]["analytics"]["required"], 24)
        kinds = sorted((i["kind"], i["field"]) for i in r["issues"])
        self.assertEqual(kinds, [("declared-conflict", "conflict"),
                                 ("mismatch", "ads_report_uses"),
                                 ("mismatch", "store_report_uses")])
        self.assertEqual(len(r["declared_gaps"]), 2)

    def test_saas_example_hand_checked(self):
        # Not COD: order stage fields are n/a; analytics = 7 + 14 = 21; ads count trial vs revenue paid.
        r = cc.check_text(read(os.path.join(EXAMPLES, "saas.growth-context.md")))
        self.assertFalse(r["cod_rules"])
        rep = r["tasks"]["analytics"]
        self.assertEqual(rep["required"], 21)
        self.assertEqual([(i["kind"], i["field"]) for i in r["issues"]], [("mismatch", "ads_report_uses")])

    def test_agency_example_hand_checked(self):
        # Three currencies (AED, SAR, EGP) with an fx_rule -> fx_rule becomes required and is filled.
        r = cc.check_text(read(os.path.join(EXAMPLES, "agency.growth-context.md")))
        self.assertEqual(r["issues"], [])
        self.assertIn("fx_rule", r["tasks"]["analytics"]["filled"])
        self.assertEqual(r["tasks"]["analytics"]["required"], 22)  # 7 + 14 + fx_rule


class TestBrokenFixture(unittest.TestCase):
    def setUp(self):
        self.r = cc.check_text(BROKEN, ["analytics"])

    def test_counts(self):
        rep = self.r["tasks"]["analytics"]
        self.assertEqual(rep["required"], 24)
        self.assertEqual(len(rep["filled"]), 8)
        self.assertEqual(len(rep["missing"]), 16)
        self.assertFalse(rep["ready"])

    def test_conflicts_and_missing_definitions(self):
        kinds = {(i["kind"], i["field"]) for i in self.r["issues"]}
        self.assertIn(("conflict", "revenue_counts_at"), kinds)
        self.assertIn(("missing-definition", "currency"), kinds)
        self.assertIn(("missing-definition", "timezone"), kinds)
        self.assertIn(("missing-definition", "order_confirmed"), kinds)
        self.assertIn(("declared-conflict", "conflict"), kinds)
        self.assertIn(("unknown-field", "curency"), kinds)
        self.assertEqual(self.r["blocking"], 4)
        self.assertEqual(len(self.r["issues"]), 6)

    def test_minimum_questions(self):
        qs = self.r["questions"]
        self.assertLessEqual(len(qs), 5)
        # blocking groups first, in the order the issues were found
        self.assertEqual([q["group"] for q in qs[:3]], ["revenue", "money", "cod"])
        self.assertIn("currency", qs[1]["fields"])
        self.assertIn("timezone", qs[1]["fields"])
        self.assertTrue(self.r["questions_later"])

    def test_arabic_questions(self):
        r = cc.check_text(BROKEN, ["analytics"], lang="ar")
        self.assertIn("إيراد", r["questions"][0]["question"])

    def test_duplicate_key_conflict(self):
        text = "## Metric definitions\n- currency: EGP\n- timezone: Africa/Cairo\n- currency: SAR\n"
        r = cc.check_text(text, ["analytics"])
        self.assertIn(("conflict", "currency"), {(i["kind"], i["field"]) for i in r["issues"]})

    def test_two_currencies_need_fx_rule(self):
        text = "## Metric definitions\n- currency: EGP and USD\n- timezone: Africa/Cairo\n"
        r = cc.check_text(text, ["analytics"])
        self.assertIn(("conflict", "fx_rule"), {(i["kind"], i["field"]) for i in r["issues"]})
        self.assertIn("fx_rule", r["tasks"]["analytics"]["missing"])

    def test_gross_and_net(self):
        text = "## Metric definitions\n- revenue_basis: gross in Shopify, net in finance\n"
        r = cc.check_text(text, ["analytics"])
        self.assertIn(("conflict", "revenue_basis"), {(i["kind"], i["field"]) for i in r["issues"]})


class TestParsingRules(unittest.TestCase):
    def test_template_is_all_missing(self):
        r = cc.check_text(read(TEMPLATE))
        self.assertEqual(r["missing_sections"], [])
        for rep in r["tasks"].values():
            self.assertEqual(rep["filled"], [])
        self.assertEqual(len(r["questions"]), 5)

    def test_status_values(self):
        self.assertEqual(cc.status(""), "missing")
        self.assertEqual(cc.status("[needs data]"), "missing")
        self.assertEqual(cc.status("TBD"), "missing")
        self.assertEqual(cc.status("n/a"), "n/a")
        self.assertEqual(cc.status("EGP"), "filled")

    def test_stages_ignore_brackets(self):
        self.assertEqual(cc.stages_in("delivered (not placed)"), ["delivered"])
        self.assertEqual(cc.stages_in("placed and delivered"), ["placed", "delivered"])
        self.assertEqual(cc.stages_in("متسلّم"), ["delivered"])

    def test_continuation_lines(self):
        p = cc.parse("## Business\n- icp: women 25-45\n  who pay cash on delivery\n- country: Egypt\n")
        self.assertEqual(p["fields"]["icp"], "women 25-45 who pay cash on delivery")
        self.assertEqual(p["fields"]["country"], "Egypt")


class TestCli(unittest.TestCase):
    def run_cli(self, *args):
        out = io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out):
            try:
                cc.main(list(args))
            except SystemExit as e:
                code = e.code or 0
        return code, out.getvalue()

    def test_json_output(self):
        code, out = self.run_cli("check", os.path.join(EXAMPLES, "saas.growth-context.md"), "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["business_type"], "saas")
        self.assertEqual(set(data["tasks"]), set(cc.TASKS))

    def test_strict_exit_code_and_bare_path(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
            fh.write(BROKEN)
        try:
            code, out = self.run_cli(fh.name, "--task", "analytics", "--strict")
            self.assertEqual(code, 1)
            self.assertIn("Minimum questions to ask", out)
        finally:
            os.unlink(fh.name)

    def test_selftest(self):
        code, out = self.run_cli("selftest")
        self.assertEqual(code, 0)
        self.assertIn("3 example file(s) clean", out)


if __name__ == "__main__":
    unittest.main()
