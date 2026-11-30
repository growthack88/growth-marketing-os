#!/usr/bin/env python3
"""Content Studio claim checker — standard library only.

Reads a draft and one or more source files (founder notes, a transcript, an
interview, research notes) and lists every checkable claim in the draft:

  number       any figure (counts, durations, ranks)
  percent      40%, ٤٠٪, 40 في المية, 40 percent
  money        500 EGP, $19, 1.2 ألف جنيه, 99 ريال
  date         a year (1990-2039) or a day next to a month name
  quote        text inside “…” "…" «…» (3 words or more)
  experience   first-person experience: "I helped", "we grew", عملت, ساعدت, اشتغلت مع
  testimonial  what a customer said: "a client told me", "our clients say", عميل قالي, عملائي قالوا

Each claim gets a status:

  TRACED      found in a source; the report gives file:line
  PARTIAL     something close is in a source (same value but another unit, or a
              reworded quote/story); a person must look
  MARKED      the sentence carries an honest marker: [needs data], [assumption],
              [verify], [يحتاج تأكيد], [يتأكد], [محتاج رقم]
  CITED       the sentence names an outside source: [source: …] / [المصدر: …]
  UNVERIFIED  nothing in the sources supports it

A computed figure can carry its formula: "26% [computed: 31/120]". The checker
evaluates the formula, checks every input is in a source, and checks the result
matches the shown figure (to its rounding).

Arabic text is normalised before matching (tashkeel, tatweel, أ/إ/آ→ا, ى→ي,
ة→ه, ؤ→و, ئ→ي) and Arabic-Indic digits (٠-٩, ۰-۹, ٫ ٬ ٪) become 0-9 . , %.
Source IDs like INT-2 or R-014 are ignored as claims. Ordered-list markers
("1." at the start of a line) and time codes (0:15) are ignored too.

Exit code: 0 when nothing is UNVERIFIED, 1 when something is (use --no-fail to
always exit 0), 2 on a usage error.

Examples:
  python3 claim_check.py check draft.md --source notes.md --source interview.md
  python3 claim_check.py draft.md --source notes.md --json
  python3 claim_check.py selftest
"""
import argparse
import ast
import json
import operator
import re
import sys
import unicodedata
from pathlib import Path

# ── normalisation ───────────────────────────────────────────────────────────

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬٪", "01234567890123456789.,%")
_TASHKEEL = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")


def normalize_digits(text):
    """Arabic-Indic and Persian digits → 0-9; ٫ → . ; ٬ → , ; ٪ → %.

    >>> normalize_digits("٤٠٪ من ١٢٠")
    '40% من 120'
    """
    return text.translate(_DIGITS)


def normalize(text):
    """Digits, Unicode compatibility forms, Arabic letter variants, lower case.

    >>> normalize("إزّاي الأسعار؟")
    'ازاي الاسعار؟'
    >>> normalize("عملائي قالوا")
    'عملايي قالوا'
    """
    text = normalize_digits(text)
    text = unicodedata.normalize("NFKC", text)
    text = _TASHKEEL.sub("", text).replace("\u0640", "")
    text = re.sub("[أإآٱ]", "ا", text)
    text = text.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return text.lower()


# ── vocabulary ──────────────────────────────────────────────────────────────

_STOP = set(normalize(w) for w in """
the a an and or but of to in on at for with from by is are was were be been it this that
these those as so if then than i we you he she they me us my our your their his her its
not no do does did have has had will would can could just very really also about into
out up over more most some any all each every one when what which who how why there here
في من على الى إلى عن ان أن إن اللي الي ده دي دا دول هو هي هم انا أنا احنا إحنا انت إنت
كان كانت كانوا يكون يعني بس لما او أو مع كل ما لا لم لن قد هذا هذه ذلك تلك التي الذي
عشان علشان اي أي ايه إيه حاجة كمان بعد قبل كده لو عند مش ثم حتى يا وده ودي بقى برضه
""".split())

