"""Tests for the failed-experiments bank: cases.js sync, case fields, tags, issue form."""
import importlib.util
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, "failed-experiments")
CASES_DIR = os.path.join(BANK, "cases")
FORM = os.path.join(ROOT, ".github", "ISSUE_TEMPLATE", "failed-experiment.yml")

spec = importlib.util.spec_from_file_location("build_failed_index", os.path.join(ROOT, "scripts", "build_failed_index.py"))
bfi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bfi)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def case_files():
    return sorted(f for f in os.listdir(CASES_DIR) if f.endswith(".md") and not f.upper().startswith("README"))


class CasesJsInSync(unittest.TestCase):
    def test_cases_js_matches_markdown(self):
        expected = bfi.build_js(bfi.load_cases())
        self.assertEqual(read(os.path.join(BANK, "cases.js")), expected,
                         "cases.js is out of date: run python3 scripts/build_failed_index.py")

    def test_every_case_file_is_in_cases_js(self):
        js = read(os.path.join(BANK, "cases.js"))
        for fn in case_files():
            self.assertIn('"cases/' + fn + '"', js)


class CaseFields(unittest.TestCase):
    def test_template_lists_the_same_sections(self):
        template = read(os.path.join(BANK, "CASE_TEMPLATE.md"))
        headings = re.findall(r"^## +(.+?)\s*$", template, re.M)
        self.assertEqual(headings, [h for _, h in bfi.SECTIONS])
        for field in bfi.META_FIELDS:
            self.assertRegex(template, r"(?m)^" + field + r":", field)

    def test_every_case_has_all_fields(self):
        files = case_files()
        self.assertTrue(files, "the bank needs at least one case")
        for fn in files:
            with self.subTest(case=fn):
                case = bfi.parse_case(read(os.path.join(CASES_DIR, fn)), fn)
                for key, _ in bfi.SECTIONS:
                    self.assertTrue(case["sections"][key].strip(), key)
                for field in bfi.META_FIELDS:
                    self.assertIn(field, case)
                self.assertIn(case["area"], bfi.AREAS)
                self.assertIn(case["evidence_level"], bfi.EVIDENCE_LEVELS)

    def test_educational_cases_are_tagged(self):
        for fn in case_files():
            text = read(os.path.join(CASES_DIR, fn))
            case = bfi.parse_case(text, fn)
            with self.subTest(case=fn):
                if fn.startswith("edu-") or case["id"].startswith("edu-"):
                    self.assertTrue(case["educational"], "edu- cases must set educational: true")
                if case["educational"]:
                    self.assertIn("DEMO DATA", text)
                    self.assertIn("fictional", text.lower())
                    self.assertTrue(case["id"].startswith("edu-"))
                else:
                    self.assertTrue(case["evidence_link"], "real cases need an evidence_link")

    def test_parser_rejects_incomplete_cases(self):
        good = read(os.path.join(CASES_DIR, case_files()[0]))
        broken = [
            good.replace("## Alternative explanations", "## Other ideas"),   # section missing
            good.replace("educational: true", "educational: yes"),           # bad flag
            good.replace("evidence_level: E2", "evidence_level: high"),      # bad level
            good.replace("DEMO DATA", "Demo"),                               # untagged fiction
            good.replace("educational: true", "educational: false"),         # real but no evidence link
            good.split("---", 2)[2],                                         # no front matter
        ]
        for text in broken:
            with self.assertRaises(bfi.CaseError):
                bfi.parse_case(text, "broken")


class IssueForm(unittest.TestCase):
    """Parsed simply (no PyYAML): collect `id:` values and check the confirmation box."""

    def setUp(self):
        self.text = read(FORM)
        self.ids = re.findall(r"(?m)^\s+id:\s*([A-Za-z0-9_-]+)\s*$", self.text)

    def test_has_every_template_field(self):
        for key, _ in bfi.SECTIONS:
            self.assertIn(key, self.ids)
        for field in ("title", "area", "market", "business_type", "evidence_level", "date",
                      "contributor", "evidence_link"):
            self.assertIn(field, self.ids)

    def test_section_fields_are_required(self):
        blocks = re.split(r"(?m)^  - type:", self.text)
        for key, _ in bfi.SECTIONS:
            block = next(b for b in blocks if re.search(r"(?m)^\s+id:\s*" + key + r"\s*$", b))
            self.assertIn("required: true", block, key)

    def test_confirmation_numbers_real_and_publishable(self):
        self.assertIn("confirmation", self.ids)
        block = self.text.split("id: confirmation", 1)[1]
        item_type = self.text.split("id: confirmation", 1)[0].rsplit("- type:", 1)[1].strip()
        self.assertEqual(item_type, "checkboxes")
        self.assertRegex(block, r"real")
        self.assertRegex(block, r"publish")
        self.assertIn("required: true", block)

    def test_area_options_match_builder(self):
        block = self.text.split("id: area", 1)[1].split("- type:", 1)[0]
        options = re.findall(r"(?m)^\s+- ([a-z]+)\s*$", block)
        self.assertEqual(options, bfi.AREAS)

    def test_evidence_options_match_scale(self):
        block = self.text.split("id: evidence_level", 1)[1].split("- type:", 1)[0]
        levels = re.findall(r"(?m)^\s+- (E\d) ·", block)
        self.assertEqual(levels, list(bfi.EVIDENCE_LEVELS))


if __name__ == "__main__":
    unittest.main()
