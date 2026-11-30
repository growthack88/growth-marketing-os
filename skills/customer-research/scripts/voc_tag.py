#!/usr/bin/env python3
"""Voice-of-customer tagger — a keyword FIRST PASS over reviews, comments and interview lines.

Standard library only. Reads a CSV, tags each row with objections, motives and
alternatives from a keyword dictionary (English + Egyptian/Gulf Arabic), and prints an
evidence table where every number points back to row IDs.

Keyword tagging is a first pass, not the analysis: it misses sarcasm, negation and
words it has never seen. The model (or you) reads the tagged rows, the untagged rows
and the possible-negation rows, then corrects the tags before drawing conclusions.

Input CSV columns: id, source, text  (required) · rating, segment, date (optional).
Lines starting with # are skipped, so a CSV can carry a comment header.

  python3 voc_tag.py reviews.csv
  python3 voc_tag.py reviews.csv --json
  python3 voc_tag.py reviews.csv --tags my-tags.json        # replace the built-in dictionary
  python3 voc_tag.py reviews.csv --add-tags extra-tags.json # add/override tags on top of it
  python3 voc_tag.py selftest
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
BUILTIN_TAGS = os.path.join(HERE, "..", "references", "tags.json")
KINDS = ("objection", "motive", "alternative")
QUOTE_MAX = 160

# ── Arabic normalisation ────────────────────────────────────────────────────

TASHKEEL = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭ]")
TATWEEL = "ـ"
CHAR_MAP = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ئ": "ي", "ؤ": "و",
    "ة": "ه",
    "گ": "ك", "ک": "ك", "ی": "ي",
    "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4",
    "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9",
})
REPEATS = re.compile(r"(.)\1{2,}")
TOKEN = re.compile(r"[^\W_]+", re.UNICODE)

# Arabic clitics stripped from the front of a word (longest first).
PREFIXES = ("وبال", "وال", "بال", "فال", "كال", "لل", "ال", "و", "ف", "ب", "ل", "ك")
NEGATORS = {"مش", "مو", "ما", "مب", "مهو", "مهي", "مافي", "مفيش", "ليس", "لا", "ولا", "غير",
            "not", "no", "never", "isn", "wasn", "doesn", "didn", "don", "aren", "nothing"}


def normalize(text):
    """Lower-case, strip tashkeel/tatweel, unify alef/ya/ta marbuta/hamza seats,
    Western digits, and collapse letters stretched 3+ times ("غاااالي" → "غالي").

    >>> normalize("أَصْليّة")
    'اصليه'
    >>> normalize("غاااالي جداً")
    'غالي جدا'
    >>> normalize("مستشفى ٦٥٠ إيه")
    'مستشفي 650 ايه'
    """
    text = (text or "").lower()
    text = TASHKEEL.sub("", text).replace(TATWEEL, "")
    text = text.translate(CHAR_MAP)
    text = REPEATS.sub(r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def tokens(text):
    return TOKEN.findall(normalize(text))


def variants(tok):
    """The word, plus the word with one Arabic clitic removed (keeps at least 2 letters).

    >>> sorted(variants("والرقبه"))
    ['الرقبه', 'رقبه', 'والرقبه']
    """
    out = {tok}
    for p in PREFIXES:
        if tok.startswith(p) and len(tok) - len(p) >= 2:
            out.add(tok[len(p):])
    return out


def _word_hit(tok, kw, exact):
    return any((v == kw) if exact else v.startswith(kw) for v in variants(tok))


def find_keyword(toks, keyword):
    """Return the token positions where a keyword (or phrase) starts.

    >>> find_keyword(tokens("السعر غالي شوية"), "غالي")
    [1]
    >>> find_keyword(tokens("مش زي الصورة خالص"), "زي الصور")
    [1]
    >>> find_keyword(tokens("I paid COD"), "cod$"), find_keyword(tokens("promo code"), "cod$")
    ([2], [])
    """
    exact = keyword.endswith("$")
    parts = normalize(keyword.rstrip("$")).split()
    if not parts:
        return []
    hits = []
    for i in range(len(toks) - len(parts) + 1):
        ok = True
        for j, part in enumerate(parts):
            last = j == len(parts) - 1
            if not _word_hit(toks[i + j], part, exact and last):
                ok = False
                break
        if ok:
            hits.append(i)
    return hits


# ── dictionary ──────────────────────────────────────────────────────────────

def load_tags(path=None, add_path=None):
    """Load {kind: {tag: {label_en, label_ar, keywords}}}; optionally merge extra tags."""
    with open(path or BUILTIN_TAGS, encoding="utf-8") as fh:
        data = json.load(fh)
    if add_path:
        with open(add_path, encoding="utf-8") as fh:
            extra = json.load(fh)
        for kind in KINDS:
            data.setdefault(kind, {}).update(extra.get(kind, {}))
    tags = {}
    for kind in KINDS:
        for name, spec in (data.get(kind) or {}).items():
            kws = [k for k in spec.get("keywords", []) if str(k).strip()]
            if not kws:
                raise ValueError(f"tag '{name}' has no keywords")
            tags[(kind, name)] = {"label_en": spec.get("label_en", name),
                                  "label_ar": spec.get("label_ar", ""), "keywords": kws}
    if not tags:
        raise ValueError("the tag dictionary is empty")
    return tags


# ── tagging ─────────────────────────────────────────────────────────────────

def tag_text(text, tags):
    """Tag one text. Returns {(kind, tag): {"keywords": [...], "negated": bool}}.

    A tag is 'negated' when EVERY keyword hit for it follows a negator (مش غالي,
    ومش مريحة, not expensive). It still counts, but the row is listed for a human to check.
    """
    toks = tokens(text)
    found = {}
    for key, spec in tags.items():
        kws, plain_hit = [], False
        for kw in spec["keywords"]:
            for pos in find_keyword(toks, kw):
                kws.append(kw)
                if not (pos > 0 and variants(toks[pos - 1]) & NEGATORS):
                    plain_hit = True
        if kws:
            found[key] = {"keywords": sorted(set(kws)), "negated": not plain_hit}
    return found


def read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        # lines starting with # are comments (e.g. a "DEMO DATA — fictional" header)
        reader = csv.DictReader(line for line in fh if not line.lstrip().startswith("#"))
        if not reader.fieldnames:
            raise ValueError("the CSV is empty")
        cols = {c.strip().lower(): c for c in reader.fieldnames if c}
        missing = [c for c in ("id", "source", "text") if c not in cols]
        if missing:
            raise ValueError(f"missing column(s): {', '.join(missing)} (need id, source, text)")
        rows, seen = [], set()
        for n, raw in enumerate(reader, start=2):
            get = lambda c: (raw.get(cols[c]) or "").strip() if c in cols else ""
            rid, text = get("id"), get("text")
            if not rid and not text:
                continue
            if not rid:
                raise ValueError(f"line {n}: row has text but no id")
            if rid in seen:
                raise ValueError(f"duplicate id {rid}")
            seen.add(rid)
            rating = get("rating")
            try:
                rating = float(rating) if rating else None
            except ValueError:
                raise ValueError(f"line {n}: rating '{rating}' is not a number")
            rows.append({"id": rid, "source": get("source"), "text": text, "rating": rating,
                         "segment": get("segment"), "date": get("date")})
    if not rows:
        raise ValueError("no rows with text")
    return rows


def quote(text):
    return text if len(text) <= QUOTE_MAX else text[:QUOTE_MAX].rstrip() + "…"


def analyze(rows, tags):
    """Tag every row and build the evidence table, top objection and manual-check lists."""
    total = len(rows)
    per_row, by_tag = {}, {key: [] for key in tags}
    for r in rows:
        found = tag_text(r["text"], tags)
        per_row[r["id"]] = found
        for key in found:
            by_tag[key].append(r)

    table = []
    for (kind, name), hit_rows in by_tag.items():
        if not hit_rows:
            continue
        ratings = [r["rating"] for r in hit_rows if r["rating"] is not None]
        segs = Counter(r["segment"] for r in hit_rows if r["segment"])
        sample = next((r for r in hit_rows if not per_row[r["id"]][(kind, name)]["negated"]), hit_rows[0])
        table.append({
            "kind": kind, "tag": name,
            "label_en": tags[(kind, name)]["label_en"], "label_ar": tags[(kind, name)]["label_ar"],
            "count": len(hit_rows), "share": len(hit_rows) / total,
            "avg_rating": round(sum(ratings) / len(ratings), 2) if ratings else None,
            "rated_rows": len(ratings),
            "segments": dict(segs.most_common()),
            "ids": [r["id"] for r in hit_rows],
            "negated_ids": [r["id"] for r in hit_rows if per_row[r["id"]][(kind, name)]["negated"]],
            "sample": {"id": sample["id"], "text": quote(sample["text"])},
        })
    table.sort(key=lambda t: (KINDS.index(t["kind"]), -t["count"], t["tag"]))

    objections = [t for t in table if t["kind"] == "objection"]
    top = None
    if objections:
        best = max(t["count"] for t in objections)
        tied = [t for t in objections if t["count"] == best]
        # tie-break: lower average rating hurts more; then alphabetical for a stable answer
        tied.sort(key=lambda t: (t["avg_rating"] if t["avg_rating"] is not None else 99, t["tag"]))
        lead = tied[0]
        co = Counter()
        for rid in lead["ids"]:
            for (kind, name) in per_row[rid]:
                if kind == "objection" and name != lead["tag"]:
                    co[name] += 1
        top = {"tag": lead["tag"], "label_en": lead["label_en"], "label_ar": lead["label_ar"],
               "count": lead["count"], "share": lead["share"], "ids": lead["ids"],
               "segments": lead["segments"],
               "top_segment": next(iter(lead["segments"]), None),
               "tied_with": [t["tag"] for t in tied[1:]],
               "co_occurs": dict(co.most_common(3)),
               "sample": lead["sample"]}

    untagged = [{"id": r["id"], "source": r["source"], "text": quote(r["text"])}
                for r in rows if not per_row[r["id"]]]
    negation = []
    for r in rows:
        neg = [name for (kind, name), v in per_row[r["id"]].items() if v["negated"]]
        if neg:
            negation.append({"id": r["id"], "tags": sorted(neg), "text": quote(r["text"])})
    return {
        "rows": total,
        "tagged": total - len(untagged),
        "untagged_count": len(untagged),
        "table": table,
        "top_objection": top,
        "untagged": untagged,
        "possible_negation": negation,
        "row_tags": {rid: sorted(f"{k}:{n}" for (k, n) in found) for rid, found in per_row.items()},
        "note": "Keyword first pass. Read the tagged, untagged and possible-negation rows and correct the tags before drawing conclusions.",
    }


# ── output ──────────────────────────────────────────────────────────────────

def pct(x):
    return f"{x * 100:.1f}%"


def fmt_segments(segs):
    return ", ".join(f"{k} {v}" for k, v in segs.items()) or "—"


def render(res, dict_name):
    out = []
    out.append("# VOC TAG — keyword first pass (read and correct before you rely on it)")
    out.append("")
    out.append(f"rows: {res['rows']} · tagged: {res['tagged']} · untagged: {res['untagged_count']} · dictionary: {dict_name}")
    out.append("share = rows with the tag ÷ all rows; one row can carry several tags.")
    titles = {"objection": "OBJECTIONS", "motive": "MOTIVES", "alternative": "ALTERNATIVES"}
    for kind in KINDS:
        rows = [t for t in res["table"] if t["kind"] == kind]
        out.append("")
        out.append(f"## {titles[kind]}")
        if not rows:
            out.append("(none found)")
            continue
        out.append("")
        out.append("| tag | count | share | avg rating (rated rows) | segments | quote IDs | sample quote |")
        out.append("|---|---|---|---|---|---|---|")
        for t in rows:
            ids = ", ".join(t["ids"])
            if t["negated_ids"]:
                ids += f" (check negation: {', '.join(t['negated_ids'])})"
            rating = f"{t['avg_rating']:.1f} (n={t['rated_rows']})" if t["avg_rating"] is not None else "—"
            sample = f"{t['sample']['id']} «{t['sample']['text']}»"
            out.append(f"| {t['tag']} | {t['count']} | {pct(t['share'])} | {rating} | {fmt_segments(t['segments'])} | {ids} | {sample} |")
    out.append("")
    top = res["top_objection"]
    out.append("## TOP OBJECTION")
    if top:
        out.append(f"{top['tag']} ({top['label_en']} · {top['label_ar']}): {top['count']} of {res['rows']} rows ({pct(top['share'])})")
        out.append(f"- supporting IDs: {', '.join(top['ids'])}")
        out.append(f"- segments: {fmt_segments(top['segments'])} → most affected: {top['top_segment'] or '— (no segment column)'}")
        if top["co_occurs"]:
            out.append("- appears in the same rows as: " + ", ".join(f"{k} ({v})" for k, v in top["co_occurs"].items()))
        if top["tied_with"]:
            out.append(f"- TIED with: {', '.join(top['tied_with'])} (picked the one with the lower average rating; read both)")
        out.append(f"- sample: {top['sample']['id']} «{top['sample']['text']}»")
    else:
        out.append("No objection keywords found. Read the rows; your dictionary may not cover this product.")
    out.append("")
    out.append("## READ BY HAND")
    out.append(f"Untagged rows ({len(res['untagged'])}) — the dictionary missed these; read each one:")
    for u in res["untagged"] or []:
        out.append(f"- {u['id']} [{u['source']}] «{u['text']}»")
    if not res["untagged"]:
        out.append("- none")
    out.append(f"Possible negation ({len(res['possible_negation'])}) — every hit follows مش / not / ما…; the tag may be wrong:")
    for n in res["possible_negation"] or []:
        out.append(f"- {n['id']} → {', '.join(n['tags'])} «{n['text']}»")
    if not res["possible_negation"]:
        out.append("- none")
    out.append("")
    out.append(res["note"])
    return "\n".join(out)


# ── self-test ───────────────────────────────────────────────────────────────

SELFTEST_ROWS = [
    # hand-checked: price → S1, S2, S4 (S4 negated) = 3 · trust → S2, S3 = 2 · delivery → S5 = 1
    {"id": "S1", "source": "t", "text": "غاااالي جداً", "rating": 2.0, "segment": "a", "date": ""},
    {"id": "S2", "source": "t", "text": "Is it legit? looks overpriced", "rating": None, "segment": "b", "date": ""},
    {"id": "S3", "source": "t", "text": "مش زي الصورة", "rating": 1.0, "segment": "a", "date": ""},
    {"id": "S4", "source": "t", "text": "مش غالي خالص", "rating": 5.0, "segment": "a", "date": ""},
    {"id": "S5", "source": "t", "text": "الطلب اتأخّر أسبوع", "rating": 2.0, "segment": "b", "date": ""},
    {"id": "S6", "source": "t", "text": "فيه لون أزرق؟", "rating": None, "segment": "", "date": ""},
]


def selftest():
    import doctest
    failures, tests = doctest.testmod(verbose=False)
    tags = load_tags()
    res = analyze(SELFTEST_ROWS, tags)
    counts = {t["tag"]: t["count"] for t in res["table"]}
    assert counts.get("price") == 3, counts
    assert counts.get("trust") == 2, counts
    assert counts.get("delivery") == 1, counts
    assert res["top_objection"]["tag"] == "price"
    assert res["top_objection"]["ids"] == ["S1", "S2", "S4"]
    assert [u["id"] for u in res["untagged"]] == ["S6"]
    assert [n["id"] for n in res["possible_negation"]] == ["S4"]
    assert abs(res["top_objection"]["share"] - 0.5) < 1e-9
    print(f"selftest: {tests} doctests, {failures} failures; hand-checked tagging case passed")
    return 1 if failures else 0


# ── CLI ─────────────────────────────────────────────────────────────────────

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["selftest"]:
        return selftest()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv", help="CSV with id, source, text (+ optional rating, segment, date)")
    p.add_argument("--tags", help="tag dictionary JSON that REPLACES the built-in one (same shape as references/tags.json)")
    p.add_argument("--add-tags", help="tag dictionary JSON whose tags are ADDED to (or override) the dictionary")
    p.add_argument("--json", action="store_true", help="print JSON instead of the Markdown report")
    a = p.parse_args(argv)
    try:
        tags = load_tags(a.tags, a.add_tags)
        rows = read_rows(a.csv)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    res = analyze(rows, tags)
    name = os.path.basename(a.tags) if a.tags else "built-in (references/tags.json)"
    if a.add_tags:
        name += f" + {os.path.basename(a.add_tags)}"
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(render(res, name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
