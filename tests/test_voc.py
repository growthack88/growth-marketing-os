"""Tests for skills/customer-research/scripts/voc_tag.py (stdlib unittest)."""
import csv
import importlib.util
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "customer-research", "scripts", "voc_tag.py")
DEMO = os.path.join(ROOT, "skills", "customer-research", "examples", "reviews-demo.csv")

spec = importlib.util.spec_from_file_location("voc_tag", SCRIPT)
voc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voc)

TAGS = voc.load_tags()


def write_csv(rows, header=("id", "source", "text", "rating", "segment", "date")):
    fh = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8", newline="")
    w = csv.writer(fh)
    w.writerow(header)
    w.writerows(rows)
    fh.close()
    return fh.name


class Normalisation(unittest.TestCase):
    def test_alef_ya_ta_marbuta_tashkeel(self):
        self.assertEqual(voc.normalize("أَصْليّة"), "اصليه")
        self.assertEqual(voc.normalize("إسفنج آمن"), "اسفنج امن")
        self.assertEqual(voc.normalize("مستشفى"), "مستشفي")
        self.assertEqual(voc.normalize("مسؤول"), "مسوول")

    def test_tatweel_stretching_digits_case(self):
        self.assertEqual(voc.normalize("غـــالي"), "غالي")
        self.assertEqual(voc.normalize("غاااالي"), "غالي")
        self.assertEqual(voc.normalize("٦٥٠ جنيه"), "650 جنيه")
        self.assertEqual(voc.normalize("SCAM  Page"), "scam page")

    def test_spelling_variants_hit_same_tag(self):
        for text in ("الصورة", "الصوره", "الصُّورة"):
            self.assertIn(("objection", "trust"), voc.tag_text("مش زي " + text, TAGS), text)

    def test_clitics_are_stripped(self):
        self.assertIn(("motive", "pain_relief"), voc.tag_text("والرقبة بقت أحسن", TAGS))
        self.assertIn(("objection", "payment_cod"), voc.tag_text("مسمحش بفتح الطرد", TAGS))


class Tagging(unittest.TestCase):
    def test_english_and_arabic(self):
        self.assertIn(("objection", "price"), voc.tag_text("way overpriced", TAGS))
        self.assertIn(("objection", "price"), voc.tag_text("السعر غالي", TAGS))
        self.assertIn(("objection", "delivery"), voc.tag_text("الطلب اتأخر أسبوع", TAGS))
        self.assertIn(("objection", "trust"), voc.tag_text("I got scammed before", TAGS))
        self.assertIn(("alternative", "marketplaces"), voc.tag_text("cheaper on Noon", TAGS))

    def test_gulf_phrases(self):
        self.assertIn(("objection", "support"), voc.tag_text("ما يردون على الواتساب", TAGS))
        self.assertIn(("objection", "trust"), voc.tag_text("مو مثل الصورة", TAGS))

    def test_whole_word_keyword(self):
        self.assertIn(("objection", "payment_cod"), voc.tag_text("is COD available", TAGS))
        self.assertNotIn(("objection", "payment_cod"), voc.tag_text("promo code please", TAGS))

    def test_neutral_text_untagged(self):
        self.assertEqual(voc.tag_text("فيه ألوان تانية؟", TAGS), {})

    def test_negation_is_flagged_not_hidden(self):
        found = voc.tag_text("مش غالي خالص", TAGS)
        self.assertTrue(found[("objection", "price")]["negated"])
        found = voc.tag_text("ومش مريحة", TAGS)
        self.assertTrue(found[("motive", "comfort_sleep")]["negated"])
        # a plain hit elsewhere in the row clears the flag
        found = voc.tag_text("مش زي الصورة", TAGS)
        self.assertFalse(found[("objection", "trust")]["negated"])

    def test_add_tags_merges(self):
        extra = {"motive": {"posture": {"label_en": "Posture", "keywords": ["posture", "ضهري مفرود"]}}}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
            json.dump(extra, fh, ensure_ascii=False)
        tags = voc.load_tags(add_path=fh.name)
        os.unlink(fh.name)
        self.assertIn(("motive", "posture"), tags)
        self.assertIn(("objection", "price"), tags)