_AR_PREFIXES = tuple(normalize(p) for p in ("وال", "بال", "فال", "كال", "لل", "ال", "و", "ف", "ب"))

_MONTHS = set(normalize(m) for m in """
january february march april may june july august september october november december
jan feb mar apr jun jul aug sep sept oct nov dec
يناير فبراير مارس ابريل أبريل مايو يونيو يوليو اغسطس أغسطس سبتمبر اكتوبر أكتوبر نوفمبر ديسمبر
""".split())

# Patterns are written in plain Arabic and normalised once, so they match normalised text.
_EXPERIENCE_EN = [
    r"\bi(?:'ve| have)? (?:helped|built|grew|worked|ran|launched|sold|made|scaled|tested|tried|"
    r"saw|learned|spent|lost|doubled|tripled|hired|closed|started|coached|trained|managed|led|"
    r"increased|cut|reduced|generated|earned)\b",
    r"\bwe(?:'ve| have)? (?:helped|built|grew|worked|ran|launched|sold|made|scaled|doubled|"
    r"tripled|saw|served|increased|cut|reduced|generated|earned|hit|reached)\b",
    r"\bin my experience\b", r"\bwhen i (?:was|started|ran|worked|built)\b",
    r"\bmy (?:clients|customers|students|team)\b",
]
_EXPERIENCE_AR = [
    "عملت", "ساعدت", "ساعدنا", "اشتغلت", "اشتغلنا", "بنيت", "كبرت", "جربت", "جربنا", "خسرت",
    "كسبت", "حققت", "حققنا", "ضاعفت", "ضاعفنا", "أطلقت", "دربت", "في تجربتي", "من تجربتي",
    "عملائي", "عملاءنا", "عملائنا", "زباينا", "زبايني",
]
_TESTIMONIAL_EN = [
    r"\b(?:a|one|my|our) (?:client|customer|user|student|buyer)s? (?:told|said|says|wrote|messaged|called)\b",
    r"\b(?:clients|customers|users|students|buyers) (?:told|say|said|love|tell|wrote)\b",
    r"\btold (?:me|us)\b", r"\btestimonial\b",
]
_TESTIMONIAL_AR = [
    r"(?:عميل|عميلة|زبون|زبونة|عملاء|عملائي|عملاءنا|زباين|واحد من العملاء|واحدة من العملاء)\s+"
    r"(?:قال|قالت|قالوا|قالي|قاللي|قالتلي|كتب|كتبت|كتبوا|بعتلي|بعتتلي)",
    r"قالولي", r"قالتلي", r"قاللي", r"قالي", r"رأي عميل", r"شهادة عميل",
]


def _ar_word(pattern):
    """Whole Arabic word, allowing a leading و/ف (and), normalised."""
    return r"(?<![^\W\d_])[وف]?" + normalize(pattern) + r"(?![^\W\d_])"


_EXPERIENCE_RE = re.compile("|".join(_EXPERIENCE_EN + [_ar_word(p) for p in _EXPERIENCE_AR]))
_TESTIMONIAL_RE = re.compile("|".join(_TESTIMONIAL_EN + [_ar_word(p) for p in _TESTIMONIAL_AR]))

_MARK_RE = re.compile(
    r"\[(?:needs data|need data|assumption|verify|to verify|"
    + "|".join(normalize(w) for w in ("يحتاج تأكيد", "محتاج تأكيد", "يتأكد", "محتاج رقم", "افتراض"))
    + r")\]")
_CITE_RE = re.compile(r"\[(?:source|" + normalize("المصدر") + r")\s*:\s*([^\]]+)\]")
_COMPUTED_RE = re.compile(r"\[(?:computed|" + normalize("محسوب") + r")\s*:\s*([^\]]+)\]")

