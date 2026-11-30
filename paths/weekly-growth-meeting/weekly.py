#!/usr/bin/env python3
"""Weekly growth meeting «اجتماع الجروث الأسبوعي» — one-page Markdown + carry-over JSON.
Python 3 standard library only.

Reads a data folder:
  goal.md              `- key: value` lines: metric, target, deadline, owner, why
                       (optional from week 2 on: the goal is also kept in the carry-over)
  week-metrics.csv     metric,this_week,last_week,unit,better(up|down),owner
                       (last_week may be blank: it is filled from the carry-over)
  experiment-log.csv   the Experiment Log as CSV (see README for the columns)
  decisions.csv        optional: id,decision,owner,due,status(open|done|dropped),note

Writes:
  a one-page Markdown: what changed, what we learned (finished experiments vs their
  pre-written rule), decisions, the next experiment (owner + due date), carried over
  a carry-over JSON that next week's run reads with --carry-in

Usage:
  python3 weekly.py run --data data --week 1 --week-ending 2026-11-22 \\
      --out outputs/week-1.md --carry-out outputs/carry-over-week-1.json
  python3 weekly.py run --data data/week-2 --carry-in outputs/carry-over-week-1.json \\
      --out outputs/week-2.md --carry-out outputs/carry-over-week-2.json
  python3 weekly.py selftest

Rules: lines starting with "#" in a CSV are comments. Percentages may be written
0.82 or 82%. A metric move is flagged when it changes by at least --flag-pct (default
10%) — a meeting setting you choose, not a benchmark.
"""
import argparse
import csv
import datetime as dt
import json
import math
import os
import re
import sys
import tempfile

SCHEMA = "gmos-weekly-carry-over/1"
SECTIONS = [
    "## 1 · What changed · إيه اللي اتغير",
    "## 2 · What we learned · اتعلمنا إيه",
    "## 3 · Decisions · القرارات",
    "## 4 · Next experiment · التجربة الجاية",
    "## 5 · Carried over · من الأسبوع اللي فات",
]


# ── reading ────────────────────────────────────────────────────────────────