class TopObjection(unittest.TestCase):
    # Hand-checked set (6 rows):
    #   price    → H1 «غالي», H2 «expensive», H5 «كتير عليها»           = 3 rows → 3/6 = 50.0%
    #   delivery → H3 «اتأخر», H4 «late»                               = 2 rows
    #   trust    → H2 «legit»                                         = 1 row
    #   untagged → H6
    #   price segments: a 2 (H1, H5), b 1 (H2) → most affected = a
    ROWS = [
        ("H1", "comment", "غالي أوي", "", "a", ""),
        ("H2", "review", "Is it legit? Looks expensive", "2", "b", ""),
        ("H3", "review", "الطلب اتأخر", "1", "b", ""),
        ("H4", "review", "Delivery was late", "2", "a", ""),
        ("H5", "comment", "650 كتير عليها", "", "a", ""),
        ("H6", "whatsapp", "فيه لون أزرق؟", "", "", ""),
    ]

    def setUp(self):
        self.path = write_csv(self.ROWS)
        self.res = voc.analyze(voc.read_rows(self.path), TAGS)

    def tearDown(self):
        os.unlink(self.path)

    def test_counts_and_share(self):
        counts = {t["tag"]: t["count"] for t in self.res["table"] if t["kind"] == "objection"}
        self.assertEqual(counts, {"price": 3, "delivery": 2, "trust": 1})
        top = self.res["top_objection"]
        self.assertEqual(top["tag"], "price")
        self.assertEqual(top["ids"], ["H1", "H2", "H5"])
        self.assertAlmostEqual(top["share"], 0.5)
        self.assertEqual(top["top_segment"], "a")
        self.assertEqual(top["co_occurs"], {"trust": 1})

    def test_untagged_listed(self):
        self.assertEqual([u["id"] for u in self.res["untagged"]], ["H6"])
        self.assertEqual(self.res["tagged"], 5)

    def test_tie_breaks_on_lower_rating(self):
        # price 1 row (rating 4), delivery 1 row (rating 1) → delivery wins the tie
        path = write_csv([("T1", "r", "غالي", "4", "", ""), ("T2", "r", "اتأخر", "1", "", "")])
        res = voc.analyze(voc.read_rows(path), TAGS)
        os.unlink(path)
        self.assertEqual(res["top_objection"]["tag"], "delivery")
        self.assertEqual(res["top_objection"]["tied_with"], ["price"])


class CsvAndCli(unittest.TestCase):
    def test_missing_column_is_clear_error(self):
        path = write_csv([("1", "x")], header=("id", "source"))
        with self.assertRaises(ValueError) as ctx:
            voc.read_rows(path)
        os.unlink(path)
        self.assertIn("text", str(ctx.exception))

    def test_duplicate_id_and_bad_rating(self):
        path = write_csv([("A", "s", "غالي", "", "", ""), ("A", "s", "late", "", "", "")])
        with self.assertRaises(ValueError):
            voc.read_rows(path)
        os.unlink(path)
        path = write_csv([("A", "s", "غالي", "five", "", "")])
        with self.assertRaises(ValueError):
            voc.read_rows(path)
        os.unlink(path)

    def test_comment_lines_skipped(self):
        rows = voc.read_rows(DEMO)
        self.assertEqual(len(rows), 40)
        self.assertEqual(rows[0]["id"], "R-001")

    def test_demo_top_objection_and_json(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = voc.main([DEMO, "--json"])
        self.assertEqual(code, 0)
        res = json.loads(buf.getvalue())
        self.assertEqual(res["rows"], 40)
        self.assertEqual(res["top_objection"]["tag"], "trust")
        self.assertEqual(len(res["top_objection"]["ids"]), 9)
        self.assertEqual([u["id"] for u in res["untagged"]], ["R-030", "R-032", "R-035", "R-039"])

    def test_example_output_is_current(self):
        """examples/voc-tag-output.md must be the real, current output of the script."""
        buf = io.StringIO()
        with redirect_stdout(buf):
            voc.main([DEMO])
        with open(os.path.join(ROOT, "skills", "customer-research", "examples", "voc-tag-output.md"),
                  encoding="utf-8") as fh:
            saved = fh.read()
        self.assertIn(buf.getvalue().strip(), saved)

    def test_selftest(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(voc.main(["selftest"]), 0)


if __name__ == "__main__":
    unittest.main()