_ID_RE = re.compile(r"\b[a-z]{1,6}-\d+\b")           # INT-2, R-014 (after lower-casing)
_TIME_RE = re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?\b")  # 0:15, 12:40
_LIST_RE = re.compile(r"^\s*(?:[-*>#]\s*)*\d{1,2}[.)]\s")
_NUM_RE = re.compile(r"(?<![0-9a-z.,])(\d+(?:[.,]\d+)*)")
_QUOTE_RE = re.compile(r"“([^”]+)”|\"([^\"\n]+)\"|«([^»]+)»|„([^“]+)“")
_SENT_SPLIT = re.compile(r"(?<=[.!?؟…])\s+")

_PCT_AFTER = re.compile(r"^(?:%|percent\b|pct\b|" + normalize("في المية") + "|" + normalize("في المئة")
                        + "|" + normalize("بالمئة") + "|" + normalize("بالمية") + ")")
_MULT_AFTER = [
    (re.compile(r"^k(?![a-z])"), 1e3), (re.compile(r"^(?:" + normalize("ألف") + "|" + normalize("آلاف") + r")"), 1e3),
    (re.compile(r"^(?:m(?![a-z])|million\b|" + normalize("مليون") + ")"), 1e6),
]
_MONEY_AFTER = re.compile(r"^(?:egp|le\b|usd|sar|aed|kwd|qar|\$|£|dollars?|pounds?|"
                          + "|".join(normalize(w) for w in ("جنيه", "ج.م", "ج ", "ريال", "درهم", "دولار", "دينار"))
                          + ")")
_MONEY_BEFORE = re.compile(r"(?:egp|usd|sar|aed|\$|£)\s*$")


def _blank(match):
    return " " * len(match.group(0))


def parse_value(token, multiplier=1.0):
    """'1,200' → 1200.0 ; '1.5' → 1.5 ; '1,5' → 1.5 (decimal comma).

    >>> parse_value("1,200"), parse_value("1.5"), parse_value("2", 1e3)
    (1200.0, 1.5, 2000.0)
    """
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", token):
        token = token.replace(",", "")
    else:
        token = token.replace(",", ".")
        if token.count(".") > 1:
            token = token.replace(".", "")
    return float(token) * multiplier


def find_numbers(norm_text, skip_list_marker=True):
    """Return [(value, kind, display, start)] for every figure in a normalised line."""
    text = _ID_RE.sub(_blank, norm_text)
    text = _TIME_RE.sub(_blank, text)
    text = _MARK_RE.sub(_blank, text)
    text = _COMPUTED_RE.sub(_blank, text)
    list_end = -1
    if skip_list_marker:
        m = _LIST_RE.match(text)
        if m:
            list_end = m.end()
    out = []
    for m in _NUM_RE.finditer(text):
        if m.end() <= list_end:
            continue
        token = m.group(1).rstrip(".,")
        after = text[m.start() + len(token):m.start() + len(token) + 24].lstrip()
        before = text[max(0, m.start() - 14):m.start()]
        mult, kind = 1.0, "number"
        for rx, factor in _MULT_AFTER:
            mm = rx.match(after)
            if mm:
                mult = factor
                after = after[mm.end():].lstrip()
                break
        if _PCT_AFTER.match(after):
            kind = "percent"
        elif _MONEY_AFTER.match(after) or _MONEY_BEFORE.search(before):
            kind = "money"
        else:
            words_near = set(re.findall(r"[^\W\d_]+", before[-12:] + " " + after[:12]))
            value = parse_value(token, mult)
            if words_near & _MONTHS or (mult == 1.0 and value.is_integer() and 1990 <= value <= 2039):
                kind = "date"
        display = text[m.start():m.start() + len(token)]
        out.append((parse_value(token, mult), kind, display.strip(), m.start()))
    return out


def tokens(norm_text):
    """Content words, Arabic prefixes trimmed, stop words removed."""
    out = set()
    for w in re.findall(r"[^\W\d_]+", norm_text):
        if re.match(r"[\u0600-\u06FF]", w):
            for p in _AR_PREFIXES:
                if w.startswith(p) and len(w) - len(p) >= 3:
                    w = w[len(p):]
                    break
        if len(w) >= 2 and w not in _STOP:
            out.add(w)
    return out


