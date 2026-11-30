#!/usr/bin/env python3
"""Content Studio voice profile — deterministic stats from writing samples, standard library only.

Give it the founder's own writing (posts, emails, captions, a transcript of how
they talk). It measures what can be counted and writes a voice profile in
Markdown that the model fills in and keeps (see references/voice-profile-template.md).

Measured:
  sentence length      average and median words per sentence, share of short (≤8) and long (≥25)
  questions            share of sentences that end in ? or ؟ ; exclamations too
  script mix           Arabic share of letters; English terms inside Arabic text (ratio + top terms)
  emoji                emoji per 100 words and the most used ones
  openers / closers    how each sample starts and ends; most common first words of sentences
  repeated phrases     two-word phrases used 2+ times
  layout               lines per paragraph, one-line paragraphs, bullets, numbered lists
  dialect markers      Egyptian vs Gulf vs MSA (formal) word lists, per 100 Arabic words, and a lean

Samples: each file is one sample; a line with only --- splits a file into several.
The dialect lean is a word-list heuristic, not a classifier: read the evidence words.

Examples:
  python3 voice_profile.py samples.md --name "Founder"
  python3 voice_profile.py post1.md post2.md --json
  python3 voice_profile.py samples/ --out voice-profile.md
  python3 voice_profile.py selftest
"""
import argparse
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

# Word lists (written as people type them; matched after light normalisation).
DIALECT_MARKERS = {
    "egyptian": """مش ده دي دول ازاي إزاي ليه عشان علشان كده كدا بتاع بتاعة اوي أوي قوي خالص لسه
                   دلوقتي النهارده بكره امبارح فين ايه إيه عايز عايزة عاوز عاوزين حاجة حاجات بقى
                   برضه ماشي اهو أهو يلا كمان خلاص بجد زي احنا إحنا""",
    "gulf": """شلون وش ليش زين وايد حيل الحين هالحين ابي أبي ابغى أبغى ابغي يبي تبي مب مو
               عاد يالله شي كذا ترا ترى هذولا اللحين يبغى""",
    "msa": """الذي التي الذين اللذين هذا هذه هؤلاء ذلك تلك لماذا كيف سوف لكن ليس ليست إذ
              حيث لذلك إذا أيضا أيضاً قد لم لن ينبغي يجب عندما بينما نحن""",
}

_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF☀-➿⭐⭕←-⇿⌀-⏿]"
    "️?")
_AR_LETTER = re.compile(r"[؀-ۿ]")
_LAT_LETTER = re.compile(r"[A-Za-z]")
_WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")
_SENT_RE = re.compile(r"[^.!?؟…\n]+[.!?؟…]*")
_BULLET_RE = re.compile(r"^\s*(?:[-*•·▪◾✅✔️👉]|•)\s+")
_NUMBERED_RE = re.compile(r"^\s*[0-9٠-٩]{1,2}[.)\-]\s+")


def norm_ar(word):
    """Light Arabic normalisation for list matching.

    >>> norm_ar("إزّاي"), norm_ar("حاجة")
    ('ازاي', 'حاجه')
    """
    word = re.sub(r"[ً-ٰٟـ]", "", word)
    word = re.sub("[أإآ]", "ا", word)
    return word.replace("ى", "ي").replace("ة", "ه").lower()


MARKER_SETS = {k: set(norm_ar(w) for w in v.split()) for k, v in DIALECT_MARKERS.items()}
_FUTURE_HA = re.compile(r"^[وف]?ه[تينا][؀-ۿ]{2,}$")  # هتعمل / هنبدأ / هيكسب (Egyptian future)


def split_samples(texts):
    samples = []
    for text in texts:
        for part in re.split(r"(?m)^\s*-{3,}\s*$", text):
            part = "\n".join(l for l in part.splitlines() if not l.lstrip().startswith(("<!--", "> DEMO DATA")))
            if part.strip():
                samples.append(part.strip())
    return samples


def sentences(text):
    out = []
    for line in text.splitlines():
        line = _BULLET_RE.sub("", _NUMBERED_RE.sub("", line))
        for m in _SENT_RE.finditer(line):
            s = m.group(0).strip()
            if _WORD_RE.search(s):
                out.append(s)
    return out