def read_csv(path, required=()):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        lines = [ln for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
    reader = csv.DictReader(lines)
    cols = [c.strip() for c in (reader.fieldnames or [])]
    missing = [c for c in required if c not in cols]
    if missing:
        raise ValueError(f"{path}: missing column(s) {', '.join(missing)}")
    return [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in reader]


def num(text):
    """'0.82' → 0.82, '82%' → 0.82, '1,040' → 1040, '' → None.

    >>> num("82%"), num("1,040"), num(""), num("402")
    (0.82, 1040.0, None, 402.0)
    """
    t = (text or "").strip().replace(",", "")
    if not t:
        return None
    if t.endswith("%"):
        return float(t[:-1]) / 100
    return float(t)


def _text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def read_goal(path):
    goal = {}
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            m = re.match(r"\s*-\s*([a-z_]+)\s*:\s*(.+?)\s*$", ln)
            if m:
                goal[m.group(1)] = m.group(2)
    return goal or None


RULE = re.compile(r"^\s*(>=|<=|>|<|=)\s*(-?[\d.,]+%?)\s*$")


def check(rule, value):
    """Does value meet a rule like '>= 0.82'?

    >>> check(">= 0.82", 0.835), check("< 395", 402), check("<= 0", 0)
    (True, False, True)
    """
    m = RULE.match(rule or "")
    if not m:
        raise ValueError(f"rule '{rule}' must be an operator and a number, e.g. '>= 0.82'")
    op, line = m.group(1), num(m.group(2))
    return {">=": value >= line, "<=": value <= line, ">": value > line, "<": value < line, "=": value == line}[op]


# ── analysis ───────────────────────────────────────────────────────────────

def readout(e):
    """Verdict of a finished experiment against its pre-written rule."""
    need, got, res = num(e.get("sample_needed")), num(e.get("sample_reached")), num(e.get("result"))
    if res is None:
        return {"verdict": "no result", "action": "Fill in the result before reading it out"}
    if need is not None and (got or 0) < need:
        return {"verdict": "not ready", "action": f"Sample {got or 0:g} of {need:g}: exploratory only — don't act as if it passed or failed"}
    if check(e["pass_if"], res):
        return {"verdict": "pass", "action": e.get("on_pass") or "[write the pass action]"}
    if check(e["fail_if"], res):
        return {"verdict": "fail", "action": e.get("on_fail") or "[write the fail action]"}
    change = e.get("in_between_change") or "[name the one change]"
    return {"verdict": "in between", "action": f"Rerun once with one change: {change}"}


def fmt(v, unit=""):
    if v is None:
        return "—"
    if "share" in unit or (0 < abs(v) < 1 and unit == ""):
        return f"{v * 100:.1f}%"
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"


def build(data_dir, week=None, week_ending=None, carry=None, flag_pct=0.10):
    carry = carry or {}
    if carry and carry.get("schema") != SCHEMA:
        raise ValueError(f"carry-over file is not {SCHEMA}")
    week = week or (carry.get("week", 0) + 1)
    if week_ending is None:
        if not carry.get("week_ending"):
            raise ValueError("give --week-ending (YYYY-MM-DD) on the first run")
        week_ending = dt.date.fromisoformat(carry["week_ending"]) + dt.timedelta(days=7)
    goal = read_goal(os.path.join(data_dir, "goal.md")) or carry.get("goal")
    notes = []
    if goal is None:
        notes.append("No goal.md and no goal in the carry-over: the page has no goal line. Add data/goal.md.")

    # 1 · metrics
    metrics = read_csv(os.path.join(data_dir, "week-metrics.csv"), ["metric", "this_week", "last_week"])
    prev_numbers = carry.get("numbers", {})
    changes = []
    for m in metrics:
        this, last = num(m["this_week"]), num(m["last_week"])
        source = "csv"
        if last is None and m["metric"] in prev_numbers:
            last, source = prev_numbers[m["metric"]], "carry-over"
        elif last is not None and m["metric"] in prev_numbers and abs(last - prev_numbers[m["metric"]]) > 1e-9:
            notes.append(f"`{m['metric']}`: last_week in the CSV ({fmt(last, m.get('unit', ''))}) differs from last "
                         f"week's carry-over ({fmt(prev_numbers[m['metric']], m.get('unit', ''))}). Check the definition.")
        delta = rel = None
        if this is not None and last is not None:
            delta = this - last
            rel = delta / last if last else None
        better = (m.get("better") or "up").lower()
        good = None if delta in (None, 0) else ((delta > 0) == (better == "up"))
        flagged = rel is not None and abs(rel) >= flag_pct
        changes.append({"metric": m["metric"], "this": this, "last": last, "unit": m.get("unit", ""),
                        "delta": delta, "rel": rel, "good": good, "flagged": flagged,
                        "owner": m.get("owner") or "[needs owner]", "last_source": source})

    # 2 · experiments
    log = read_csv(os.path.join(data_dir, "experiment-log.csv"),
                   ["id", "name", "owner", "status", "pass_if", "fail_if"])
    reviewed = set(carry.get("reviewed_experiments", []))
    learned, running, planned = [], [], []
    for e in log:
        st = e["status"].lower()
        if st in ("finished", "stopped") and e["id"] not in reviewed:
            r = readout(e) if st == "finished" else {"verdict": "stopped", "action": e.get("decision") or "[why it stopped]"}
            team = e.get("decision", "")
            mismatch = bool(team) and st == "finished" and r["verdict"] in ("pass", "fail") and \
                team.strip().lower() != r["action"].strip().lower()
            learned.append({**e, **r, "team_decision": team, "mismatch": mismatch})
        elif st == "running":
            running.append(e)
        elif st == "planned":
            planned.append(e)

    # 3 · decisions
    decisions, n = [], 0
    def add(text, owner, due, source):
        nonlocal n
        n += 1
        decisions.append({"id": f"D-{week}-{n}", "text": text, "owner": owner or "[needs owner]",
                          "due": due, "source": source, "status": "open", "from_week": week})
    due = (week_ending + dt.timedelta(days=7)).isoformat()
    for e in learned:
        if e["verdict"] in ("pass", "fail", "in between"):
            add(f"{e['id']} {e['verdict']}: {e['action']}", e["owner"], due, f"{e['id']} rule")
        if e["mismatch"]:
            add(f"{e['id']}: the team decision «{e['team_decision']}» differs from the pre-written rule «{e['action']}». "
                "Confirm or write down why", e["owner"], due, f"{e['id']} rule check")
    for c in changes:
        if c["flagged"] and c["good"] is False:
            add(f"Find the cause of `{c['metric']}` {c['rel'] * 100:+.1f}% (worse) and report next week",
                c["owner"], due, "metric move")

    manual = []
    closed = {}
    dpath = os.path.join(data_dir, "decisions.csv")
    if os.path.exists(dpath):
        for d in read_csv(dpath, ["id", "status"]):
            closed[d["id"]] = d
            if d["id"] not in {x["id"] for x in carry.get("open_decisions", [])} and d.get("decision"):
                manual.append({"id": d["id"], "text": d["decision"], "owner": d.get("owner") or "[needs owner]",
                               "due": d.get("due") or due, "source": "meeting", "status": d["status"] or "open",
                               "from_week": week})
    decisions += manual

    still_open, closed_last = [], []
    for d in carry.get("open_decisions", []):
        upd = closed.get(d["id"])
        if upd and upd.get("status", "open").lower() in ("done", "dropped"):
            closed_last.append({**d, "status": upd["status"].lower(), "note": upd.get("note", "")})
        else:
            overdue = d.get("due") and dt.date.fromisoformat(d["due"]) < week_ending
            still_open.append({**d, "overdue": bool(overdue)})

    # 4 · next experiment
    running_ids = {e["id"] for e in running}
    nxt = None
    if planned:
        nxt = sorted(planned, key=lambda e: (num(e.get("priority")) or 9e9, e["id"]))[0]

    # carried experiments
    prev_running = carry.get("running_experiments", [])
    log_by_id = {e["id"]: e for e in log}
    carried_exps = []
    for e in prev_running:
        now = log_by_id.get(e["id"])
        status = now["status"].lower() if now else "missing from this week's log"
        carried_exps.append({"id": e["id"], "name": e["name"], "owner": e.get("owner"),
                             "then": e.get("sample_reached"), "now": now.get("sample_reached") if now else None,
                             "need": e.get("sample_needed"), "status": status})
    prev_next = carry.get("next_experiment")
    prev_next_state = None
    if prev_next:
        now = log_by_id.get(prev_next["id"])
        prev_next_state = now["status"].lower() if now else "missing from this week's log"

    return {
        "week": week, "week_ending": week_ending.isoformat(), "goal": goal, "changes": changes,
        "learned": learned, "running": running, "decisions": decisions, "next": nxt,
        "still_open": still_open, "closed_last": closed_last, "carried_exps": carried_exps,
        "prev_next": prev_next, "prev_next_state": prev_next_state, "first_run": not carry,
        "flag_pct": flag_pct, "notes": notes, "running_ids": running_ids,
        "demo": any("DEMO DATA" in _text(os.path.join(data_dir, f)) for f in ("week-metrics.csv", "experiment-log.csv")),
    }


# ── writing ────────────────────────────────────────────────────────────────

def goal_line(r):
    g = r["goal"]
    if not g:
        return "> Goal: [needs data] — add data/goal.md"
    line = f"> **Goal:** `{g.get('metric', '?')}` to {g.get('target', '?')} a week by {g.get('deadline', '?')} · owner {g.get('owner', '[needs owner]')}"
    cur = next((c for c in r["changes"] if c["metric"] == g.get("metric")), None)
    try:
        target = float(g["target"])
        weeks_left = max(1, math.ceil((dt.date.fromisoformat(g["deadline"]) - dt.date.fromisoformat(r["week_ending"])).days / 7))
        if cur and cur["this"] is not None:
            gap = target - cur["this"]
            line += (f"\n> This week {fmt(cur['this'])} → gap {gap:,.0f} · {weeks_left} weeks left → "
                     f"needs about +{gap / weeks_left:,.1f} a week (gap ÷ weeks left)")
    except (KeyError, ValueError):
        pass
    return line


def render(r):
    out = [f"# Weekly growth meeting · اجتماع الجروث الأسبوعي — week {r['week']} (ending {r['week_ending']})", "",
           goal_line(r), ""]
    if r.get("demo"):
        out[2:2] = ["> DEMO DATA — fictional, for learning.", ""]

    out += [SECTIONS[0], "",
            f"Flag = moved ≥ {r['flag_pct'] * 100:.0f}% week on week (meeting setting). ✅ better · 🔻 worse.", "",
            "| Metric | Last week | This week | Change | Owner |", "|---|---|---|---|---|"]
    for c in r["changes"]:
        ch = "—"
        if c["delta"] is not None:
            mark = "" if c["good"] is None else (" ✅" if c["good"] else " 🔻")
            rel = f" ({c['rel'] * 100:+.1f}%)" if c["rel"] is not None else ""
            if "share" in c["unit"]:
                size = f"{abs(c['delta']) * 100:.1f} pts"
            else:
                size = fmt(abs(c["delta"]), c["unit"])
            ch = f"{'+' if c['delta'] >= 0 else '−'}{size}{rel}{mark}{' **flag**' if c['flagged'] else ''}"
        src = " ¹" if c["last_source"] == "carry-over" else ""
        out.append(f"| {c['metric']} ({c['unit']}) | {fmt(c['last'], c['unit'])}{src} | {fmt(c['this'], c['unit'])} | {ch} | {c['owner']} |")
    if any(c["last_source"] == "carry-over" for c in r["changes"]):
        out.append("\n¹ Last week's number read from the carry-over file.")
    flagged = [c for c in r["changes"] if c["flagged"]]
    out.append("")
    out.append("Biggest moves: " + ("; ".join(f"`{c['metric']}` {c['rel'] * 100:+.1f}%" for c in flagged) if flagged
                                   else f"none above {r['flag_pct'] * 100:.0f}% this week") +
               ". A move is a correlation in time, not a cause: name the test before acting on a story.")
    out.append("")

    out += [SECTIONS[1], ""]
    if r["learned"]:
        out += ["| Exp | Rule written before | Result | Verdict | Learning |", "|---|---|---|---|---|"]
        for e in r["learned"]:
            rule = f"pass {e['pass_if']} · fail {e['fail_if']}"
            res = f"{e.get('result') or '—'} on {e.get('sample_reached') or '?'}/{e.get('sample_needed') or '?'}"
            v = e["verdict"] + (" ⚠ team decision differs" if e["mismatch"] else "")
            out.append(f"| {e['id']} {e['name']} | {rule} | {res} | **{v}** → {e['action']} | {e.get('learning') or '[write one sentence]'} |")
    else:
        out.append("No experiment finished this week. Nothing to read out — the running ones are in section 5.")
    out.append("")

    out += [SECTIONS[2], ""]
    if r["decisions"]:
        out += ["| ID | Decision | Owner | Due | From |", "|---|---|---|---|---|"]
        for d in r["decisions"]:
            out.append(f"| {d['id']} | {d['text']} | {d['owner']} | {d['due']} | {d['source']} |")
    else:
        out.append("No new decision this week: no experiment finished and no metric got worse past the flag. Say so in the meeting and move on.")
    out.append("")

    out += [SECTIONS[3], ""]
    n = r["next"]
    if n:
        out += [f"**{n['id']} · {n['name']}** — owner **{n.get('owner') or '[needs owner]'}**, due **{n.get('deadline') or '[needs date]'}**", "",
                f"- Hypothesis: {n.get('hypothesis') or '[needs hypothesis]'}",
                f"- Primary metric: {n.get('primary_metric') or '[needs metric]'} · guardrail: {n.get('guardrail_metric') or '[needs guardrail]'}",
                f"- Rule: pass {n['pass_if']} → {n.get('on_pass') or '?'} · fail {n['fail_if']} → {n.get('on_fail') or '?'} · in between → {n.get('in_between_change') or '?'}",
                f"- Sample: {n.get('sample_needed') or '[size it with experiment-coach]'}"]
    else:
        out.append("The backlog has no planned experiment. Before the meeting ends, pick one with the growth-strategy skill "
                   "and write its rule with experiment-coach. Owner: the growth lead · due: next meeting.")
    if r["running"]:
        out.append("")
        out.append("Running now: " + "; ".join(f"{e['id']} ({e.get('sample_reached') or 0}/{e.get('sample_needed') or '?'}, ends {e.get('deadline') or '?'}, {e['owner']})"
                                              for e in r["running"]))
    out.append("")

    out += [SECTIONS[4], ""]
    if r["first_run"]:
        out.append(f"First run — no carry-over file read. Next week's run reads `carry-over-week-{r['week']}.json`: "
                   f"{len(r['decisions'])} open decisions, {len(r['running'])} running experiments, this week's numbers.")
    else:
        if r["still_open"]:
            out.append("**Still open:**")
            for d in r["still_open"]:
                od = " — **overdue**" if d.get("overdue") else ""
                out.append(f"- {d['id']} {d['text']} · {d['owner']} · due {d['due']}{od}")
            out.append("")
        if r["closed_last"]:
            out.append("**Closed since last week:** " + "; ".join(
                f"{d['id']} {d['status']}{(' (' + d['note'] + ')') if d.get('note') else ''}" for d in r["closed_last"]))
            out.append("")
        if r["carried_exps"]:
            out.append("**Experiments running last week:** " + "; ".join(
                f"{e['id']} {e['then'] or 0}→{e['now'] or 0}/{e['need'] or '?'} ({e['status']})" for e in r["carried_exps"]))
            out.append("")
        if r["prev_next"]:
            pn = r["prev_next"]
            state = r["prev_next_state"]
            started = "started ✅" if state in ("running", "finished", "stopped") else f"**not started** ({state})"
            out.append(f"**Last week's next experiment:** {pn['id']} {pn['name']} ({pn.get('owner')}) — {started}")
        if not (r["still_open"] or r["closed_last"] or r["carried_exps"] or r["prev_next"]):
            out.append("The carry-over file was empty: nothing was open last week.")
    if r["notes"]:
        out += ["", "**Data notes:** " + " ".join(r["notes"])]
    out.append("")
    return "\n".join(out)


def carry_over(r):
    open_d = [{k: d[k] for k in ("id", "text", "owner", "due", "source", "from_week")}
              for d in r["still_open"]] + \
             [{k: d[k] for k in ("id", "text", "owner", "due", "source", "from_week")}
              for d in r["decisions"] if d["status"] == "open"]
    running = [{"id": e["id"], "name": e["name"], "owner": e["owner"], "deadline": e.get("deadline"),
                "sample_needed": e.get("sample_needed"), "sample_reached": e.get("sample_reached")} for e in r["running"]]
    nxt = r["next"]
    owners = {}
    for d in open_d:
        owners.setdefault(d["owner"], []).append(d["id"])
    for e in running:
        owners.setdefault(e["owner"], []).append(e["id"])
    if nxt:
        owners.setdefault(nxt.get("owner") or "[needs owner]", []).append(nxt["id"])
    prev_reviewed = r.get("_reviewed_before", [])
    return {
        "schema": SCHEMA,
        "week": r["week"],
        "week_ending": r["week_ending"],
        "goal": r["goal"],
        "numbers": {c["metric"]: c["this"] for c in r["changes"] if c["this"] is not None},
        "open_decisions": open_d,
        "running_experiments": running,
        "next_experiment": ({"id": nxt["id"], "name": nxt["name"], "owner": nxt.get("owner"), "due": nxt.get("deadline")}
                            if nxt else None),
        "reviewed_experiments": sorted(set(prev_reviewed) | {e["id"] for e in r["learned"]}),
        "owners": owners,
    }


def run(data, out, carry_out, carry_in=None, week=None, week_ending=None, flag_pct=0.10):
    carry = None
    if carry_in:
        with open(carry_in, encoding="utf-8") as fh:
            carry = json.load(fh)
    r = build(data, week, week_ending, carry, flag_pct)
    r["_reviewed_before"] = (carry or {}).get("reviewed_experiments", [])
    page = render(r)
    co = carry_over(r)
    for path, text in ((out, page), (carry_out, json.dumps(co, indent=2, ensure_ascii=False) + "\n")):
        if path:
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
    return page, co


# ── CLI ────────────────────────────────────────────────────────────────────

def cmd_run(a):
    page, co = run(a.data, a.out, a.carry_out, a.carry_in, a.week,
                   dt.date.fromisoformat(a.week_ending) if a.week_ending else None, a.flag_pct)
    if a.json:
        print(json.dumps(co, indent=2, ensure_ascii=False))
    elif not a.out:
        print(page)
    else:
        print(f"wrote {a.out}" + (f" and {a.carry_out}" if a.carry_out else ""))


def cmd_selftest(_):
    import doctest
    failures, tests = doctest.testmod(verbose=False)
    here = os.path.dirname(os.path.abspath(__file__))
    with tempfile.TemporaryDirectory() as tmp:
        p1, c1 = run(os.path.join(here, "data"), None, os.path.join(tmp, "c1.json"), week=1,
                     week_ending=dt.date(2026, 11, 22))
        p2, _ = run(os.path.join(here, "data", "week-2"), None, None, carry_in=os.path.join(tmp, "c1.json"))
    for s in SECTIONS:
        assert s in p1 and s in p2, s
    open_ids = [d["id"] for d in c1["open_decisions"]]
    assert open_ids, "week 1 should leave open decisions"
    still = [i for i in open_ids if i not in ("D-1-1", "D-1-2")]
    assert all(i in p2 for i in still), "week 2 must show week 1's still-open decisions"
    print(f"selftest: {tests} doctests, {failures} failures; two-week demo run passed")
    sys.exit(1 if failures else 0)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("run", help="build the weekly page and the carry-over file")
    s.add_argument("--data", required=True, help="folder with goal.md, week-metrics.csv, experiment-log.csv")
    s.add_argument("--carry-in", help="last week's carry-over JSON")
    s.add_argument("--week", type=int, help="week number (default: last week's + 1)")
    s.add_argument("--week-ending", help="YYYY-MM-DD (default: last week's + 7 days)")
    s.add_argument("--out", help="Markdown file to write (default: print)")
    s.add_argument("--carry-out", help="carry-over JSON to write for next week")
    s.add_argument("--flag-pct", type=float, default=0.10, help="flag moves of at least this share (0.10 = 10%%)")
    s.add_argument("--json", action="store_true", help="print the carry-over JSON")
    s.set_defaults(fn=cmd_run)
    s = sub.add_parser("selftest", help="run built-in checks on the demo data")
    s.set_defaults(fn=cmd_selftest)
    a = p.parse_args(argv)
    try:
        a.fn(a)
    except (ValueError, FileNotFoundError, KeyError) as e:
        sys.exit(f"error: {e}")


if __name__ == "__main__":
    main()
