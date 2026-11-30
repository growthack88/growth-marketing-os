"""Tests for Path 2 «من صوت العميل للإعلان والصفحة» (paths/voc-to-ad-and-page)."""
import csv
import os
import re
import shlex
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "paths", "voc-to-ad-and-page")
REF = os.path.join(PATH, "reference-output.md")
CSV = os.path.join(PATH, "data", "reviews.csv")

LINKS = ["Link 1 — Evidence", "Link 2 — Objection", "Link 3 — Selling angle",
         "Link 4 — Ad copy", "Link 5 — Page edit", "Link 6 — Test card"]


def load_reviews():
    with open(CSV, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(line for line in fh if not line.lstrip().startswith("#"))
        return {r["id"]: r["text"] for r in reader}


def section(text, start, end=None):
    i = text.index(start)
    j = text.index(end, i) if end else len(text)
    return text[i:j]


def fenced_after(text, marker):
    """The first ```text block after a marker string."""
    i = text.index(marker)
    m = re.search(r"```text\n(.*?)\n```", text[i:], re.S)
    return m.group(1)


class PathFiles(unittest.TestCase):
    def test_starter_files_exist_and_are_labelled_demo(self):
        for name in ("README.md", "reference-output.md", "data/reviews.csv",
                     "data/current-ad.md", "data/product-page.md"):
            p = os.path.join(PATH, name)
            self.assertTrue(os.path.isfile(p), name)
            if name != "README.md":
                with open(p, encoding="utf-8") as fh:
                    self.assertIn("DEMO DATA — fictional", fh.read(), name)


class ReferenceChain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(REF, encoding="utf-8") as fh:
            cls.ref = fh.read()
        cls.reviews = load_reviews()

    def test_every_cited_id_exists(self):
        ids = set(re.findall(r"\bR-\d{3}\b", self.ref))
        self.assertTrue(ids)
        missing = sorted(ids - set(self.reviews))
        self.assertEqual(missing, [], f"IDs cited but not in reviews.csv: {missing}")

    def test_quotes_match_their_rows(self):
        pairs = re.findall(r"\b(R-\d{3})\b\s*«([^»]+)»", self.ref)
        pairs += [(i, q) for q, i in re.findall(r"«([^»]+)»\s*\((R-\d{3})\)", self.ref)]
        self.assertGreaterEqual(len(pairs), 10)
        for rid, quote in pairs:
            for piece in quote.split("…"):
                piece = piece.strip()
                if piece:
                    self.assertIn(piece, self.reviews[rid], f"{rid}: «{quote}» is not in the row")

    def test_six_links_in_order(self):
        positions = [self.ref.find("## " + link) for link in LINKS]
        self.assertNotIn(-1, positions, f"missing link heading: {[l for l, p in zip(LINKS, positions) if p < 0]}")
        self.assertEqual(positions, sorted(positions))

    def test_each_link_has_its_content(self):
        obj = section(self.ref, "## " + LINKS[1], "## " + LINKS[2])
        self.assertGreaterEqual(len(set(re.findall(r"R-\d{3}", obj))), 5)
        self.assertIn("segment", obj.lower())
        ad = section(self.ref, "## " + LINKS[3], "## " + LINKS[4])
        self.assertIn("Egyptian Arabic", ad)
        self.assertIn("English", ad)
        page = section(self.ref, "## " + LINKS[4], "## " + LINKS[5])
        self.assertIn("Before", page)
        self.assertIn("After", page)
        card = section(self.ref, "## " + LINKS[5])
        for field in ("Hypothesis", "Primary metric", "Guardrail", "Decision rule", "Duration"):
            self.assertIn(field, card)

    def test_page_edit_before_text_is_the_real_page(self):
        page = section(self.ref, "## " + LINKS[4], "## " + LINKS[5])
        before = re.search(r"\*\*Before\*\*\s*\n\s*\n> (.+)", page).group(1).strip()
        with open(os.path.join(PATH, "data", "product-page.md"), encoding="utf-8") as fh:
            self.assertIn(before, fh.read())

    def test_tagger_output_is_real(self):
        pasted = fenced_after(self.ref, "voc_tag.py paths/voc-to-ad-and-page/data/reviews.csv")
        run = subprocess.run([sys.executable, os.path.join(ROOT, "skills", "customer-research", "scripts", "voc_tag.py"), CSV],
                             capture_output=True, text=True, cwd=ROOT, check=True).stdout.strip()
        self.assertEqual(pasted.strip(), run)

    def test_sample_size_output_is_real(self):
        cmd = re.search(r"(python3 skills/experiment-coach/scripts/exp_calc\.py ab [^\n`]+)", self.ref).group(1)
        pasted = fenced_after(self.ref, cmd)
        args = shlex.split(cmd)[1:]
        run = subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=ROOT, check=True).stdout.strip()
        self.assertEqual(pasted.strip(), run)
        n = re.search(r"([\d,]+) visitors PER ARM", run).group(1)
        self.assertIn(n, section(self.ref, "## " + LINKS[5]).split("```bash")[0])

    def test_baseline_matches_page_numbers(self):
        # product-page.md: 551 delivered ÷ 27,000 sessions = 2.04% → --baseline 0.0204
        self.assertAlmostEqual(551 / 27000, 0.0204, places=4)
        self.assertIn("--baseline 0.0204", self.ref)
        with open(os.path.join(PATH, "data", "product-page.md"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("27,000", page)
        self.assertIn("551", page)


if __name__ == "__main__":
    unittest.main()