def words(text):
    """Words, without emoji and without a detached article (الـ before an English term)."""
    return [w for w in _WORD_RE.findall(_EMOJI_RE.sub(" ", text)) if norm_ar(w) != "ال"]


def is_arabic(word):
    return bool(_AR_LETTER.match(word))


def first_words(sentence, n):
    return " ".join(words(sentence)[:n])


def profile(texts, name="Founder"):
    samples = split_samples(texts)
    if not samples:
        raise ValueError("no text in the samples")
    all_text = "\n\n".join(samples)
    sents = [s for smp in samples for s in sentences(smp)]
    lengths = [len(words(s)) for s in sents]
    ws = words(all_text)
    n_words = len(ws)
    ar_words = [w for w in ws if is_arabic(w)]
    lat_words = [w for w in ws if _LAT_LETTER.match(w)]
    ar_letters = len(_AR_LETTER.findall(all_text))
    lat_letters = len(_LAT_LETTER.findall(all_text))
    emojis = [m.group(0).replace("️", "") for m in _EMOJI_RE.finditer(all_text)]

    # dialect markers
    hits = {k: Counter() for k in MARKER_SETS}
    for w in ar_words:
        nw = norm_ar(w)
        for k, s in MARKER_SETS.items():
            if nw in s:
                hits[k][nw] += 1
        if _FUTURE_HA.match(nw) and nw not in MARKER_SETS["msa"]:
            hits["egyptian"]["ه+verb (future)"] += 1
    per100 = {k: (100 * sum(c.values()) / len(ar_words) if ar_words else 0.0) for k, c in hits.items()}
    ranked = sorted(per100.items(), key=lambda kv: kv[1], reverse=True)
    if not ar_words:
        lean = "not Arabic (no Arabic words)"
    elif ranked[0][1] == 0:
        lean = "unclear (no marker words found)"
    elif ranked[1][1] and ranked[0][1] < 1.25 * ranked[1][1]:
        lean = f"mixed: {ranked[0][0]} + {ranked[1][0]}"
    else:
        lean = ranked[0][0]
    if lean == "msa" and per100["egyptian"] + per100["gulf"] < 1.0:
        lean = "msa (formal Arabic, almost no dialect words)"
    elif lean == "msa":
        lean = "White Arabic (MSA base with some dialect words)"

    # openers and closers
    openers = [first_words(sentences(s)[0], 4) for s in samples if sentences(s)]
    closers = [" ".join(words(sentences(s)[-1])[-5:]) for s in samples if sentences(s)]
    first_word = Counter(norm_ar(words(s)[0]) if is_arabic(words(s)[0]) else words(s)[0].lower()
                         for s in sents if words(s))

    # repeated two-word phrases
    bigrams = Counter()
    for s in sents:
        w = [norm_ar(x) if is_arabic(x) else x.lower() for x in words(s)]
        bigrams.update(zip(w, w[1:]))
    repeated = [(" ".join(b), c) for b, c in bigrams.most_common(30) if c >= 2][:8]

    # layout
    paras = [p for smp in samples for p in re.split(r"\n\s*\n", smp) if p.strip()]
    para_lines = [len([l for l in p.splitlines() if l.strip()]) for p in paras]
    lines = [l for smp in samples for l in smp.splitlines() if l.strip()]

    english_terms = Counter(w.lower() for w in lat_words) if ar_words else Counter()
    q = sum(1 for s in sents if s.rstrip().endswith(("?", "؟")))
    ex = sum(1 for s in sents if s.rstrip().endswith("!"))
    return {
        "name": name,
        "samples": len(samples),
        "sentences": len(sents),
        "words": n_words,
        "avg_sentence_words": round(statistics.mean(lengths), 2) if lengths else 0.0,
        "median_sentence_words": statistics.median(lengths) if lengths else 0,
        "short_sentence_share": round(sum(1 for x in lengths if x <= 8) / len(lengths), 3) if lengths else 0.0,
        "long_sentence_share": round(sum(1 for x in lengths if x >= 25) / len(lengths), 3) if lengths else 0.0,
        "question_ratio": round(q / len(sents), 3) if sents else 0.0,
        "exclamation_ratio": round(ex / len(sents), 3) if sents else 0.0,
        "arabic_letter_share": round(ar_letters / (ar_letters + lat_letters), 3) if ar_letters + lat_letters else 0.0,
        "english_term_ratio_in_arabic": round(len(lat_words) / n_words, 3) if ar_words and n_words else 0.0,
        "top_english_terms": english_terms.most_common(10),
        "emoji_per_100_words": round(100 * len(emojis) / n_words, 2) if n_words else 0.0,
        "top_emoji": Counter(emojis).most_common(5),
        "sample_openers": openers,
        "sample_closers": closers,
        "common_sentence_starts": [(w, c) for w, c in first_word.most_common(8) if c >= 2],
        "repeated_phrases": repeated,
        "avg_lines_per_paragraph": round(statistics.mean(para_lines), 2) if para_lines else 0.0,
        "one_line_paragraph_share": round(sum(1 for x in para_lines if x == 1) / len(para_lines), 3) if para_lines else 0.0,
        "bullet_line_share": round(sum(1 for l in lines if _BULLET_RE.match(l)) / len(lines), 3) if lines else 0.0,
        "numbered_line_share": round(sum(1 for l in lines if _NUMBERED_RE.match(l)) / len(lines), 3) if lines else 0.0,
        "dialect_markers_per_100_arabic_words": {k: round(v, 2) for k, v in per100.items()},
        "dialect_evidence": {k: c.most_common(8) for k, c in hits.items()},
        "dialect_lean": lean,
    }