def _squash(norm_text):
    return " ".join(re.findall(r"[^\W_]+", norm_text))


# ── sources ─────────────────────────────────────────────────────────────────

class Source:
    def __init__(self, name, text):
        self.name = name
        self.lines = text.splitlines()
        self.norm = [normalize(l) for l in self.lines]
        self.numbers = [find_numbers(n) for n in self.norm]
        self.toks = [tokens(n) for n in self.norm]
        squashed = [_squash(n) for n in self.norm]
        self.joined, self.offsets, pos = "", [], 0
        for s in squashed:
            self.offsets.append(pos)
            self.joined += s + " "
            pos += len(s) + 1

    def line_at(self, offset):
        line = 0
        for i, start in enumerate(self.offsets):
            if start <= offset:
                line = i
        return line


def load_sources(paths):
    sources = []
    for p in paths:
        p = Path(p)
        files = sorted(x for x in p.rglob("*") if x.suffix in (".md", ".txt")) if p.is_dir() else [p]
        for f in files:
            sources.append(Source(str(f), f.read_text(encoding="utf-8")))
    return sources


def _ref(src, i):
    return {"source_file": src.name, "source_line": i + 1, "source_text": src.lines[i].strip()[:160]}


def trace_number(value, kind, context_toks, sources):
    compatible = {"number": {"number", "date"}, "date": {"date", "number"},
                  "percent": {"percent"}, "money": {"money", "number"}}[kind]
    best = None  # (rank, overlap, src, line, src_kind)
    for src in sources:
        for i, found in enumerate(src.numbers):
            for v, k, _, _ in found:
                if abs(v - value) < 1e-9:
                    rank = 2 if k in compatible else 1
                    overlap = len(context_toks & src.toks[i])
                    cand = (rank, overlap, src, i, k)
                    if best is None or cand[:2] > best[:2]:
                        best = cand
    if best is None:
        return "UNVERIFIED", {}, "no source line has this figure"
    rank, _, src, i, k = best
    if rank == 2:
        return "TRACED", _ref(src, i), ""
    return "PARTIAL", _ref(src, i), f"same value but the source uses it as {k}, the draft as {kind}"


def trace_quote(inner_norm, sources):
    needle = _squash(inner_norm)
    for src in sources:
        pos = src.joined.find(needle)
        if needle and pos >= 0:
            return "TRACED", _ref(src, src.line_at(pos)), "verbatim"
    qt = tokens(inner_norm)
    best = (0.0, None, None)
    for src in sources:
        for i, lt in enumerate(src.toks):
            if qt:
                r = len(qt & lt) / len(qt)
                if r > best[0]:
                    best = (r, src, i)
    if best[0] >= 0.6:
        return "PARTIAL", _ref(best[1], best[2]), (
            f"not verbatim ({best[0]:.0%} of its words are in this line): quote it word for word or drop the quote marks")
    return "UNVERIFIED", {}, "no source has these words"


def trace_story(sentence_norm, sources):
    st = tokens(sentence_norm)
    best = (0.0, 0, None, None)
    for src in sources:
        n = len(src.toks)
        for i in range(n):
            window = src.toks[i] | (src.toks[i + 1] if i + 1 < n else set())
            shared = len(st & window)
            r = shared / len(st) if st else 0.0
            if (r, shared) > best[:2]:
                # point at the line of the pair that carries more of the story
                j = i + 1 if i + 1 < n and len(st & src.toks[i + 1]) > len(st & src.toks[i]) else i
                best = (r, shared, src, j)
    r, shared, src, i = best
    if r >= 0.6 and shared >= 2:
        return "TRACED", _ref(src, i), f"{r:.0%} word match: read the source line to confirm the story"
    if r >= 0.35 and shared >= 2:
        return "PARTIAL", _ref(src, i), f"only {r:.0%} word match: the source may not say this"
    return "UNVERIFIED", {}, "no source line tells this story"


