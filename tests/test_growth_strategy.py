"""Tests for skills/growth-strategy/scripts/growth_calc.py (stdlib unittest)."""
import importlib.util
import io
import json
import os
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "growth-strategy", "scripts", "growth_calc.py")
EXAMPLES = os.path.join(ROOT, "skills", "growth-strategy", "examples")

spec = importlib.util.spec_from_file_location("growth_calc", SCRIPT)
gc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gc)


def channel_row(**kw):
    row = {"channel": "x", "spend": "10000", "new_customers": "50", "first_order_margin": "80",
           "monthly_margin_per_customer": "40", "retention_months_assumed": "6"}
    row.update({k: str(v) for k, v in kw.items()})
    return row


class ChannelEconomics(unittest.TestCase):
    def test_hand_checked_case(self):
        # Hand-checked: spend 10,000 / 50 customers = CAC 200.
        # payback = (200 - 80) / 40 = 3.0 months.
        # LTV = 80 + 40 x 6 = 320.  LTV:CAC = 320 / 200 = 1.6.
        c = gc.channel_economics(channel_row())
        self.assertEqual(c["cac"], 200)
        self.assertEqual(c["payback_months"], 3.0)
        self.assertEqual(c["ltv"], 320)
        self.assertEqual(c["ltv_to_cac"], 1.6)
        self.assertTrue(c["pays_back_within_assumed_life"])

    def test_second_hand_checked_case(self):
        # spend 30,000 / 120 = CAC 250. payback = (250 - 150) / 60 = 1.666.. -> 1.67.
        # LTV = 150 + 60 x 4 = 390. LTV:CAC = 390 / 250 = 1.56.
        c = gc.channel_economics(channel_row(spend=30000, new_customers=120, first_order_margin=150,
                                             monthly_margin_per_customer=60, retention_months_assumed=4))
        self.assertEqual((c["cac"], c["payback_months"], c["ltv"], c["ltv_to_cac"]), (250, 1.67, 390, 1.56))

    def test_first_order_covers_cac(self):
        c = gc.channel_economics(channel_row(spend=1000, new_customers=20, first_order_margin=60))
        self.assertEqual(c["payback_months"], 0)

    def test_payback_beyond_assumed_life(self):
        # CAC 500, first 150, monthly 60 -> (500-150)/60 = 5.83 > 4 months.
        c = gc.channel_economics(channel_row(spend=9000, new_customers=18, first_order_margin=150,
                                             monthly_margin_per_customer=60, retention_months_assumed=4))
        self.assertEqual(c["payback_months"], 5.83)
        self.assertFalse(c["pays_back_within_assumed_life"])

    def test_never_pays_back_is_none_not_infinity(self):
        c = gc.channel_economics(channel_row(spend=500, new_customers=5, first_order_margin=30,
                                             monthly_margin_per_customer=0))
        self.assertIsNone(c["payback_months"])
        self.assertIn("never", c["verdict"])
        json.dumps(c, allow_nan=False)  # no NaN / Infinity anywhere

    def test_zero_spend_has_no_ratio(self):
        c = gc.channel_economics(channel_row(spend=0))
        self.assertEqual(c["cac"], 0)
        self.assertIsNone(c["ltv_to_cac"])
        json.dumps(c, allow_nan=False)

    def test_bad_inputs_raise_clear_errors(self):
        for bad in ({"new_customers": "0"}, {"spend": "-5"}, {"spend": "abc"},
                    {"first_order_margin": ""}, {"spend": "inf"}, {"spend": "nan"}):
            with self.subTest(bad=bad):
                with self.assertRaises(gc.CalcError):
                    gc.channel_economics(channel_row(**bad))

    def test_report_prints_assumptions_and_formulas(self):
        with open(os.path.join(EXAMPLES, "demo-channels.csv"), encoding="utf-8") as fh:
            rep = gc.channels_report(fh.read())
        self.assertEqual(len(rep["channels"]), 4)
        self.assertTrue(any("ASSUMPTION" in a for a in rep["assumptions"]))
        self.assertIn("cac", rep["formulas"])

    def test_missing_column(self):
        with self.assertRaises(gc.CalcError):
            gc.channels_report("channel,spend,new_customers\nA,10,1\n")

    def test_empty_csv(self):
        for text in ("", "# only a comment\n", "channel,spend\n"):
            with self.subTest(text=text), self.assertRaises(gc.CalcError):
                gc.channels_report(text)


BACKLOG = """# DEMO DATA — fictional
idea,impact,evidence,cost,speed
A,5,2,2,2
B,3,4,4,4
C,4,3,3,2
"""