def _pct(x):
    return f"{x * 100:.0f}%"


def _pairs(pairs):
    return ", ".join(f"{a} ×{b}" for a, b in pairs) if pairs else "—"


def render(p):
    d = p["dialect_markers_per_100_arabic_words"]
    ev = p["dialect_evidence"]
    lines = [
        f"# Voice profile — {p['name']}",
        "",
        f"Built by `voice_profile.py` from {p['samples']} samples ({p['words']} words, {p['sentences']} sentences). "
        "Part A is measured; Part B is for the model to fill from the same samples, quoting them.",
        "",
        "## Part A — measured",
        "",
        "| Measure | Value | Use it as |",
        "|---|---|---|",
        f"| Average sentence | {p['avg_sentence_words']} words (median {p['median_sentence_words']}) | keep drafts within ±30% |",
        f"| Short sentences (≤8 words) | {_pct(p['short_sentence_share'])} | rhythm target |",
        f"| Long sentences (≥25 words) | {_pct(p['long_sentence_share'])} | ceiling for long sentences |",
        f"| Questions | {_pct(p['question_ratio'])} of sentences | how often to ask the reader |",
        f"| Exclamations | {_pct(p['exclamation_ratio'])} of sentences | energy ceiling |",
        f"| Arabic share of letters | {_pct(p['arabic_letter_share'])} | main language |",
        f"| English terms inside Arabic | {_pct(p['english_term_ratio_in_arabic'])} of words | code-switching level |",
        f"| Emoji | {p['emoji_per_100_words']} per 100 words | {_pairs(p['top_emoji'])} |",
        f"| Lines per paragraph | {p['avg_lines_per_paragraph']} (one-line paragraphs {_pct(p['one_line_paragraph_share'])}) | layout |",
        f"| Bullet / numbered lines | {_pct(p['bullet_line_share'])} / {_pct(p['numbered_line_share'])} | list habit |",
        "",
        "**English terms kept in English:** " + _pairs(p["top_english_terms"]),
        "",
        "**How samples open:** " + (" · ".join(f"«{o}»" for o in p["sample_openers"]) or "—"),
        "",
        "**How samples close:** " + (" · ".join(f"«{c}»" for c in p["sample_closers"]) or "—"),
        "",
        "**Common sentence starts:** " + _pairs(p["common_sentence_starts"]),
        "",
        "**Repeated phrases:** " + _pairs(p["repeated_phrases"]),
        "",
        "**Dialect markers per 100 Arabic words:** "
        f"Egyptian {d['egyptian']} · Gulf {d['gulf']} · MSA {d['msa']} → lean: **{p['dialect_lean']}**",
        "",
        f"- Egyptian evidence: {_pairs(ev['egyptian'])}",
        f"- Gulf evidence: {_pairs(ev['gulf'])}",
        f"- MSA evidence: {_pairs(ev['msa'])}",
        "",
        "The lean is a word-list count, not a classifier. Shared words (يعني, بس) are not counted.",
        "",
        "## Part B — for the model to fill (quote the samples as evidence)",
        "",
        "- **Who they write for:**",
        "- **Stance / beliefs they repeat:**",
        "- **Tone in three words:**",
        "- **Words and phrases they use (verbatim):**",
        "- **Words they never use / would never say:**",
        "- **How they tell a story (I / we / you):**",
        "- **How they handle numbers and proof:**",
        "- **CTA style:**",
        "- **Do / don't list for drafts:**",
        "",
        "Hard rule carried with this profile: the voice is copied, the experiences are not. "
        "Never write a story, client result or number in this voice that the founder did not give.",
    ]
    return "\n".join(lines)


