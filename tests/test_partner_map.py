"""Partner map («مين عنده عميلي بالفعل؟»): the worked example carries every required part for each partner type,
and no sales or conversion result is claimed without evidence."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLE = os.path.join(ROOT, "skills", "partner-map", "examples", "startupkit-studios-whitelabel.md")
SKILL = os.path.join(ROOT, "skills", "partner-map", "SKILL.md")

FIELDS = [
    "Why they already reach the customer",
    "Mutual benefit",
    "Offer",
    "First message — العربية",
    "First message — English",
    "Smallest pilot",
    "Decision rule",
]


def partner_blocks(text):
    parts = re.split(r"^## Partner type \d", text, flags=re.M)
    return parts[1:]


class PartnerMapExample(unittest.TestCase):
    def setUp(self):
        self.text = open(EXAMPLE, encoding="utf-8").read()

    def test_three_partner_types(self):
        self.assertEqual(len(partner_blocks(self.text)), 3)

    def test_every_block_has_every_field(self):
        for i, block in enumerate(partner_blocks(self.text), 1):
            for field in FIELDS:
                self.assertIn(f"**{field}", block, f"partner type {i} is missing '{field}'")

    def test_results_are_not_claimed(self):
        # Each decision rule ends by saying the result needs real evidence; no % or "x customers" outcomes.
        for i, block in enumerate(partner_blocks(self.text), 1):
            self.assertIn("needs real evidence", block, f"partner type {i} claims a result")
        self.assertNotRegex(self.text, r"(?i)\b(converted|closed|signed)\s+\d+")

    def test_labelled_illustrative(self):
        self.assertRegex(self.text[:800].lower(), r"illustrative|demo data")

    def test_skill_describes_the_same_outputs(self):
        skill = open(SKILL, encoding="utf-8").read().lower()
        for word in ("mutual benefit", "first message", "pilot", "decision rule"):
            self.assertIn(word, skill)


if __name__ == "__main__":
    unittest.main()