# ── computed figures ────────────────────────────────────────────────────────

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def safe_eval(expr):
    """Evaluate + - * / ( ) on numbers only.

    >>> safe_eval("31/120*100")
    25.833333333333336
    """
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        raise ValueError("only numbers and + - * / ( ) are allowed in [computed: …]")
    expr = expr.replace("×", "*").replace("÷", "/").replace("x", "*")
    expr = re.sub(r"(?<=\d),(?=\d{3})", "", expr)
    return ev(ast.parse(expr.strip(), mode="eval"))


def _decimals(display):
    m = re.search(r"[.,](\d+)$", display)
    return len(m.group(1)) if m else 0


def check_computed(value, kind, display, expr, sources):
    try:
        result = safe_eval(expr)
    except (ValueError, SyntaxError, ZeroDivisionError) as e:
        return None, f"could not read the formula: {e}"
    tol = 0.5 * 10 ** (-_decimals(display)) + 1e-9
    targets = [result, result * 100] if kind == "percent" else [result]
    if not any(abs(value - t) <= tol for t in targets):
        return False, f"formula gives {result:g}, the draft shows {display}"
    missing = []
    for num in re.findall(r"\d+(?:\.\d+)?", expr.replace(",", "")):
        v = float(num)
        if kind == "percent" and v == 100:
            continue
        if not any(abs(x[0] - v) < 1e-9 for s in sources for line in s.numbers for x in line):
            missing.append(num)
    if missing:
        return False, "formula inputs not in any source: " + ", ".join(missing)
    return True, f"computed: {expr.strip()} = {result:.4g}"


# ── checking a draft ────────────────────────────────────────────────────────

_ONLY_MARKERS = re.compile(r"\s*(?:\[[^\]]+\]\s*)+[.!?؟]?\s*")


def sentences(line):
    """Split a line into sentences; a trailing "[source: …]" belongs to the sentence before it."""
    parts = []
    for chunk in _SENT_SPLIT.split(line):
        for p in re.split(r"\s+[—–]\s+", chunk):
            if not p.strip():
                continue
            if parts and _ONLY_MARKERS.fullmatch(p):
                parts[-1] += " " + p
            else:
                parts.append(p)
    return parts


def check_text(draft_text, sources):
    claims = []
    all_lines = draft_text.splitlines()
    for ln, line in enumerate(all_lines, start=1):
        if not line.strip() or line.lstrip().startswith("<!--"):
            continue
        # "X told me:" followed by the quote on the next line — read them together for stories
        follow = next((l for l in all_lines[ln:] if l.strip()), "") if line.rstrip().endswith(":") else ""
        lm = _LIST_RE.match(line)
        if lm:  # "1. " at the start of a line is a list marker, not a figure
            line = " " * lm.end() + line[lm.end():]
        sents = sentences(line)
        for si, sent in enumerate(sents):
            sn = normalize(sent)
            ctx = tokens(sn)
            marked = _MARK_RE.search(sn)
            cited = _CITE_RE.search(sn)
            computed = _COMPUTED_RE.search(sn)

            def add(ctype, text, status, ref=None, note=""):
                claims.append(dict(id=len(claims) + 1, type=ctype, claim=text, status=status,
                                   draft_line=ln, context=sent.strip()[:200], note=note,
                                   source_file=(ref or {}).get("source_file", ""),
                                   source_line=(ref or {}).get("source_line", ""),
                                   source_text=(ref or {}).get("source_text", "")))

            def flagged():
                if marked:
                    return "MARKED", "the sentence says it still needs checking (" + marked.group(0) + ")"
                if cited:
                    return "CITED", "outside source named: " + cited.group(1).strip() + " — open it and check"
                return None

            # quotes
            for qm in _QUOTE_RE.finditer(sent):
                inner = next(g for g in qm.groups() if g)
                if len(inner.split()) < 3:
                    continue
                status, ref, note = trace_quote(normalize(inner), sources)
                f = flagged()
                if f and status != "TRACED":
                    status, ref, note = f[0], None, f[1]
                add("quote", inner.strip(), status, ref, note)

            # figures
            for value, kind, display, _ in find_numbers(sn, skip_list_marker=False):
                label = display + ("%" if kind == "percent" and "%" not in display else "")
                f = flagged()
                if computed:
                    ok, note = check_computed(value, kind, display, computed.group(1), sources)
                    if ok is not None and (ok or "formula gives" not in note):
                        add(kind, label, "TRACED" if ok else "UNVERIFIED", note=note)
                        continue
                status, ref, note = trace_number(value, kind, ctx, sources)
                if f and status != "TRACED":
                    status, ref, note = f[0], None, f[1]
                add(kind, label, status, ref, note)

            # first-person experience and testimonials
            tm = _TESTIMONIAL_RE.search(sn)
            em = None if tm else _EXPERIENCE_RE.search(sn)
            hit = tm or em
            if hit:
                ctype = "testimonial" if tm else "experience"
                story = sn + " " + normalize(follow) if si == len(sents) - 1 and follow else sn
                status, ref, note = trace_story(story, sources)
                f = flagged()
                if f and status != "TRACED":
                    status, ref, note = f[0], None, f[1]
                add(ctype, hit.group(0).strip(), status, ref, note)
    return claims