def read_inputs(paths):
    texts = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            texts += [f.read_text(encoding="utf-8") for f in sorted(p.rglob("*")) if f.suffix in (".md", ".txt")]
        else:
            texts.append(p.read_text(encoding="utf-8"))
    return texts


def cmd_build(args):
    missing = [p for p in args.samples if not Path(p).exists()]
    if missing:
        print("error: not found: " + ", ".join(missing), file=sys.stderr)
        return 2
    try:
        p = profile(read_inputs(args.samples), args.name)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    out = json.dumps(p, ensure_ascii=False, indent=2) if args.json else render(p)
    if args.out:
        Path(args.out).write_text(out + "\n", encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        print(out)
    return 0


def cmd_selftest(_):
    import doctest
    failures, tests = doctest.testmod(sys.modules[__name__], verbose=False)
    # Hand-checked: 3 sentences of 4, 2 and 4 words → 10 words, avg 3.33;
    # 1 question of 3; 1 English word of 10; 1 emoji → 10 per 100 words;
    # Egyptian markers ده, مش, خالص, إزاي = 4 per 9 Arabic words; no MSA or Gulf markers.
    p = profile(["ده مش صعب خالص.\nإزاي تبدأ؟\nابدأ من offer واضح 🚀"], "test")
    checks = [
        (p["sentences"], 3), (p["words"], 10), (p["avg_sentence_words"], 3.33),
        (p["question_ratio"], 0.333), (p["english_term_ratio_in_arabic"], 0.1),
        (p["emoji_per_100_words"], 10.0), (p["dialect_lean"], "egyptian"),
        (p["dialect_markers_per_100_arabic_words"]["egyptian"], 44.44),
        (p["dialect_markers_per_100_arabic_words"]["msa"], 0.0),
    ]
    g = profile(["شلون الحال؟ ابي اعرف وش السالفة. زين وايد."], "gulf")
    m = profile(["هذا هو المنهج الذي نتبعه. لذلك يجب أن نبدأ بالسؤال: لماذا يشتري العميل؟"], "msa")
    checks += [(g["dialect_lean"], "gulf"), (m["dialect_lean"].startswith("msa"), True)]
    bad = [(i, got, want) for i, (got, want) in enumerate(checks) if got != want]
    for i, got, want in bad:
        print(f"FAIL check {i}: got {got!r}, want {want!r}")
    if failures or bad:
        print(f"selftest: {failures} doctest failures, {len(bad)} check failures")
        return 1
    print(f"selftest: {tests} doctests, {len(checks)} profile checks passed")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] not in ("build", "selftest", "-h", "--help"):
        argv.insert(0, "build")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build a voice profile from samples")
    b.add_argument("samples", nargs="+", help="sample files or folders")
    b.add_argument("--name", default="Founder", help="whose voice this is")
    b.add_argument("--json", action="store_true", help="print the measurements as JSON")
    b.add_argument("--out", help="write to this file instead of printing")
    b.set_defaults(fn=cmd_build)
    s = sub.add_parser("selftest", help="run the built-in checks")
    s.set_defaults(fn=cmd_selftest)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
