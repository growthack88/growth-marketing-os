#!/usr/bin/env python3
"""Lifecycle & Retention calculator — repeat purchase, activation and win-back maths.
Python 3 standard library only. Every command prints the formula it used, so a
chat-only assistant can show the same working by hand. Add --json for machine output.

  repeat      orders CSV (customer_id,order_date,value) → days from 1st to 2nd order
              (median, p25, p75, p90), repeat rate by monthly cohort, and win-back
              send windows derived from those percentiles (a starting hypothesis)
  activation  users CSV (user_id,signup_date,first_value_date,activated,retained_d30)
              → time-to-first-value, D30 retention activated vs not (CORRELATION),
              and the holdout size that would test cause
  winback     segment size, baseline return rate, expected lift, margin per order
              → expected incremental orders and profit vs a holdout
  selftest    run the built-in checks

Rules the script follows:
  * Percentiles use linear interpolation between ranks (same as Excel PERCENTILE.INC
    and numpy's default): position = (n − 1) × p.
  * Orders by the same customer on the same date count as ONE order (split carts).
  * Lines starting with "#" in a CSV are comments (used for the DEMO DATA header).
  * Rates accept 0.07 or 7 (anything > 1 is read as a percent).

Examples:
  python3 retention.py repeat --orders ../examples/store/orders.csv
  python3 retention.py repeat --orders orders.csv --window 60 --json
  python3 retention.py activation --users ../examples/subscription/users.csv --mde 5 --weekly-signups 120
  python3 retention.py winback --segment 4000 --baseline-return 0.03 --expected-lift 30 \\
      --margin-per-order 120 --holdout-share 0.2 --cost-per-contact 0.5 --discount-per-order 20
"""
import argparse
import csv
import datetime as dt
import json
import math
import sys
from statistics import NormalDist

Z = NormalDist()


# ── small helpers ───────────────────────────────────────────────────────────

def rate(x):
    x = float(x)
    if x < 0:
        raise argparse.ArgumentTypeError("rates can't be negative")
    return x / 100 if x > 1 else x


def pct(x, digits=1):
    return "n/a" if x is None else f"{x * 100:.{digits}f}%"


def percentile(values, p):
    """Linear-interpolation percentile (PERCENTILE.INC). p in [0, 1].

    >>> percentile([10, 20, 30, 40, 50], 0.5)
    30.0
    >>> percentile([10, 20, 30, 40, 50], 0.9)
    46.0
    >>> percentile([7], 0.75)
    7.0
    """
    if not values:
        return None
    s = sorted(values)
    pos = (len(s) - 1) * p
    lo = math.floor(pos)
    hi = math.ceil(pos)
    return float(s[lo] + (s[hi] - s[lo]) * (pos - lo))


def parse_date(text, field, row_no):
    text = (text or "").strip()
    if not text:
        return None
    try:
        return dt.date.fromisoformat(text[:10])
    except ValueError:
        raise ValueError(f"row {row_no}: {field} '{text}' is not a date (use YYYY-MM-DD)")