class Prioritize(unittest.TestCase):
    def test_hand_checked_order_and_tie_break(self):
        # Weights 2,1,1,1 (sum 5):
        # A = (2x5 + 2 + 2 + 2) / 5 = 16/5 = 3.2
        # B = (2x3 + 4 + 4 + 4) / 5 = 18/5 = 3.6
        # C = (2x4 + 3 + 3 + 2) / 5 = 16/5 = 3.2  -> tie with A, broken by impact 5 > 4.
        rep = gc.prioritize_report(BACKLOG, "impact=2,evidence=1,cost=1,speed=1")
        self.assertEqual([r["idea"] for r in rep["ranked"]], ["B", "A", "C"])
        self.assertEqual([r["score"] for r in rep["ranked"]], [3.6, 3.2, 3.2])
        self.assertEqual([r["tied"] for r in rep["ranked"]], [False, True, True])

    def test_default_weights_match_explicit(self):
        a = gc.prioritize_report(BACKLOG)
        b = gc.prioritize_report(BACKLOG, "impact=2,evidence=1,cost=1,speed=1")
        self.assertEqual(a["ranked"], b["ranked"])

    def test_weights_change_the_order(self):
        # Equal weights: A = 11/4 = 2.75, B = 15/4 = 3.75, C = 12/4 = 3.0 -> B, C, A.
        rep = gc.prioritize_report(BACKLOG, "impact=1,evidence=1,cost=1,speed=1")
        self.assertEqual([r["idea"] for r in rep["ranked"]], ["B", "C", "A"])

    def test_full_tie_falls_back_to_row_order(self):
        text = "idea,impact,evidence,cost,speed\nFirst,3,3,3,3\nSecond,3,3,3,3\n"
        rep = gc.prioritize_report(text)
        self.assertEqual([r["idea"] for r in rep["ranked"]], ["First", "Second"])
        # Deterministic: reversing the file reverses only the fully tied rows.
        rev = gc.prioritize_report("idea,impact,evidence,cost,speed\nSecond,3,3,3,3\nFirst,3,3,3,3\n")
        self.assertEqual([r["idea"] for r in rev["ranked"]], ["Second", "First"])

    def test_tie_break_chain_evidence_then_speed_then_cost(self):
        # Equal weights, all scores sum to 12 -> all tie at 3.0. Impact equal (3).
        # X evidence 4 beats the others; Y vs Z: evidence equal (3), Y speed 4 > Z speed 3.
        text = ("idea,impact,evidence,cost,speed\n"
                "Z,3,3,3,3\nY,3,3,2,4\nX,3,4,3,2\n")
        rep = gc.prioritize_report(text, "impact=1,evidence=1,cost=1,speed=1")
        self.assertEqual([r["idea"] for r in rep["ranked"]], ["X", "Y", "Z"])

    def test_card_has_every_field(self):
        rep = gc.prioritize_report(BACKLOG)
        card = rep["experiment_card_draft"]
        self.assertEqual(set(card), set(gc.CARD_FIELDS))
        for field in ("audience", "hypothesis", "owner", "cost", "decision_threshold", "next_step"):
            self.assertTrue(card[field], field)
        self.assertEqual(set(card["decision_threshold"]), {"pass", "fail", "in_between"})
        self.assertEqual(card["title"], "B")

    def test_card_uses_optional_columns_and_never_invents_numbers(self):
        with open(os.path.join(EXAMPLES, "demo-backlog.csv"), encoding="utf-8") as fh:
            rep = gc.prioritize_report(fh.read())
        card = rep["experiment_card_draft"]
        self.assertEqual(card["title"], "Prepaid discount at checkout")
        self.assertEqual(card["owner"], "Omar")
        self.assertEqual(card["primary_metric"], "share of orders prepaid")
        self.assertIn("[", card["decision_threshold"]["pass"])  # line left for Experiment Coach

    def test_bad_backlogs(self):
        cases = [
            "idea,impact,evidence,cost,speed\nX,6,1,1,1\n",   # out of range
            "idea,impact,evidence,cost,speed\nX,0,1,1,1\n",   # out of range
            "idea,impact,evidence,cost,speed\nX,2.5,1,1,1\n",  # not whole
            "idea,impact,evidence,cost,speed\n,3,3,3,3\n",     # empty idea
            "idea,impact,evidence,cost\nX,1,1,1\n",            # missing column
        ]
        for text in cases:
            with self.subTest(text=text), self.assertRaises(gc.CalcError):
                gc.prioritize_report(text)
        for w in ("impact=-1", "impact=0,evidence=0,cost=0,speed=0", "reach=2", "impact"):
            with self.subTest(w=w), self.assertRaises(gc.CalcError):
                gc.prioritize_report(BACKLOG, w)


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = gc.main(list(args))
        return code, buf.getvalue()

    def test_selftest(self):
        code, out = self.run_cli("selftest")
        self.assertEqual(code, 0)
        self.assertIn("passed", out)

    def test_json_outputs(self):
        code, out = self.run_cli("channels", os.path.join(EXAMPLES, "demo-channels.csv"), "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["channels"][0]["cac"], 250)
        code, out = self.run_cli("prioritize", os.path.join(EXAMPLES, "demo-backlog.csv"), "--json", "--top", "2")
        data = json.loads(out)
        self.assertEqual(len(data["ranked"]), 2)
        self.assertIn("experiment_card_draft", data)

    def test_json_error_object(self):
        code, out = self.run_cli("channels", os.path.join(EXAMPLES, "does-not-exist.csv"), "--json")
        self.assertEqual(code, 2)
        self.assertIn("error", json.loads(out))


if __name__ == "__main__":
    unittest.main()
