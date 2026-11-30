#!/usr/bin/env python3
"""Growth Strategy calculator — channel economics and backlog ranking, standard library only.

Every command prints the formula and the assumptions it used, so a chat-only
assistant can show the same working by hand.

  channels     CAC, payback months and contribution LTV:CAC per channel (CSV in)
  prioritize   rank a backlog by a transparent weighted score (CSV in) and draft
               the top idea as an experiment card for Experiment Coach
  selftest     run the built-in checks

CSV files may start with comment lines that begin with "#" (for example
"# DEMO DATA — fictional, for learning"); they are skipped.

channels CSV columns (one row per channel, money in one currency):
  channel, spend, new_customers, first_order_margin,
  monthly_margin_per_customer, retention_months_assumed

prioritize CSV columns (scores are whole numbers 1-5):
  idea, impact, evidence, cost, speed
  cost: 5 = cheap, 1 = expensive.   speed: 5 = we learn fast, 1 = slow.
  optional: audience, hypothesis, owner, metric, cost_note

Examples:
  python3 growth_calc.py channels ../examples/demo-channels.csv
  python3 growth_calc.py prioritize ../examples/demo-backlog.csv --weights impact=2,evidence=1,cost=1,speed=1
  python3 growth_calc.py prioritize backlog.csv --json
"""
import argparse
import csv
import io
import json
import sys
from fractions import Fraction

CHANNEL_COLUMNS = ["channel", "spend", "new_customers", "first_order_margin",
                   "monthly_margin_per_customer", "retention_months_assumed"]
BACKLOG_COLUMNS = ["idea", "impact", "evidence", "cost", "speed"]
CRITERIA = ["impact", "evidence", "cost", "speed"]
DEFAULT_WEIGHTS = {"impact": 2, "evidence": 1, "cost": 1, "speed": 1}

# Fields Experiment Coach needs to plan a test (see
# skills/experiment-coach/references/experiment-log.md). The card draft always has all of them.
CARD_FIELDS = ["title", "audience", "hypothesis", "owner", "cost", "primary_metric",
               "guardrail_metric", "sample", "deadline", "decision_threshold",
               "next_step", "why_this_one"]

CHANNEL_ASSUMPTIONS = [
    "Margins are contribution margins per customer (after product cost, shipping, payment and "
    "COD fees, returns), not revenue.",
    "retention_months_assumed is an ASSUMPTION unless it comes from your own cohort data: the "
    "number of months AFTER the first order that a customer keeps buying.",
    "CAC = spend / new customers in the same period. It is the cost you entered only "
    "(no team time or tools unless you added them to spend).",
    "No discounting and no organic halo: a channel that also lifts other channels is not credited.",
    "Platform-reported customers are not store customers. Use delivered / paying customers.",
]


class CalcError(ValueError):
    """A clear, user-facing input error."""


