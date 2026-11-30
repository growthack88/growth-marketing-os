"""Tests for skills/content-studio/scripts (claim_check.py, voice_profile.py). Stdlib only."""
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "content-studio" / "scripts"
EXAMPLES = ROOT / "skills" / "content-studio" / "examples"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # so the scripts' doctest selftests can find themselves
    spec.loader.exec_module(mod)
    return mod


cc = load("claim_check")
vp = load("voice_profile")


def check(draft, *sources):
    srcs = [cc.Source(f"src{i}.md", s) for i, s in enumerate(sources, start=1)]
    return cc.check_text(draft, srcs)


def find(claims, ctype, text=None):
    for c in claims:
        if c["type"] == ctype and (text is None or c["claim"] == text):
            return c
    raise AssertionError(f"no {ctype} claim {text!r} in {[(c['type'], c['claim']) for c in claims]}")


class Normalisation(unittest.TestCase):
    def test_arabic_indic_digits(self):
        self.assertEqual(cc.normalize_digits("٤٠٪ من ١٬٢٠٠ و ٣٫٥"), "40% من 1,200 و 3.5")

    def test_persian_digits(self):
        self.assertEqual(cc.normalize_digits("۱۲۳"), "123")

    def test_arabic_letters(self):
        self.assertEqual(cc.normalize("أحمد إبراهيم آمنة مدرسة مستشفى"), "احمد ابراهيم امنه مدرسه مستشفي")
        self.assertEqual(cc.normalize("مُـــمْتاز"), "ممتاز")


class ClaimDetection(unittest.TestCase):
    def test_english_claims(self):
        claims = check("We grew revenue 35% in 2025 and sold 1,200 units at $19.", "nothing here")
        self.assertEqual(find(claims, "percent", "35%")["status"], "UNVERIFIED")
        self.assertEqual(find(claims, "date", "2025")["status"], "UNVERIFIED")
        self.assertEqual(find(claims, "number", "1,200")["status"], "UNVERIFIED")
        self.assertEqual(find(claims, "money", "19")["status"], "UNVERIFIED")
        self.assertEqual(find(claims, "experience")["claim"], "we grew")

    def test_arabic_claims_and_patterns(self):
        claims = check("ساعدت 50 محل يزودوا مبيعاتهم.\nعملائي قالوا إن الخدمة غيرت حياتهم.\nزبون قال إنه مبسوط.",
                       "ملاحظات عن الإطلاق")
        self.assertEqual(find(claims, "experience", "ساعدت")["status"], "UNVERIFIED")
        self.assertEqual(find(claims, "testimonial", "عملايي قالوا")["status"], "UNVERIFIED")
        self.assertEqual(find(claims, "testimonial", "زبون قال")["status"], "UNVERIFIED")
        self.assertEqual(find(claims, "number", "50")["status"], "UNVERIFIED")

    def test_arabic_indic_digits_trace_to_western(self):
        # draft in Arabic-Indic digits, source in Western digits, and the reverse
        claims = check("٣١ محل دفعوا من ١٢٠، والسعر ٩٩ جنيه.", "31 من 120 محل دفعوا. السعر 99 جنيه.")
        self.assertEqual(find(claims, "number", "31")["status"], "TRACED")
        self.assertEqual(find(claims, "number", "120")["status"], "TRACED")
        self.assertEqual(find(claims, "money", "99")["status"], "TRACED")
        claims = check("40% of shops renewed.", "٤٠٪ من المحلات جددوا")
        self.assertEqual(find(claims, "percent", "40%")["status"], "TRACED")

    def test_percent_words_and_units(self):
        claims = check("التحويل 12 في المية.", "conversion was 12%")
        self.assertEqual(find(claims, "percent")["status"], "TRACED")
        claims = check("التحويل 12%.", "we called 12 shops")
        c = find(claims, "percent")
        self.assertEqual(c["status"], "PARTIAL")  # same value, different unit

    def test_multipliers(self):
        claims = check("بعنا 1.2 ألف قطعة.", "sold 1200 pieces")
        self.assertEqual(find(claims, "number")["status"], "TRACED")
        claims = check("We hit 3k users.", "3,000 users signed up")
        self.assertEqual(find(claims, "number")["status"], "TRACED")

    def test_ignored_tokens(self):
        claims = check("1. أول خطوة\nكما قال في INT-2 @12:40 بالظبط", "x")
        self.assertEqual(claims, [])