def summarize(claims):
    counts = {k: 0 for k in ("TRACED", "PARTIAL", "MARKED", "CITED", "UNVERIFIED")}
    for c in claims:
        counts[c["status"]] += 1
    counts["total"] = len(claims)
    counts["verdict"] = "FAIL" if counts["UNVERIFIED"] else ("REVIEW" if counts["PARTIAL"] else "PASS")
    return counts


def _cell(text, width=70):
    text = str(text).replace("|", "\\|").replace("\n", " ")
    return text if len(text) <= width else text[:width - 1] + "…"


def render(draft_name, source_names, claims, summary):
    out = [f"# Claim check — {draft_name}", "",
           "Sources: " + ", ".join(source_names), "",
           "| # | Type | Claim | Status | Source (file:line) | Draft line | Note |",
           "|---|---|---|---|---|---|---|"]
    for c in claims:
        src = f"{Path(c['source_file']).name}:{c['source_line']}" if c["source_file"] else "—"
        out.append(f"| {c['id']} | {c['type']} | {_cell(c['claim'], 50)} | **{c['status']}** | {src} | "
                   f"{c['draft_line']} | {_cell(c['note'], 80)} |")
    s = summary
    out += ["", f"**Summary:** {s['total']} claims · {s['TRACED']} traced · {s['PARTIAL']} partial · "
                f"{s['MARKED']} marked · {s['CITED']} cited · {s['UNVERIFIED']} unverified → **{s['verdict']}**"]
    if s["UNVERIFIED"]:
        out.append("")
        out.append("Fix each UNVERIFIED claim: add it to a source with where it came from, mark it "
                   "[needs data], show the formula with [computed: …], or cut it.")
    for c in claims:
        if c["status"] == "UNVERIFIED":
            out.append(f"- #{c['id']} line {c['draft_line']}: {_cell(c['context'], 140)}")
    return "\n".join(out)


# ── CLI ─────────────────────────────────────────────────────────────────────

def cmd_check(args):
    draft = Path(args.draft)
    if not draft.is_file():
        print(f"error: draft not found: {draft}", file=sys.stderr)
        return 2
    missing = [p for p in args.source if not Path(p).exists()]
    if missing:
        print("error: source not found: " + ", ".join(missing), file=sys.stderr)
        return 2
    sources = load_sources(args.source)
    claims = check_text(draft.read_text(encoding="utf-8"), sources)
    summary = summarize(claims)
    if args.json:
        print(json.dumps({"draft": str(draft), "sources": [s.name for s in sources],
                          "claims": claims, "summary": summary}, ensure_ascii=False, indent=2))
    else:
        print(render(draft.name, [Path(s.name).name for s in sources], claims, summary))
    return 1 if summary["UNVERIFIED"] and not args.no_fail else 0


