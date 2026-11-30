"""Tests for skills/growth-strategist: routing names, coverage of the six questions and three paths,
manual mode, handoff format and the SKILL.md contract (stdlib unittest)."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.path.join(ROOT, "skills", "growth-strategist")
REFS = os.path.join(SKILL_DIR, "references")

SIX_QUESTIONS = ["مبيعاتي نزلت", "راجع إعلاني", "راجع اللاندنج", "أرقامي مختلفة",
                 "اكتب محتوى من خبرتي", "ساعدني أختار تجربة نمو"]
THREE_PATHS = ["paths/sales-drop", "paths/voc-to-ad-and-page", "paths/weekly-growth-meeting"]


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as fh:
        return fh.read()


def authoring_names():
    """Skill folders and path folders allowed by docs/AUTHORING.md §1."""
    text = read(ROOT, "docs", "AUTHORING.md")
    section = text.split("## 1.")[1].split("## 2.")[0]
    skills = set()
    for line in section.splitlines():
        if line.startswith("|") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            for cell in cells[2:4]:  # "Its own skills" and "Reused skills"
                skills.update(re.findall(r"`([a-z0-9-]+(?:/[a-z0-9-]+)?)`", cell))
    paths = set(re.findall(r"^(paths/[a-z0-9-]+)/", section, re.M))
    return skills, paths


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, "no frontmatter"
    fm = m.group(1)
    name = re.search(r"^name:\s*(\S+)", fm, re.M).group(1)
    desc_block = re.search(r"^description:\s*>?\s*\n((?:  .*\n?)+)", fm + "\n", re.M)
    desc = " ".join(l.strip() for l in desc_block.group(1).splitlines()) if desc_block else ""
    return fm, name, desc


class TestRouting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.routing = read(REFS, "routing.md")
        cls.skills, cls.paths = authoring_names()

    def test_authoring_list_parsed(self):
        # sanity: the contract lists the entry point, the new skills and the reused ones
        for name in ("growth-strategist", "growth-context", "mena-ads", "experiment-coach",
                     "funnel-decomposition", "partner-map", "community/voice-of-customer-synthesis"):
            self.assertIn(name, self.skills)
        self.assertEqual(sorted(self.paths), sorted(THREE_PATHS))

    def test_every_skill_in_routing_is_in_authoring(self):
        named = set(re.findall(r"`skills/([a-z0-9-]+(?:/[a-z0-9-]+)?)/?`", self.routing))
        self.assertGreaterEqual(len(named), 15)
        unknown = sorted(n for n in named if n not in self.skills)
        self.assertEqual(unknown, [], f"not in AUTHORING.md §1: {unknown}")

    def test_every_path_in_routing_is_in_authoring(self):
        named = set(re.findall(r"`(paths/[a-z0-9-]+)/?`", self.routing))
        self.assertEqual(sorted(named - self.paths), [])

    def test_every_own_skill_is_reachable(self):
        named = set(re.findall(r"`skills/([a-z0-9-]+)/?`", self.routing))
        own = {"customer-research", "content-studio", "cro-audit", "offer-lab", "mena-ads",
               "analytics-measurement", "lifecycle-retention", "growth-strategy", "partner-map",
               "experiment-coach", "funnel-decomposition", "growth-context"}
        self.assertEqual(sorted(own - named), [])

    def test_six_questions_are_routed(self):
        for q in SIX_QUESTIONS:
            rows = [l for l in self.routing.splitlines() if q in l and l.startswith("|")]
            self.assertTrue(rows, f"no table row for {q}")
            self.assertTrue(any("`skills/" in r for r in rows), f"{q} has no skill in its row")

    def test_three_paths_are_routed(self):
        for p in THREE_PATHS:
            rows = [l for l in self.routing.splitlines() if f"`{p}`" in l and l.startswith("|")]
            self.assertGreaterEqual(len(rows), 2, f"{p} should be in the routing table and the paths table")
            self.assertTrue(any("`skills/" in r for r in rows), p)

    def test_every_chain_starts_with_context(self):
        for line in self.routing.splitlines():
            if re.match(r"^\| R\d+ ", line):
                chain = line.split("|")[4]
                self.assertTrue(chain.strip().startswith("`skills/growth-context`"), line[:40])


class TestSkillFiles(unittest.TestCase):
    def check_contract(self, folder):
        text = read(ROOT, "skills", folder, "SKILL.md")
        fm, name, desc = frontmatter(text)
        self.assertEqual(name, folder)
        self.assertTrue(0 < len(desc) <= 1024, f"{folder} description is {len(desc)} chars")
        self.assertIn("license: MIT", fm)
        self.assertIn('version: "2.0.0"', fm)
        self.assertIn("Mahmoud Omar — https://mahmoudomar.com", fm)
        order = ["Read the context first", "When to use", "Commands / modes", "Inputs",
                 "How it works", "Output contract", "When to stop and ask", "Quality check",
                 "Example", "Companion skills"]
        positions = [text.find("## " + h) for h in order]
        self.assertNotIn(-1, positions, dict(zip(order, positions)))
        self.assertEqual(positions, sorted(positions), "body sections out of order")
        return text

    def test_growth_strategist_contract(self):
        text = self.check_contract("growth-strategist")
        for host in ("Claude Code", "Claude.ai", "ChatGPT"):
            self.assertIn(host, text)

    def test_growth_context_contract(self):
        text = self.check_contract("growth-context")
        self.assertIn("max 5", text.lower().replace("at most 5", "max 5"))

    def test_manual_mode_has_every_step_in_both_languages(self):
        text = read(REFS, "manual-mode.md")
        for n in range(11):
            m = re.search(rf"^## P{n} · .*?(?=^## P{n + 1} · |\Z)", text, re.S | re.M)
            self.assertTrue(m, f"P{n} missing")
            block = m.group(0)
            self.assertIn("**EN**", block, f"P{n}")
            self.assertIn("**AR**", block, f"P{n}")
            self.assertGreaterEqual(block.count("```text"), 2, f"P{n}")

    def test_handoff_format_keys(self):
        text = read(REFS, "handoff.md")
        for key in ("request:", "route:", "context:", "definitions_used:", "data_seen:", "findings:",
                    "open_gaps:", "conflicts:", "ask_next:", "do_not_redo:", "confidence:"):
            self.assertIn(key, text)
        for part in ("### Evidence", "### What it means", "### Confidence limits", "### Next step"):
            self.assertIn(part, text)

    def test_worked_example(self):
        ex_dir = os.path.join(SKILL_DIR, "examples")
        files = [f for f in os.listdir(ex_dir) if f.endswith(".md")]
        self.assertTrue(files)
        text = read(ex_dir, files[0])
        self.assertIn("DEMO DATA — fictional", text)
        self.assertIn("cod-store.growth-context.md", text)
        self.assertGreaterEqual(text.count("### HANDOFF"), 4)
        for part in ("### الأدلة", "### المعنى", "### حدود الثقة", "### الخطوة الجاية"):
            self.assertIn(part, text)
        # hand-checked numbers from the demo tables
        self.assertAlmostEqual(499 / 800, 0.624, places=3)
        self.assertEqual(922 * 650 - 701 * 650, 143650)
        self.assertIn("143,650", text)
        self.assertIn("62.4%", text)


if __name__ == "__main__":
    unittest.main()
