#!/usr/bin/env python3
"""Validate the repo structure: marketplace manifest, skill frontmatter, the 3 paths and the web tools.

Stdlib only. Exit code 1 on any error. Run from anywhere:  python3 scripts/validate_repo.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors, notes = [], []


def err(msg):
    errors.append(msg)


def rel(p):
    return os.path.relpath(p, ROOT)


def frontmatter(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, text
    raw = m.group(1)
    fm = {}
    # name: value  |  description: >\n  folded lines  |  description: "..."
    lines = raw.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if km:
            key, val = km.group(1), km.group(2).strip()
            if val in (">", "|", ">-", "|-"):
                buf = []
                i += 1
                while i < len(lines) and (lines[i].startswith("  ") or lines[i] == ""):
                    buf.append(lines[i].strip())
                    i += 1
                fm[key] = " ".join(b for b in buf if b)
                continue
            fm[key] = val.strip('"').strip("'")
        i += 1
    return fm, text


# ---------- 1. marketplace ----------
mp_path = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
try:
    mp = json.load(open(mp_path, encoding="utf-8"))
except Exception as e:  # noqa: BLE001
    err(f"marketplace.json does not parse: {e}")
    mp = {"plugins": []}

REQUIRED_PLUGINS = ["growth-strategist", "customer-research", "content-studio", "cro-offers", "mena-ads",
                    "analytics-measurement", "lifecycle-retention", "growth-strategy", "experiment-coach", "growth-os"]
names = [p.get("name") for p in mp.get("plugins", [])]
for n in REQUIRED_PLUGINS:
    if n not in names:
        err(f"marketplace: plugin '{n}' missing")
if len(set(names)) != len(names):
    err("marketplace: duplicate plugin names")

skill_dirs_in_plugins = set()
for p in mp.get("plugins", []):
    if not p.get("description"):
        err(f"plugin {p.get('name')}: empty description")
    for s in p.get("skills", []):
        d = os.path.normpath(os.path.join(ROOT, s))
        skill_dirs_in_plugins.add(d)
        if not os.path.isfile(os.path.join(d, "SKILL.md")):
            err(f"plugin {p.get('name')}: skill path {s} has no SKILL.md")
    if p.get("name") not in ("experiment-coach",) and "./skills/growth-context" not in p.get("skills", []):
        err(f"plugin {p.get('name')}: does not ship ./skills/growth-context")

# ---------- 2. every SKILL.md ----------
seen_names = {}
for dirpath, dirs, files in os.walk(os.path.join(ROOT, "skills")):
    if "SKILL.md" not in files:
        continue
    path = os.path.join(dirpath, "SKILL.md")
    fm, text = frontmatter(path)
    if fm is None:
        err(f"{rel(path)}: no YAML frontmatter")
        continue
    name, desc = fm.get("name", ""), fm.get("description", "")
    if not name:
        err(f"{rel(path)}: no name")
    if not desc:
        err(f"{rel(path)}: no description")
    elif len(desc) > 1024:
        err(f"{rel(path)}: description is {len(desc)} chars (> 1024)")
    if name in seen_names:
        notes.append(f"skill name '{name}' used twice ({seen_names[name]}, {rel(path)})")
    seen_names[name] = rel(path)
    # v2 skills must follow AUTHORING.md: folder name == skill name, and key sections present.
    if fm.get("metadata") is not None or "version: \"2.0.0\"" in text:
        pass
    if '"2.0.0"' in text.split("---", 2)[1]:
        if os.path.basename(dirpath) != name:
            err(f"{rel(path)}: name '{name}' != folder '{os.path.basename(dirpath)}'")
        low = text.lower()
        for must in ("growth-context", "output", "example"):
            if must not in low:
                err(f"{rel(path)}: v2 skill is missing a section mentioning '{must}'")
    # Script paths may be skill-relative (scripts/x.py), repo-relative (skills/y/scripts/x.py)
    # or sibling-relative (../y/scripts/x.py). Only report ones that resolve nowhere.
    for s in re.findall(r"(?:\.\./[\w-]+/|skills/[\w/-]+/)?scripts/[\w.-]+\.py", text):
        candidates = [os.path.join(dirpath, s), os.path.join(ROOT, s)]
        candidates += [os.path.join(ROOT, "skills", d, s) for d in os.listdir(os.path.join(ROOT, "skills"))]
        if not any(os.path.exists(os.path.normpath(c)) for c in candidates):
            err(f"{rel(path)} mentions {s}, which does not exist")

# ---------- 3. paths ----------
for p in ("sales-drop", "voc-to-ad-and-page", "weekly-growth-meeting"):
    d = os.path.join(ROOT, "paths", p)
    for f in ("README.md",):
        if not os.path.isfile(os.path.join(d, f)):
            err(f"paths/{p}: missing {f}")
    if not os.path.isdir(os.path.join(d, "data")):
        err(f"paths/{p}: missing data/ folder with sample inputs")

# ---------- 4. web tools ----------
for t in ("if-it-were-your-money", "order-profit", "offer-compare"):
    f = os.path.join(ROOT, "tools", t, "index.html")
    if not os.path.isfile(f):
        err(f"tools/{t}: missing index.html")
        continue
    html = open(f, encoding="utf-8").read()
    if 'dir="rtl"' not in html:
        err(f"tools/{t}: html is not dir=rtl")
    if 'name="viewport"' not in html:
        err(f"tools/{t}: no viewport meta")
    if re.search(r'<script[^>]+src="https?://', html):
        err(f"tools/{t}: loads a remote script (tools must work offline)")
    for src in re.findall(r'(?:src|href)="([^"#:]+\.(?:js|css))"', html):
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f), src))):
            err(f"tools/{t}: references missing file {src}")

# ---------- 5. n8n ----------
wf = os.path.join(ROOT, "workflows", "n8n", "agency-report", "agency-report.workflow.json")
if os.path.isfile(wf):
    try:
        w = json.load(open(wf, encoding="utf-8"))
        node_names = {n["name"] for n in w.get("nodes", [])}
        for src, conn in w.get("connections", {}).items():
            if src not in node_names:
                err(f"n8n: connection from unknown node {src}")
            for outs in conn.get("main", []):
                for c in outs or []:
                    if c.get("node") not in node_names:
                        err(f"n8n: connection to unknown node {c.get('node')}")
    except Exception as e:  # noqa: BLE001
        err(f"n8n workflow does not parse: {e}")
else:
    err("n8n: agency-report.workflow.json missing")

for n in notes:
    print("note:", n)
if errors:
    print("VALIDATION ERRORS:")
    print("\n".join("  - " + e for e in errors))
    sys.exit(1)
print(f"Repo valid: {len(names)} plugins, {len(seen_names)} skills, 3 paths, 3 tools, n8n workflow")