_SELF_SOURCE = """DEMO DATA — fictional, for learning
INT-2 @04:10 — صاحب محل: «كنت بكتب الديون في كشكول وبنساها»
من ١٢٠ محل جربوا الـ trial، ٣١ دفعوا الاشتراك.
السعر 149 جنيه في الشهر.
Interview R-7: "I lost track of who owes me money" said the shop owner.
We helped 40 shops move their ledger to the app in March 2026.
"""

_SELF_DRAFT = """1. أول حاجة: الديون بتضيع.
صاحب محل قالي: «كنت بكتب الديون في كشكول وبنساها» (INT-2).
٣١ محل من ١٢٠ دفعوا، يعني 26% [computed: 31/120*100].
السعر ١٤٩ جنيه بس.
ساعدت 500 محل يرجّعوا فلوسهم في شهر.
We helped 40 shops move their ledger in March 2026.
One owner told us: "I lost track of who owes me money".
Our customers say it doubled their collections.
Collections rise 35% in the first month [needs data].
"""


def cmd_selftest(_):
    import doctest
    failures, tests = doctest.testmod(sys.modules[__name__], verbose=False)
    src = [Source("self-source.md", _SELF_SOURCE)]
    claims = check_text(_SELF_DRAFT, src)
    got = [(c["draft_line"], c["type"], c["claim"], c["status"]) for c in claims]
    expect = [
        (2, "testimonial", None, "TRACED"),
        (2, "quote", "كنت بكتب الديون في كشكول وبنساها", "TRACED"),
        (3, "number", "31", "TRACED"),
        (3, "number", "120", "TRACED"),
        (3, "percent", "26%", "TRACED"),
        (4, "money", "149", "TRACED"),
        (5, "number", "500", "UNVERIFIED"),
        (5, "experience", None, "PARTIAL"),
        (6, "number", "40", "TRACED"),
        (6, "date", "2026", "TRACED"),
        (6, "experience", None, "TRACED"),
        (7, "quote", "I lost track of who owes me money", "TRACED"),
        (7, "testimonial", None, "TRACED"),
        (8, "testimonial", None, "UNVERIFIED"),
        (9, "percent", "35%", "MARKED"),
    ]
    problems = []
    for line, ctype, text, status in expect:
        match = [g for g in got if g[0] == line and g[1] == ctype and (text is None or g[2] == text)]
        if not match:
            problems.append(f"line {line}: no {ctype} claim {text or ''}")
        elif match[0][3] != status:
            problems.append(f"line {line} {ctype} {match[0][2]}: got {match[0][3]}, want {status}")
    if any(g[0] == 1 for g in got):
        problems.append("line 1: ordered-list marker was read as a claim")
    if any(g[2] in ("2", "7") for g in got):
        problems.append("source IDs (INT-2, R-7) were read as claims")
    summary = summarize(claims)
    if summary["verdict"] != "FAIL":
        problems.append("verdict should be FAIL (one invented number, one invented testimonial)")
    for p in problems:
        print("FAIL:", p)
    if failures or problems:
        print(f"selftest: {failures} doctest failures, {len(problems)} check failures")
        for g in got:
            print("  ", g)
        return 1
    print(f"selftest: {tests} doctests, {len(expect) + 3} claim checks passed")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] not in ("check", "selftest", "-h", "--help"):
        argv.insert(0, "check")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check a draft against source files")
    c.add_argument("draft", help="the draft (Markdown or text)")
    c.add_argument("--source", "-s", action="append", required=True,
                   help="a source file or folder (repeat for several)")
    c.add_argument("--json", action="store_true", help="print JSON instead of a Markdown table")
    c.add_argument("--no-fail", action="store_true", help="exit 0 even when claims are UNVERIFIED")
    c.set_defaults(fn=cmd_check)
    s = sub.add_parser("selftest", help="run the built-in checks")
    s.set_defaults(fn=cmd_selftest)
    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