# ---------------------------------------------------------------- CSV helpers
def read_csv_text(text):
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if not lines:
        raise CalcError("the CSV is empty (no header row found)")
    reader = csv.DictReader(io.StringIO("\n".join(lines)))
    reader.fieldnames = [(f or "").strip().lower() for f in reader.fieldnames]
    rows = []
    for row in reader:
        rows.append({(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if k})
    if not rows:
        raise CalcError("the CSV has a header but no data rows")
    return reader.fieldnames, rows


def need_columns(fieldnames, required):
    missing = [c for c in required if c not in fieldnames]
    if missing:
        raise CalcError("missing column(s): " + ", ".join(missing) + ". Required: " + ", ".join(required))


def number(value, field, row_label, allow_zero=True):
    try:
        x = float(value.replace(",", ""))
    except (ValueError, AttributeError):
        raise CalcError(f"{row_label}: '{field}' must be a number, got '{value}'")
    if x != x or x in (float("inf"), float("-inf")):
        raise CalcError(f"{row_label}: '{field}' must be a finite number")
    if x < 0:
        raise CalcError(f"{row_label}: '{field}' can't be negative ({value})")
    if not allow_zero and x == 0:
        raise CalcError(f"{row_label}: '{field}' must be more than 0")
    return x


# ---------------------------------------------------------------- channels
def channel_economics(row, label="row"):
    """One channel's economics. Returns a dict; never NaN or Infinity.

    CAC            = spend / new_customers
    payback_months = 0 if first_order_margin >= CAC
                     else (CAC - first_order_margin) / monthly_margin_per_customer
                     (None = never pays back at the current monthly margin)
    LTV            = first_order_margin + monthly_margin_per_customer * retention_months_assumed
    LTV:CAC        = LTV / CAC
    """
    name = row.get("channel") or label
    spend = number(row.get("spend", ""), "spend", name)
    customers = number(row.get("new_customers", ""), "new_customers", name, allow_zero=False)
    first = number(row.get("first_order_margin", ""), "first_order_margin", name)
    monthly = number(row.get("monthly_margin_per_customer", ""), "monthly_margin_per_customer", name)
    months = number(row.get("retention_months_assumed", ""), "retention_months_assumed", name)

    cac = spend / customers
    if first >= cac:
        payback = 0.0
    elif monthly > 0:
        payback = (cac - first) / monthly
    else:
        payback = None
    ltv = first + monthly * months
    ratio = ltv / cac if cac > 0 else None
    pays_back_in_life = payback is not None and payback <= months
    if ratio is None:
        verdict = "no spend recorded: CAC is 0, ratio not meaningful (check if costs are missing)"
    elif payback is None:
        verdict = "never pays back at the current monthly margin"
    elif not pays_back_in_life:
        verdict = "does not pay back within the assumed customer life"
    else:
        verdict = "pays back within the assumed customer life"
    return {
        "channel": name, "spend": spend, "new_customers": customers,
        "first_order_margin": first, "monthly_margin_per_customer": monthly,
        "retention_months_assumed": months,
        "cac": round(cac, 2),
        "payback_months": None if payback is None else round(payback, 2),
        "ltv": round(ltv, 2),
        "ltv_to_cac": None if ratio is None else round(ratio, 2),
        "pays_back_within_assumed_life": pays_back_in_life,
        "verdict": verdict,
    }


def channels_report(text):
    fieldnames, rows = read_csv_text(text)
    need_columns(fieldnames, CHANNEL_COLUMNS)
    results = [channel_economics(r, f"row {i + 1}") for i, r in enumerate(rows)]
    return {
        "formulas": {
            "cac": "spend / new_customers",
            "payback_months": "max(0, CAC - first_order_margin) / monthly_margin_per_customer",
            "ltv": "first_order_margin + monthly_margin_per_customer x retention_months_assumed",
            "ltv_to_cac": "LTV / CAC",
        },
        "assumptions": CHANNEL_ASSUMPTIONS,
        "channels": results,
        "note": "Ranking channels on this table alone is a hypothesis: the numbers say what each "
                "channel cost in this period, not what more spend would buy. Test before scaling.",
    }


def fmt(x, unit=""):
    if x is None:
        return "n/a"
    return f"{x:,.2f}{unit}"


def print_channels(rep):
    print("Channel economics (money in your currency; months are months)")
    print("Formulas: " + "; ".join(f"{k} = {v}" for k, v in rep["formulas"].items()))
    print()
    head = ["channel", "CAC", "payback (mo)", "LTV", "LTV:CAC", "verdict"]
    rows = [[c["channel"], fmt(c["cac"]), fmt(c["payback_months"]), fmt(c["ltv"]),
             fmt(c["ltv_to_cac"], "x"), c["verdict"]] for c in rep["channels"]]
    widths = [max(len(str(r[i])) for r in rows + [head]) for i in range(len(head))]
    print("  ".join(h.ljust(w) for h, w in zip(head, widths)))
    for r in rows:
        print("  ".join(str(v).ljust(w) for v, w in zip(r, widths)))
    print("\nAssumptions:")
    for a in rep["assumptions"]:
        print("  - " + a)
    print("\n" + rep["note"])


# ---------------------------------------------------------------- prioritize
def parse_weights(spec):
    if not spec:
        return dict(DEFAULT_WEIGHTS)
    weights = {}
    for part in spec.split(","):
        if not part.strip():
            continue
        if "=" not in part:
            raise CalcError(f"weights look like impact=2,evidence=1,cost=1,speed=1 — got '{part}'")
        k, v = part.split("=", 1)
        k = k.strip().lower()
        if k not in CRITERIA:
            raise CalcError(f"unknown weight '{k}'. Use: " + ", ".join(CRITERIA))
        try:
            w = Fraction(v.strip())
        except (ValueError, ZeroDivisionError):
            raise CalcError(f"weight for {k} must be a number, got '{v}'")
        if w < 0:
            raise CalcError(f"weight for {k} can't be negative")
        weights[k] = w
    for k in CRITERIA:
        weights.setdefault(k, Fraction(DEFAULT_WEIGHTS[k]))
    if sum(weights.values()) == 0:
        raise CalcError("at least one weight must be more than 0")
    return weights


def score_1_to_5(value, field, label):
    try:
        x = int(str(value).strip())
    except ValueError:
        raise CalcError(f"{label}: '{field}' must be a whole number 1-5, got '{value}'")
    if not 1 <= x <= 5:
        raise CalcError(f"{label}: '{field}' must be between 1 and 5, got {x}")
    return x


def wtxt(w):
    w = Fraction(w)
    return str(w.numerator) if w.denominator == 1 else f"{float(w):g}"


def rank_backlog(rows, weights):
    """Score = sum(weight_i x score_i) / sum(weights), on the same 1-5 scale.

    Ties (exactly equal scores, computed with fractions) break in this order:
    higher impact, then higher evidence, then higher speed, then cheaper (higher cost
    score), then the row that came first in the file.
    """
    total_w = sum(Fraction(w) for w in weights.values())
    items = []
    for i, r in enumerate(rows):
        label = f"row {i + 1}"
        idea = (r.get("idea") or "").strip()
        if not idea:
            raise CalcError(f"{label}: 'idea' is empty")
        s = {c: score_1_to_5(r.get(c, ""), c, f"{label} ({idea})") for c in CRITERIA}
        exact = sum(Fraction(weights[c]) * s[c] for c in CRITERIA) / total_w
        items.append({"row": i + 1, "idea": idea, **s, "_exact": exact,
                      "score": round(float(exact), 2),
                      "working": "(" + " + ".join(f"{wtxt(weights[c])}x{s[c]}" for c in CRITERIA) + f") / {wtxt(total_w)}",
                      "extra": {k: r.get(k, "") for k in ("audience", "hypothesis", "owner", "metric", "cost_note")}})
    items.sort(key=lambda it: (-it["_exact"], -it["impact"], -it["evidence"], -it["speed"], -it["cost"], it["row"]))
    for rank, it in enumerate(items, 1):
        it["rank"] = rank
    # Mark ties so the reader knows the tie-break decided the order.
    for a, b in zip(items, items[1:]):
        if a["_exact"] == b["_exact"]:
            a["tied"] = b["tied"] = True
    for it in items:
        it.setdefault("tied", False)
        del it["_exact"]
    return items


def card_draft(top):
    """Experiment card draft for Experiment Coach. Every CARD_FIELDS key is present.

    Values the backlog did not give are placeholders in [brackets] — never invented numbers.
    """
    x = top["extra"]
    idea = top["idea"]
    audience = x.get("audience") or "[who exactly: segment, country, language]"
    metric = x.get("metric") or "[one primary metric, e.g. paid orders per visitor]"
    return {
        "title": top["idea"],
        "audience": audience,
        "hypothesis": x.get("hypothesis") or
            f"We believe {audience} will [behaviour] if we try '{idea}', because [evidence: data row, quote ID or past test].",
        "owner": x.get("owner") or "[one named person]",
        "cost": x.get("cost_note") or f"[budget + hours cap] (cost score {top['cost']}/5, 5 = cheap)",
        "primary_metric": metric,
        "guardrail_metric": "[the metric that must not get worse, e.g. margin per order or refund rate]",
        "sample": "[n] — size it with experiment-coach: exp_calc.py ab / precision",
        "deadline": "[date the test stops, whatever the result]",
        "decision_threshold": {
            "pass": f"if {metric} >= [pass line from your economics] after [n] by [date] -> scale / next step",
            "fail": f"if {metric} < [fail line] -> stop and log it in failed-experiments/",
            "in_between": "[the ONE change], rerun once",
        },
        "next_step": "Hand this card to Experiment Coach `plan` to fill sample and lines BEFORE it runs.",
        "why_this_one": f"Rank 1 of the backlog: score {top['score']} = {top['working']} "
                        f"(impact {top['impact']}, evidence {top['evidence']}, cost {top['cost']}, speed {top['speed']}).",
    }


def prioritize_report(text, weights_spec=None, top_n=None):
    fieldnames, rows = read_csv_text(text)
    need_columns(fieldnames, BACKLOG_COLUMNS)
    weights = parse_weights(weights_spec)
    ranked = rank_backlog(rows, weights)
    card = card_draft(ranked[0])
    if top_n:
        ranked = ranked[:top_n]
    return {
        "weights": {k: wtxt(v) for k, v in weights.items()},
        "formula": "score = (" + " + ".join(f"{wtxt(weights[c])}x{c}" for c in CRITERIA) + f") / {wtxt(sum(weights.values()))}",
        "tie_break": "higher impact > higher evidence > higher speed > cheaper > earlier row",
        "scales": "1-5. cost: 5 = cheap. speed: 5 = fast learning. evidence: 5 = strong data behind the idea.",
        "ranked": [{k: v for k, v in it.items() if k != "extra"} for it in ranked],
        "experiment_card_draft": card,
    }


def print_prioritize(rep):
    print("Backlog ranking")
    print("Formula: " + rep["formula"])
    print("Tie-break: " + rep["tie_break"])
    print("Scales: " + rep["scales"])
    print()
    head = ["rank", "score", "impact", "evidence", "cost", "speed", "idea"]
    rows = [[str(r["rank"]) + ("=" if r["tied"] else ""), f"{r['score']:.2f}", r["impact"], r["evidence"],
             r["cost"], r["speed"], r["idea"]] for r in rep["ranked"]]
    widths = [max(len(str(r[i])) for r in rows + [head]) for i in range(len(head))]
    print("  ".join(h.ljust(w) for h, w in zip(head, widths)))
    for r in rows:
        print("  ".join(str(v).ljust(w) for v, w in zip(r, widths)))
    if any(r["tied"] for r in rep["ranked"]):
        print("(= tied score; order set by the tie-break)")
    print("\nExperiment card draft (fill the [brackets] with Experiment Coach before it runs):")
    for k, v in rep["experiment_card_draft"].items():
        if isinstance(v, dict):
            print(f"  {k}:")
            for kk, vv in v.items():
                print(f"    {kk}: {vv}")
        else:
            print(f"  {k}: {v}")


# ---------------------------------------------------------------- selftest
def selftest():
    # Hand-checked: spend 10,000 / 50 customers = CAC 200.
    # payback = (200 - 80) / 40 = 3.0 months. LTV = 80 + 40 x 6 = 320. LTV:CAC = 320 / 200 = 1.6.
    c = channel_economics({"channel": "meta", "spend": "10000", "new_customers": "50",
                           "first_order_margin": "80", "monthly_margin_per_customer": "40",
                           "retention_months_assumed": "6"})
    assert (c["cac"], c["payback_months"], c["ltv"], c["ltv_to_cac"]) == (200, 3.0, 320, 1.6), c
    assert c["pays_back_within_assumed_life"] is True
    # First order covers CAC: spend 1,000 / 20 = 50 <= 60 -> payback 0.
    assert channel_economics({"spend": "1000", "new_customers": "20", "first_order_margin": "60",
                              "monthly_margin_per_customer": "0", "retention_months_assumed": "0"})["payback_months"] == 0
    # No repeat margin and CAC above first margin -> never pays back (None, not Infinity).
    n = channel_economics({"spend": "500", "new_customers": "5", "first_order_margin": "30",
                           "monthly_margin_per_customer": "0", "retention_months_assumed": "3"})
    assert n["payback_months"] is None and "never" in n["verdict"]
    for bad in ({"new_customers": "0"}, {"spend": "-1"}, {"spend": "abc"}):
        row = {"spend": "100", "new_customers": "2", "first_order_margin": "1",
               "monthly_margin_per_customer": "1", "retention_months_assumed": "1", **bad}
        try:
            channel_economics(row)
            raise AssertionError(f"should reject {bad}")
        except CalcError:
            pass
    # Prioritize: weights 2,1,1,1 (sum 5).
    # A: (2x5 + 1x2 + 1x2 + 1x2)/5 = 16/5 = 3.2   B: (2x3 + 4 + 4 + 4)/5 = 18/5 = 3.6
    # C: (2x4 + 3 + 3 + 2)/5 = 16/5 = 3.2 -> A vs C tie: impact 5 > 4, so A before C.
    text = "# DEMO DATA\nidea,impact,evidence,cost,speed\nA,5,2,2,2\nB,3,4,4,4\nC,4,3,3,2\n"
    rep = prioritize_report(text, "impact=2,evidence=1,cost=1,speed=1")
    assert [r["idea"] for r in rep["ranked"]] == ["B", "A", "C"], rep["ranked"]
    assert rep["ranked"][1]["tied"] and rep["ranked"][2]["tied"]
    assert set(CARD_FIELDS) == set(rep["experiment_card_draft"])
    for bad in ("idea,impact,evidence,cost,speed\nX,6,1,1,1\n", "idea,impact,evidence,cost\nX,1,1,1\n"):
        try:
            prioritize_report(bad)
            raise AssertionError("should reject bad backlog")
        except CalcError:
            pass
    print("selftest: channels and prioritize checks passed")
    return 0


# ---------------------------------------------------------------- CLI
def read_input(path):
    if path == "-":
        return sys.stdin.read()
    try:
        with open(path, encoding="utf-8-sig") as fh:
            return fh.read()
    except OSError as e:
        raise CalcError(f"can't read '{path}': {e.strerror}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("channels", help="CAC, payback and LTV:CAC per channel")
    c.add_argument("csv", help="CSV file path, or - for stdin")
    c.add_argument("--json", action="store_true")
    r = sub.add_parser("prioritize", help="rank a backlog and draft the top experiment card")
    r.add_argument("csv", help="CSV file path, or - for stdin")
    r.add_argument("--weights", help="e.g. impact=2,evidence=1,cost=1,speed=1 (default)")
    r.add_argument("--top", type=int, help="show only the top N rows")
    r.add_argument("--json", action="store_true")
    sub.add_parser("selftest", help="run built-in checks")
    a = p.parse_args(argv)
    if a.cmd == "selftest":
        return selftest()
    try:
        text = read_input(a.csv)
        rep = channels_report(text) if a.cmd == "channels" else prioritize_report(text, a.weights, a.top)
    except CalcError as e:
        if a.json:
            print(json.dumps({"error": str(e)}, ensure_ascii=False))
        else:
            print(f"error: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    elif a.cmd == "channels":
        print_channels(rep)
    else:
        print_prioritize(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