class Tracing(unittest.TestCase):
    NOTES = ("DEMO DATA — fictional\n"
             "INT-5 @11:15: «مكسوفة أكلم الزبون في الفلوس، الرسالة بتتكلم بدالي»\n"
             "38 shops tried it for 30 days and 11 paid.\n")

    def test_invented_number_is_flagged(self):
        claims = check("38 shops tried it and collections rose 40%.", self.NOTES)
        self.assertEqual(find(claims, "number", "38")["status"], "TRACED")
        bad = find(claims, "percent", "40%")
        self.assertEqual(bad["status"], "UNVERIFIED")
        self.assertEqual(cc.summarize(claims)["verdict"], "FAIL")

    def test_traced_quote_passes_with_line(self):
        claims = check("قالتلي: «مكسوفة أكلم الزبون في الفلوس، الرسالة بتتكلم بدالي»", self.NOTES)
        q = find(claims, "quote")
        self.assertEqual(q["status"], "TRACED")
        self.assertEqual(q["source_line"], 2)
        self.assertEqual(q["source_file"], "src1.md")

    def test_reworded_quote_is_partial(self):
        claims = check("«الرسالة بتتكلم بدالي لما أكون مكسوفة أكلم الزبون»", self.NOTES)
        self.assertEqual(find(claims, "quote")["status"], "PARTIAL")

    def test_invented_quote_is_unverified(self):
        claims = check('A customer told us: "this app saved my business".', self.NOTES)
        self.assertEqual(find(claims, "quote")["status"], "UNVERIFIED")
        self.assertEqual(find(claims, "testimonial")["status"], "UNVERIFIED")

    def test_markers(self):
        claims = check("Collections rise 35% [needs data].\nMarket is 2 million shops. [source: CAPMAS 2024 report]",
                       self.NOTES)
        self.assertEqual(find(claims, "percent")["status"], "MARKED")
        self.assertEqual(find(claims, "number", "2")["status"], "CITED")
        self.assertEqual(cc.summarize(claims)["UNVERIFIED"], 0)

    def test_computed(self):
        # 11/38*100 = 28.947… → shown as 29% (0 decimals, tolerance 0.5)
        ok = check("29% kept paying [computed: 11/38*100].", self.NOTES)
        self.assertEqual(find(ok, "percent")["status"], "TRACED")
        wrong = check("35% kept paying [computed: 11/38*100].", self.NOTES)
        self.assertEqual(find(wrong, "percent")["status"], "UNVERIFIED")
        missing = check("50% kept paying [computed: 19/38*100].", self.NOTES)
        self.assertEqual(find(missing, "percent")["status"], "UNVERIFIED")  # 19 not in any source

    def test_safe_eval_rejects_code(self):
        with self.assertRaises(ValueError):
            cc.safe_eval("__import__('os')")


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cc.main(list(args))
        return code, buf.getvalue()

    def test_example_draft_fails_and_fixed_passes(self):
        notes = str(EXAMPLES / "founder-notes.eg.md")
        code, out = self.run_cli(str(EXAMPLES / "linkedin-post.eg.draft.md"), "--source", notes, "--json")
        self.assertEqual(code, 1)
        data = json.loads(out)
        bad = [c for c in data["claims"] if c["status"] == "UNVERIFIED"]
        self.assertEqual([(c["type"], c["claim"]) for c in bad], [("percent", "40%")])
        code, _ = self.run_cli(str(EXAMPLES / "linkedin-post.eg.md"), "--source", notes)
        self.assertEqual(code, 0)

    def test_no_fail_and_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            draft, src = Path(d) / "d.md", Path(d) / "s.md"
            draft.write_text("Revenue grew 70%.", encoding="utf-8")
            src.write_text("notes", encoding="utf-8")
            self.assertEqual(self.run_cli(str(draft), "--source", str(src))[0], 1)
            self.assertEqual(self.run_cli(str(draft), "--source", str(src), "--no-fail")[0], 0)
            with redirect_stdout(io.StringIO()):
                import contextlib
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(cc.main([str(Path(d) / "nope.md"), "--source", str(src)]), 2)

    def test_selftests(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cc.main(["selftest"]), 0)
            self.assertEqual(vp.main(["selftest"]), 0)


class VoiceProfile(unittest.TestCase):
    def test_hand_checked_sample(self):
        # Hand count:
        #   "ده مش صعب خالص." → 4 words · "إزاي تبدأ؟" → 2 words, a question · "ابدأ من offer واضح 🚀" → 4 words
        #   words 10, sentences 3, average 10/3 = 3.33, questions 1/3 = 0.333
        #   English words 1 ("offer") of 10 → 0.1 ; emoji 1 per 10 words → 10.0 per 100 words
        #   Egyptian markers: ده, مش, خالص, إزاي = 4 of 9 Arabic words → 44.44 per 100 ; MSA 0 ; Gulf 0
        p = vp.profile(["ده مش صعب خالص.\nإزاي تبدأ؟\nابدأ من offer واضح 🚀"], "t")
        self.assertEqual(p["sentences"], 3)
        self.assertEqual(p["words"], 10)
        self.assertEqual(p["avg_sentence_words"], 3.33)
        self.assertEqual(p["question_ratio"], 0.333)
        self.assertEqual(p["english_term_ratio_in_arabic"], 0.1)
        self.assertEqual(p["top_english_terms"], [("offer", 1)])
        self.assertEqual(p["emoji_per_100_words"], 10.0)
        self.assertEqual(p["top_emoji"], [("🚀", 1)])
        self.assertEqual(p["dialect_markers_per_100_arabic_words"],
                         {"egyptian": 44.44, "gulf": 0.0, "msa": 0.0})
        self.assertEqual(p["dialect_lean"], "egyptian")

    def test_samples_split_and_openers(self):
        p = vp.profile(["First post here. Second line?\n---\nAnother post ends here."], "t")
        self.assertEqual(p["samples"], 2)
        self.assertEqual(p["sample_openers"], ["First post here", "Another post ends here"])
        self.assertEqual(p["english_term_ratio_in_arabic"], 0.0)  # no Arabic → not applicable
        self.assertEqual(p["dialect_lean"], "not Arabic (no Arabic words)")

    def test_gulf_and_msa(self):
        self.assertEqual(vp.profile(["شلون الحال؟ ابي اعرف وش السالفة."], "g")["dialect_lean"], "gulf")
        self.assertTrue(vp.profile(["هذا هو المنهج الذي نتبعه لذلك يجب أن نبدأ."], "m")["dialect_lean"].startswith("msa"))

    def test_render_has_both_parts(self):
        md = vp.render(vp.profile(["ده مش صعب خالص. إزاي تبدأ؟"], "Founder"))
        self.assertIn("## Part A — measured", md)
        self.assertIn("## Part B", md)
        self.assertIn("the experiences are not", md)

    def test_empty_input_is_an_error(self):
        with self.assertRaises(ValueError):
            vp.profile(["   \n---\n  "], "t")


if __name__ == "__main__":
    unittest.main()