def read_csv(path, required):
    """Read a CSV, skipping '#' comment lines and blank lines; check required columns."""
    with open(path, newline="", encoding="utf-8-sig") as fh:
        lines = [ln for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
    reader = csv.DictReader(lines)
    cols = [c.strip() for c in (reader.fieldnames or [])]
    missing = [c for c in required if c not in cols]
    if missing:
        raise ValueError(f"{path}: missing column(s) {', '.join(missing)} (found: {', '.join(cols) or 'none'})")
    rows = []
    for i, r in enumerate(reader, start=2):
        rows.append(({(k or "").strip(): (v or "").strip() for k, v in r.items()}, i))
    if not rows:
        raise ValueError(f"{path}: no data rows")
    return rows


def flag01(text, field, row_no, allow_blank=False):
    t = (text or "").strip().lower()
    if t in ("1", "yes", "true", "y"):
        return 1
    if t in ("0", "no", "false", "n"):
        return 0
    if allow_blank and t == "":
        return None
    raise ValueError(f"row {row_no}: {field} must be 0 or 1 (got '{text}')")


def n_per_arm(p1, p2, alpha=0.05, power=0.80):
    """Per-arm sample for a two-proportion test (two-sided).

    n = (z₁₋α/₂·√(2·p̄(1−p̄)) + z₁₋β·√(p1(1−p1)+p2(1−p2)))² ÷ (p2−p1)²

    >>> n_per_arm(0.05, 0.06)
    8158
    """
    if p1 == p2:
        raise ValueError("the two rates are equal: no effect to detect")
    if not (0 < p1 < 1 and 0 < p2 < 1):
        raise ValueError("rates must be between 0 and 1 (exclusive)")
    za = Z.inv_cdf(1 - alpha / 2)
    zb = Z.inv_cdf(power)
    pbar = (p1 + p2) / 2
    num = (za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(num / (p2 - p1) ** 2)


def total_for_share(n_equal, share):
    """Total sample when the holdout gets `share` instead of half.

    Equal arms of n give variance ∝ 2/n. Arms of h·N and (1−h)·N give 1/(hN) + 1/((1−h)N).
    Setting them equal: N = n × (1/h + 1/(1−h)) ÷ 2.

    >>> total_for_share(1000, 0.5)
    2000
    >>> total_for_share(1000, 0.2)
    3125
    """
    if not 0 < share < 1:
        raise ValueError("holdout share must be between 0 and 1")
    return math.ceil(n_equal * (1 / share + 1 / (1 - share)) / 2)


# ── repeat purchase ─────────────────────────────────────────────────────────

def load_orders(path):
    rows = read_csv(path, ["customer_id", "order_date", "value"])
    orders = {}
    for r, i in rows:
        cid = r["customer_id"]
        if not cid:
            raise ValueError(f"row {i}: empty customer_id")
        d = parse_date(r["order_date"], "order_date", i)
        if d is None:
            raise ValueError(f"row {i}: empty order_date")
        try:
            v = float(r["value"] or 0)
        except ValueError:
            raise ValueError(f"row {i}: value '{r['value']}' is not a number")
        if v < 0:
            raise ValueError(f"row {i}: negative value (refunds belong in a separate file)")
        orders.setdefault(cid, {}).setdefault(d, 0.0)
        orders[cid][d] += v
    return orders


def repeat_analysis(orders, as_of=None, window=None):
    """orders: {customer_id: {date: value}} (same-day orders already merged)."""
    all_dates = [d for o in orders.values() for d in o]
    as_of = as_of or max(all_dates)
    gaps, customers = [], []
    for cid, o in orders.items():
        ds = sorted(o)
        first = ds[0]
        second = ds[1] if len(ds) > 1 else None
        gap = (second - first).days if second else None
        if gap is not None:
            gaps.append(gap)
        customers.append({"id": cid, "first": first, "gap": gap, "n_orders": len(ds),
                          "age": (as_of - first).days, "value": sum(o.values())})

    pcts = {k: percentile(gaps, p) for k, p in (("p25", .25), ("median", .5), ("p75", .75), ("p90", .9))}
    if window is None:
        window = int(math.ceil(pcts["p90"])) if gaps else 90

    cohorts = {}
    for c in customers:
        key = c["first"].strftime("%Y-%m")
        co = cohorts.setdefault(key, {"cohort": key, "customers": 0, "repeaters": 0,
                                      "eligible": 0, "repeat_in_window": 0, "min_age_days": None})
        co["customers"] += 1
        co["repeaters"] += 1 if c["gap"] is not None else 0
        co["min_age_days"] = c["age"] if co["min_age_days"] is None else min(co["min_age_days"], c["age"])
        if c["age"] >= window:
            co["eligible"] += 1
            if c["gap"] is not None and c["gap"] <= window:
                co["repeat_in_window"] += 1
    cohort_rows = []
    for key in sorted(cohorts):
        co = cohorts[key]
        co["repeat_rate"] = co["repeaters"] / co["customers"]
        co["repeat_rate_in_window"] = co["repeat_in_window"] / co["eligible"] if co["eligible"] else None
        co["too_young"] = co["eligible"] < co["customers"]
        cohort_rows.append(co)

    total = len(customers)
    repeaters = len(gaps)

    windows, segments = [], {}
    if gaps:
        p50, p75, p90 = pcts["median"], pcts["p75"], pcts["p90"]
        windows = [
            {"name": "nudge", "day": round(p50), "rule": "median gap: half of repeat buyers have bought again by now"},
            {"name": "win-back", "day": round(p75), "rule": "p75 gap: three in four repeat buyers have bought again"},
            {"name": "last call", "day": round(p90), "rule": "p90 gap: after this a second order is rare in your data"},
        ]
        one_timers = [c for c in customers if c["gap"] is None]
        segments = {
            "not_due_yet (age < median)": sum(1 for c in one_timers if c["age"] < p50),
            "nudge window (median ≤ age < p75)": sum(1 for c in one_timers if p50 <= c["age"] < p75),
            "win-back window (p75 ≤ age < p90)": sum(1 for c in one_timers if p75 <= c["age"] < p90),
            "lapsed (age ≥ p90)": sum(1 for c in one_timers if c["age"] >= p90),
        }
    baseline = None
    if gaps:
        # Data-based baseline for `winback`: of the customers still without a 2nd order on the
        # win-back day (p75) and old enough to watch 30 more days, the share who came back in those 30 days.
        day = round(pcts["p75"])
        watch = [c for c in customers if c["age"] >= day + 30 and (c["gap"] is None or c["gap"] > day)]
        back = [c for c in watch if c["gap"] is not None and c["gap"] <= day + 30]
        baseline = {"from_day": day, "to_day": day + 30, "watched": len(watch), "returned": len(back),
                    "rate": len(back) / len(watch) if watch else None}
    return {
        "as_of": as_of.isoformat(),
        "customers": total,
        "baseline_return_after_winback_day": baseline,
        "repeat_customers": repeaters,
        "repeat_rate_all_time": repeaters / total if total else None,
        "gap_days": {k: (round(v, 1) if v is not None else None) for k, v in pcts.items()},
        "gap_n": repeaters,
        "window_days": window,
        "cohorts": cohort_rows,
        "send_windows": windows,
        "one_time_buyers_by_window": segments,
    }


def cmd_repeat(a):
    res = repeat_analysis(load_orders(a.orders), a.as_of, a.window)
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return
    g = res["gap_days"]
    print("REPEAT PURCHASE — days from 1st to 2nd order")
    print(f"  data up to {res['as_of']} · {res['customers']} customers · {res['repeat_customers']} bought twice or more")
    print(f"  all-time repeat rate = repeat customers ÷ customers = {res['repeat_customers']} ÷ {res['customers']} = {pct(res['repeat_rate_all_time'])}")
    if res["gap_n"] == 0:
        print("  No customer has a second order yet: no gap distribution. Collect more history or check customer IDs merge correctly.")
        return
    print(f"  gap (days), n = {res['gap_n']}:  p25 {g['p25']} · median {g['median']} · p75 {g['p75']} · p90 {g['p90']}")
    print("  percentile = linear interpolation, position = (n − 1) × p")
    if res["gap_n"] < 30:
        print(f"  ⚠ only {res['gap_n']} repeat buyers: treat the percentiles as rough (± several days).")
    print()
    print(f"REPEAT RATE BY FIRST-ORDER MONTH (window = {res['window_days']} days)")
    print("  cohort    customers  repeat(all)  eligible  repeat≤window")
    for c in res["cohorts"]:
        w = pct(c["repeat_rate_in_window"]) if c["repeat_rate_in_window"] is not None else "too young"
        print(f"  {c['cohort']}  {c['customers']:>9}  {pct(c['repeat_rate']):>11}  {c['eligible']:>8}  {w:>13}")
    print("  'repeat(all)' favours old cohorts (more time to come back). Compare cohorts on 'repeat≤window':")
    print("  only customers whose first order is at least the window old count as eligible.")
    print()
    print("SUGGESTED WIN-BACK SEND WINDOWS — a starting hypothesis, not a rule")
    for w in res["send_windows"]:
        print(f"  day {w['day']:>4} after first order · {w['name']:<9} · {w['rule']}")
    print("  Test it: send to a random share of the window and hold the rest out (see `winback`).")
    b = res["baseline_return_after_winback_day"]
    if b and b["watched"]:
        print(f"  baseline for `winback`: of {b['watched']} customers with no 2nd order by day {b['from_day']} (and watched 30 more days),")
        print(f"  {b['returned']} came back by day {b['to_day']} with no special send = {pct(b['rate'], 2)}"
              " (assumes no win-back sends ran in this history)")
    print()
    print("ONE-TIME BUYERS TODAY, BY WINDOW")
    for k, v in res["one_time_buyers_by_window"].items():
        print(f"  {k:<36} {v}")


# ── activation / time to first value ──────────────────────────────────────

def load_users(path):
    rows = read_csv(path, ["user_id", "signup_date", "activated", "retained_d30"])
    users = []
    for r, i in rows:
        s = parse_date(r["signup_date"], "signup_date", i)
        if s is None:
            raise ValueError(f"row {i}: empty signup_date")
        fv = parse_date(r.get("first_value_date", ""), "first_value_date", i)
        if fv is not None and fv < s:
            raise ValueError(f"row {i}: first_value_date is before signup_date")
        users.append({"id": r["user_id"], "signup": s, "first_value": fv,
                      "activated": flag01(r["activated"], "activated", i),
                      "retained": flag01(r["retained_d30"], "retained_d30", i, allow_blank=True)})
    return users


def activation_analysis(users, mde_points=None, activation_lift=None, holdout_share=0.5,
                        weekly_signups=None, alpha=0.05, power=0.80, as_of=None):
    dates = [u["signup"] for u in users] + [u["first_value"] for u in users if u["first_value"]]
    as_of = as_of or max(dates)
    ttv = [(u["first_value"] - u["signup"]).days for u in users if u["first_value"]]
    within = {}
    for d in (1, 3, 7, 14):
        elig = [u for u in users if (as_of - u["signup"]).days >= d]
        hit = [u for u in elig if u["first_value"] and (u["first_value"] - u["signup"]).days <= d]
        within[f"{d}d"] = {"eligible": len(elig), "reached": len(hit),
                           "share": len(hit) / len(elig) if elig else None}

    known = [u for u in users if u["retained"] is not None]
    act = [u for u in known if u["activated"] == 1]
    non = [u for u in known if u["activated"] == 0]
    r_act = sum(u["retained"] for u in act) / len(act) if act else None
    r_non = sum(u["retained"] for u in non) / len(non) if non else None
    overall = sum(u["retained"] for u in known) / len(known) if known else None
    gap = ci = None
    if r_act is not None and r_non is not None:
        gap = r_act - r_non
        se = math.sqrt(r_act * (1 - r_act) / len(act) + r_non * (1 - r_non) / len(non))
        z = Z.inv_cdf(0.975)
        ci = [gap - z * se, gap + z * se]

    holdout = {"baseline_d30": overall, "holdout_share": holdout_share, "alpha": alpha, "power": power, "rows": []}
    mdes = []
    if mde_points is not None:
        mdes = [("your MDE", mde_points)]
    else:
        mdes = [("illustrative", m) for m in (0.01, 0.02, 0.03, 0.05)]
    if activation_lift is not None and gap is not None and gap > 0:
        upper = activation_lift * gap
        holdout["upper_bound_lift"] = upper
        holdout["upper_bound_formula"] = (f"activation lift {activation_lift * 100:.1f} pts × observed gap "
                                          f"{gap * 100:.1f} pts = {upper * 100:.2f} pts (only if the whole gap were causal)")
        mdes.append(("upper bound", upper))
    if overall is not None and 0 < overall < 1:
        for label, m in mdes:
            p2 = overall + m
            if not 0 < p2 < 1:
                continue
            n = n_per_arm(overall, p2, alpha, power)
            total = total_for_share(n, holdout_share)
            row = {"label": label, "mde_points": m, "per_arm_equal": n, "total": total,
                   "holdout": math.ceil(total * holdout_share)}
            if weekly_signups:
                row["weeks"] = math.ceil(total / weekly_signups)
            holdout["rows"].append(row)
    return {
        "as_of": as_of.isoformat(),
        "users": len(users),
        "ttv": {"reached_value": len(ttv), "not_yet": len(users) - len(ttv),
                "median": percentile(ttv, .5), "p25": percentile(ttv, .25),
                "p75": percentile(ttv, .75), "p90": percentile(ttv, .9), "within": within},
        "retention": {"known": len(known), "unknown_too_young": len(users) - len(known),
                      "activated_n": len(act), "activated_d30": r_act,
                      "not_activated_n": len(non), "not_activated_d30": r_non,
                      "overall_d30": overall, "gap_points": gap, "gap_ci95": ci,
                      "label": "CORRELATION — activated users retaining better does not prove the activation event causes retention"},
        "holdout": holdout,
    }


def cmd_activation(a):
    res = activation_analysis(load_users(a.users), a.mde, a.activation_lift, a.holdout_share,
                              a.weekly_signups, a.alpha, a.power, a.as_of)
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return
    t, r, h = res["ttv"], res["retention"], res["holdout"]
    print("TIME TO FIRST VALUE (signup → first_value_date)")
    print(f"  data up to {res['as_of']} · {res['users']} users · {t['reached_value']} reached value · {t['not_yet']} not yet")
    if t["reached_value"]:
        print(f"  days: p25 {t['p25']} · median {t['median']} · p75 {t['p75']} · p90 {t['p90']}")
    for k, w in t["within"].items():
        if w["eligible"]:
            print(f"  reached value within {k:>3}: {w['reached']} ÷ {w['eligible']} users old enough = {pct(w['share'])}")
    print()
    print("D30 RETENTION — activated vs not")
    print(f"  {r['known']} users with a known D30 result ({r['unknown_too_young']} too young, excluded)")
    print(f"  activated:     {pct(r['activated_d30'])} of {r['activated_n']}")
    print(f"  not activated: {pct(r['not_activated_d30'])} of {r['not_activated_n']}")
    if r["gap_points"] is not None:
        lo, hi = r["gap_ci95"]
        print(f"  gap = {r['gap_points'] * 100:.1f} pts (95% CI {lo * 100:.1f} to {hi * 100:.1f} pts)")
    print(f"  ⚠ {r['label']}.")
    print("    Users who activate may simply be more motivated. Only a randomised test of an onboarding")
    print("    change that pushes people to the event, read by ASSIGNMENT (not by activated status), shows cause.")
    print()
    print("HOLDOUT SIZE TO TEST CAUSE")
    if h["baseline_d30"] is None:
        print("  needs retained_d30 values to size the test.")
        return
    print(f"  baseline = overall D30 retention {pct(h['baseline_d30'])}; holdout share {h['holdout_share']:g}; "
          f"α {h['alpha']:g}, power {h['power']:g}")
    print("  per arm (equal) n = (z₁₋α/₂·√(2p̄(1−p̄)) + z₁₋β·√(p1(1−p1)+p2(1−p2)))² ÷ (p2−p1)²")
    print("  total with holdout share h: N = n × (1/h + 1/(1−h)) ÷ 2")
    if "upper_bound_formula" in h:
        print(f"  upper-bound lift: {h['upper_bound_formula']}")
    for row in h["rows"]:
        wk = f" · ~{row['weeks']} weeks of sign-ups" if "weeks" in row else ""
        print(f"  {row['label']:<13} +{row['mde_points'] * 100:.2f} pts → n/arm {row['per_arm_equal']:,} · "
              f"total {row['total']:,} · holdout {row['holdout']:,}{wk}")
    if not any(r_["label"] == "your MDE" for r_ in h["rows"]):
        print("  The MDEs above are illustrative. Pick the smallest retention lift worth the work (--mde).")


# ── win-back economics ─────────────────────────────────────────────────────

def winback_model(segment, baseline_return, lift, margin, holdout_share=0.2,
                  cost_per_contact=0.0, discount_per_order=0.0, lift_is_points=False,
                  alpha=0.05, power=0.80):
    """Expected incremental orders and profit of a win-back send vs a holdout.

    >>> m = winback_model(1000, 0.05, 0.40, 100, holdout_share=0.2, cost_per_contact=1)
    >>> m["treated"], m["holdout"], round(m["incremental_orders"], 2), round(m["incremental_profit"], 2)
    (800, 200, 16.0, 800.0)
    """
    if segment <= 0:
        raise ValueError("segment size must be above zero")
    if not 0 < baseline_return < 1:
        raise ValueError("baseline return rate must be between 0 and 1")
    if not 0 < holdout_share < 1:
        raise ValueError("holdout share must be between 0 and 1 (e.g. 0.2)")
    if margin <= 0:
        raise ValueError("margin per order must be above zero")
    holdout = round(segment * holdout_share)
    treated = segment - holdout
    r_treated = baseline_return + lift if lift_is_points else baseline_return * (1 + lift)
    if r_treated >= 1:
        raise ValueError("baseline × lift reaches 100%: check the inputs")
    base_orders = treated * baseline_return
    with_orders = treated * r_treated
    inc_orders = with_orders - base_orders
    contact_cost = treated * cost_per_contact
    discount_cost = with_orders * discount_per_order  # every returner in the treated group uses the code
    inc_profit = inc_orders * margin - contact_cost - discount_cost
    # break-even lift: inc_orders·margin = contact_cost + discount_cost
    denom = baseline_return * (margin - discount_per_order)
    be_rel = ((cost_per_contact + discount_per_order * baseline_return) / denom) if denom > 0 else None
    forgone = holdout * (r_treated - baseline_return) * (margin - discount_per_order) - holdout * cost_per_contact
    detect = None
    try:
        n = n_per_arm(baseline_return, r_treated, alpha, power)
        need = total_for_share(n, holdout_share)
        min_share = None
        for s in range(5, 51):
            if total_for_share(n, s / 100) <= segment:
                min_share = s / 100
                break
        detect = {"per_arm_equal": n, "total_needed_at_this_share": need,
                  "detectable": need <= segment, "smallest_share_that_works": min_share}
    except ValueError:
        pass
    return {
        "segment": segment, "treated": treated, "holdout": holdout, "holdout_share": holdout_share,
        "baseline_return": baseline_return, "treated_return": r_treated,
        "lift": lift, "lift_type": "points" if lift_is_points else "relative",
        "baseline_orders_in_treated": base_orders, "expected_orders_in_treated": with_orders,
        "incremental_orders": inc_orders, "margin_per_order": margin,
        "contact_cost": contact_cost, "discount_cost": discount_cost,
        "incremental_profit": inc_profit,
        "break_even_relative_lift": be_rel,
        "holdout_opportunity_cost": max(forgone, 0.0),
        "detectability": detect,
        "label": "expected lift is an ASSUMPTION — the holdout measures the real one",
    }


def cmd_winback(a):
    m = winback_model(a.segment, a.baseline_return, a.expected_lift, a.margin_per_order, a.holdout_share,
                      a.cost_per_contact, a.discount_per_order, a.lift_points, a.alpha, a.power)
    if a.json:
        print(json.dumps(m, indent=2, ensure_ascii=False))
        return
    lift_txt = (f"+{m['lift'] * 100:.1f} pts" if m["lift_type"] == "points" else f"+{m['lift'] * 100:.1f}% relative")
    print("WIN-BACK — expected incremental orders and profit vs a holdout")
    print(f"  segment {m['segment']:,} → treated {m['treated']:,} · holdout {m['holdout']:,} (share {m['holdout_share']:g})")
    print(f"  return rate: baseline {pct(m['baseline_return'], 2)} → with send {pct(m['treated_return'], 2)} ({lift_txt}, {m['label']})")
    print(f"  orders the treated group places anyway = {m['treated']:,} × {pct(m['baseline_return'], 2)} = {m['baseline_orders_in_treated']:.1f}")
    print(f"  orders with the send                  = {m['treated']:,} × {pct(m['treated_return'], 2)} = {m['expected_orders_in_treated']:.1f}")
    print(f"  incremental orders = {m['expected_orders_in_treated']:.1f} − {m['baseline_orders_in_treated']:.1f} = {m['incremental_orders']:.1f}")
    print(f"  incremental profit = incremental orders × margin − contact cost − discount cost")
    print(f"                     = {m['incremental_orders']:.1f} × {m['margin_per_order']:g} − {m['contact_cost']:,.1f} − {m['discount_cost']:,.1f}"
          f" = {m['incremental_profit']:,.1f}")
    if m["discount_cost"]:
        print("  Note: the discount is paid on EVERY returning order in the treated group, including the ones")
        print("        that would have come back anyway. That is why the holdout matters.")
    if m["break_even_relative_lift"] is not None:
        print(f"  break-even relative lift = (cost/contact + discount × baseline) ÷ (baseline × (margin − discount))"
              f" = {m['break_even_relative_lift'] * 100:.1f}%")
    print(f"  holdout opportunity cost (if the assumed lift is real) ≈ {m['holdout_opportunity_cost']:,.1f}")
    d = m["detectability"]
    if d:
        print(f"  can the holdout detect this lift? need ~{d['total_needed_at_this_share']:,} people at this share "
              f"(per arm equal n {d['per_arm_equal']:,}); segment has {m['segment']:,} → {'YES' if d['detectable'] else 'NO'}")
        if not d["detectable"]:
            s = d["smallest_share_that_works"]
            print("    " + (f"a holdout share of {s:g} would work." if s else
                         "even a 50/50 split is too small: pool several weeks of the segment, or read it as directional."))


# ── selftest ───────────────────────────────────────────────────────────────

def cmd_selftest(_):
    import doctest
    failures, tests = doctest.testmod(verbose=False)
    # Hand-checked: gaps 10, 20, 30, 40, 50 → p25 20, median 30, p75 40, p90 46
    o = {"A": {dt.date(2026, 1, 1): 1, dt.date(2026, 1, 11): 1},
         "B": {dt.date(2026, 1, 1): 1, dt.date(2026, 1, 21): 1},
         "C": {dt.date(2026, 1, 1): 1, dt.date(2026, 1, 31): 1},
         "D": {dt.date(2026, 1, 1): 1, dt.date(2026, 2, 10): 1},
         "E": {dt.date(2026, 1, 1): 1, dt.date(2026, 2, 20): 1},
         "F": {dt.date(2026, 2, 1): 1}}
    r = repeat_analysis(o)
    assert r["gap_days"] == {"p25": 20.0, "median": 30.0, "p75": 40.0, "p90": 46.0}, r["gap_days"]
    assert r["repeat_customers"] == 5 and r["customers"] == 6
    m = winback_model(1000, 0.05, 0.40, 100, 0.2, 1.0)
    assert m["treated"] == 800 and abs(m["incremental_orders"] - 16) < 1e-9 and abs(m["incremental_profit"] - 800) < 1e-9
    print(f"selftest: {tests} doctests, {failures} failures; hand-checked cases passed")
    sys.exit(1 if failures else 0)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    as_of = lambda s: dt.date.fromisoformat(s)  # noqa: E731

    s = sub.add_parser("repeat", help="days from 1st to 2nd order, cohort repeat rate, send windows")
    s.add_argument("--orders", required=True, help="CSV with customer_id,order_date,value")
    s.add_argument("--window", type=int, help="days for the fair cohort repeat rate (default: p90 gap)")
    s.add_argument("--as-of", type=as_of, help="analysis date YYYY-MM-DD (default: last order date)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_repeat)

    s = sub.add_parser("activation", help="time to first value, retention activated vs not, holdout size")
    s.add_argument("--users", required=True, help="CSV with user_id,signup_date,first_value_date,activated,retained_d30")
    s.add_argument("--mde", type=rate, help="smallest D30 retention lift worth detecting, in points (e.g. 3 = +3 pts)")
    s.add_argument("--activation-lift", type=rate, help="points your onboarding change might add to the activation rate")
    s.add_argument("--holdout-share", type=rate, default=0.5)
    s.add_argument("--weekly-signups", type=float)
    s.add_argument("--alpha", type=float, default=0.05)
    s.add_argument("--power", type=float, default=0.80)
    s.add_argument("--as-of", type=as_of)
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_activation)

    s = sub.add_parser("winback", help="incremental orders and profit vs a holdout")
    s.add_argument("--segment", type=int, required=True, help="people in the win-back segment")
    s.add_argument("--baseline-return", type=rate, required=True, help="share who return in the window WITHOUT a send")
    s.add_argument("--expected-lift", type=rate, required=True, help="relative lift (30 = +30%%) or points with --lift-points")
    s.add_argument("--lift-points", action="store_true", help="read --expected-lift as percentage points")
    s.add_argument("--margin-per-order", type=float, required=True, help="contribution margin per order, after COGS and delivery")
    s.add_argument("--holdout-share", type=rate, default=0.2)
    s.add_argument("--cost-per-contact", type=float, default=0.0, help="cost per message sent (WhatsApp, SMS, email)")
    s.add_argument("--discount-per-order", type=float, default=0.0, help="discount given per returning order")
    s.add_argument("--alpha", type=float, default=0.05)
    s.add_argument("--power", type=float, default=0.80)
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_winback)

    s = sub.add_parser("selftest", help="run built-in checks")
    s.set_defaults(fn=cmd_selftest)

    a = p.parse_args(argv)
    try:
        a.fn(a)
    except (ValueError, FileNotFoundError) as e:
        sys.exit(f"error: {e}")


if __name__ == "__main__":
    main()
