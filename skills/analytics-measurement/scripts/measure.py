#!/usr/bin/env python3
"""Analytics & Measurement calculator — Python 3 standard library only.

Every command shows the formula or rule it used, so a chat-only assistant can
repeat the same working by hand. Add --json (before or after the command) for
machine-readable output. Lines in a CSV that start with "#" are skipped, so
demo files can carry a "DEMO DATA — fictional" header.

  purchases  QA a GA4-style purchase export: duplicate transaction_ids, missing
             ids, currency mismatches, timezone day-shift → exact inflated
             count and revenue
  reconcile  store orders vs analytics purchases (joined on order/transaction
             id) vs platform-reported totals, per day; explained vs
             unexplained gap
  decompose  two periods: sessions × CVR × AOV × delivery rate = delivered
             revenue; contributions that sum exactly to the change (LMDI,
             or sequential substitution with --method sequential)
  cohort     monthly cohort retention table from orders with a customer id
  weekly     one-page Markdown weekly report from a metrics CSV
  report     the full «sales dropped, why?» run: measurement QA first, then
             decomposition, channels and the first check → Markdown
  selftest   run the built-in hand-checked cases

Examples:
  python3 measure.py purchases --file ../examples/ga4_purchases.csv --currency EGP --tz +2
  python3 measure.py reconcile --store ../examples/store_orders.csv \\
      --analytics ../examples/ga4_purchases.csv --platform ../examples/platform_totals.csv
  python3 measure.py decompose --a "sessions=28000,orders=560,order_value=364000,delivered_value=273000" \\
      --b "sessions=28280,orders=540,order_value=340200,delivered_value=221130"
  python3 measure.py cohort --file ../examples/cohort_orders.csv
  python3 measure.py weekly --file ../examples/weekly_metrics.csv
  python3 measure.py --json selftest
"""
import argparse
import csv
import json
import math
import statistics
import sys
from collections import OrderedDict, defaultdict
from datetime import date, datetime, timedelta, timezone

MISSING_IDS = {"", "(not set)", "not set", "null", "none", "nan", "undefined", "-"}
DELIVERED = "delivered"
KNOWN_STATUSES = {"registered", "confirmed", "delivered", "returned", "cancelled", "canceled"}


# ── input helpers ───────────────────────────────────────────────────────────

def read_csv(path):
    """Read a CSV into a list of dicts with lower-case, stripped keys. Skips '#' lines."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        lines = [ln for ln in f if ln.strip() and not ln.lstrip().startswith("#")]
    rows = []
    for i, r in enumerate(csv.DictReader(lines), start=2):
        clean = {(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
        clean["_row"] = i
        rows.append(clean)
    return rows


def pick(row, *names, default=""):
    for n in names:
        if n in row and row[n] != "":
            return row[n]
    return default


def num(x, default=0.0):
    if x is None:
        return default
    s = str(x).replace(",", "").replace("EGP", "").replace("SAR", "").replace("$", "").strip()
    if s == "":
        return default
    try:
        return float(s)
    except ValueError:
        return default


def parse_date(s):
    s = (s or "").strip()
    if not s:
        return None
    if len(s) == 8 and s.isdigit():
        return date(int(s[:4]), int(s[4:6]), int(s[6:]))
    return datetime.fromisoformat(s[:10]).date()


def parse_ts(s):
    """GA4 event_timestamp (microseconds since epoch, UTC) or an ISO timestamp → aware UTC datetime."""
    s = (s or "").strip()
    if not s:
        return None
    if s.isdigit():
        n = int(s)
        if n > 10 ** 14:      # microseconds
            n = n / 1_000_000
        elif n > 10 ** 11:    # milliseconds
            n = n / 1000
        return datetime.fromtimestamp(n, tz=timezone.utc)
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def parse_tz(s):
    """'+2', '2', '-5', '+05:30', 'UTC+3' → hours as float."""
    s = str(s).upper().replace("UTC", "").replace("GMT", "").strip()
    if not s:
        return 0.0
    sign = -1 if s.startswith("-") else 1
    s = s.lstrip("+-")
    if ":" in s:
        h, m = s.split(":", 1)
        return sign * (int(h) + int(m) / 60)
    return sign * float(s)


def parse_period(s):
    """'2026-10-01:2026-10-14' → (date, date)."""
    a, b = s.split(":")
    return parse_date(a), parse_date(b)


def in_period(d, period):
    return d is not None and period[0] <= d <= period[1]


def pct(x, digits=1):
    return "n/a" if x is None else f"{x * 100:.{digits}f}%"


def pct_s(x, digits=1):
    return "n/a" if x is None else f"{x * 100:+.{digits}f}%"


def money(x, digits=0):
    return "n/a" if x is None else f"{x:,.{digits}f}"


def change(a, b):
    return None if not a else (b - a) / a


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


# ── purchases QA ────────────────────────────────────────────────────────────

def analytics_rows(rows):
    """Normalise GA4-style purchase rows: keep event_name == purchase when that column exists."""
    out = []
    for r in rows:
        if "event_name" in r and r["event_name"].lower() not in ("purchase", ""):
            continue
        tid = pick(r, "transaction_id", "ecommerce.transaction_id", "order_id", "id")
        out.append({
            "row": r["_row"],
            "id": None if tid.strip().lower() in MISSING_IDS else tid.strip(),
            "date": parse_date(pick(r, "event_date", "date")),
            "ts": pick(r, "event_timestamp", "timestamp", "event_time"),
            "value": num(pick(r, "value", "purchase_revenue", "revenue", "ecommerce.purchase_revenue")),
            "currency": pick(r, "currency", "ecommerce.currency").upper(),
        })
    return out


def purchases_qa(rows, currency=None, tz_hours=None):
    """Check a purchase export. Duplicates keep the first row per transaction_id;
    every later row with the same id is counted as inflation (count and value)."""
    ev = analytics_rows(rows)
    seen, dups, missing = {}, [], []
    for e in ev:
        if e["id"] is None:
            missing.append(e)
        elif e["id"] in seen:
            dups.append(e)
        else:
            seen[e["id"]] = e
    cur_mismatch = []
    if currency:
        cur_mismatch = [e for e in ev if e["currency"] and e["currency"] != currency.upper()]
    shifted = []
    if tz_hours is not None:
        off = timedelta(hours=tz_hours)
        for e in ev:
            ts = parse_ts(e["ts"])
            if ts is None or e["date"] is None:
                continue
            local = (ts + off).date()
            if local != e["date"]:
                shifted.append(dict(e, local_date=local))
    reported_n = len(ev)
    reported_v = sum(e["value"] for e in ev)
    infl_n = len(dups)
    infl_v = sum(e["value"] for e in dups)
    by_cur = defaultdict(lambda: [0, 0.0])
    for e in cur_mismatch:
        by_cur[e["currency"]][0] += 1
        by_cur[e["currency"]][1] += e["value"]
    return {
        "reported_purchases": reported_n,
        "reported_revenue": round(reported_v, 2),
        "duplicates": [{"transaction_id": e["id"], "row": e["row"], "date": str(e["date"]), "value": e["value"]} for e in dups],
        "inflated_count": infl_n,
        "inflated_revenue": round(infl_v, 2),
        "deduplicated_purchases": reported_n - infl_n,
        "deduplicated_revenue": round(reported_v - infl_v, 2),
        "inflation_share_of_revenue": round(infl_v / reported_v, 6) if reported_v else None,
        "missing_ids": [{"row": e["row"], "date": str(e["date"]), "value": e["value"]} for e in missing],
        "missing_id_count": len(missing),
        "missing_id_revenue": round(sum(e["value"] for e in missing), 2),
        "currency_expected": currency.upper() if currency else None,
        "currency_mismatch": [{"row": e["row"], "transaction_id": e["id"], "currency": e["currency"], "value": e["value"]} for e in cur_mismatch],
        "currency_mismatch_by_currency": {k: {"count": v[0], "value_in_that_currency": round(v[1], 2)} for k, v in by_cur.items()},
        "tz_offset_hours": tz_hours,
        "day_shifted": [{"row": e["row"], "transaction_id": e["id"], "export_date": str(e["date"]), "local_date": str(e["local_date"]), "value": e["value"]} for e in shifted],
        "day_shifted_count": len(shifted),
        "day_shifted_revenue": round(sum(e["value"] for e in shifted), 2),
        "rule": "duplicate = a later row whose transaction_id was already seen; inflated revenue = sum of those later rows' value",
    }


def print_purchases(r):
    print("Purchase export QA")
    print(f"  reported: {r['reported_purchases']} purchases, revenue {money(r['reported_revenue'], 2)}")
    print(f"  rule: {r['rule']}")
    if r["inflated_count"]:
        print(f"  DUPLICATES: {r['inflated_count']} extra row(s) → inflated count +{r['inflated_count']}, inflated revenue +{money(r['inflated_revenue'], 2)}"
              f" ({pct(r['inflation_share_of_revenue'], 2)} of reported revenue)")
        for d in r["duplicates"]:
            print(f"    - transaction_id {d['transaction_id']} (row {d['row']}, {d['date']}): {money(d['value'], 2)}")
    else:
        print("  duplicates: none")
    print(f"  after de-duplication: {r['deduplicated_purchases']} purchases, revenue {money(r['deduplicated_revenue'], 2)}")
    if r["missing_id_count"]:
        print(f"  MISSING IDS: {r['missing_id_count']} row(s), {money(r['missing_id_revenue'], 2)} — cannot be de-duplicated or joined to orders")
    if r["currency_expected"]:
        if r["currency_mismatch"]:
            for k, v in r["currency_mismatch_by_currency"].items():
                print(f"  CURRENCY: {v['count']} row(s) in {k} (value {money(v['value_in_that_currency'], 2)} {k}) summed as if {r['currency_expected']} — size it with your own FX rate")
        else:
            print(f"  currency: all rows in {r['currency_expected']}")
    if r["tz_offset_hours"] is not None:
        if r["day_shifted_count"]:
            print(f"  TIMEZONE: {r['day_shifted_count']} row(s), {money(r['day_shifted_revenue'], 2)}, fall on a different day in UTC{r['tz_offset_hours']:+g} than in the export")
            for d in r["day_shifted"]:
                print(f"    - {d['transaction_id']}: export {d['export_date']} → local {d['local_date']} ({money(d['value'], 2)})")
        else:
            print(f"  timezone: no day shift at UTC{r['tz_offset_hours']:+g}")


# ── reconcile ───────────────────────────────────────────────────────────────

def store_rows(rows, statuses=None):
    out = []
    for r in rows:
        st = pick(r, "status", "order_status").lower()
        if statuses and st not in statuses:
            continue
        out.append({
            "row": r["_row"],
            "id": pick(r, "order_id", "transaction_id", "id").strip() or None,
            "date": parse_date(pick(r, "date", "order_date", "created_at")),
            "value": num(pick(r, "value", "order_value", "total", "revenue")),
            "status": st,
            "channel": pick(r, "channel", "source", default="unknown").lower(),
            "customer": pick(r, "customer_id", "customer", "email_hash"),
        })
    return out


def reconcile(store, analytics, platform=None, statuses=None):
    """Join store orders and analytics purchases on order id = transaction_id.

    Identity (always exact):
      analytics_raw − store = duplicate_extra + only_in_analytics + no_id_rows
                              + value_diff_on_matched − only_in_store
    Located by id: duplicates, only-in-analytics, only-in-store, value differences.
    Unexplained: analytics rows with no id (cannot be joined). Platform totals carry
    no order ids, so the platform-vs-store gap is reported but never split.
    """
    s = store_rows(store, statuses)
    a = analytics_rows(analytics)
    s_by_id = OrderedDict()
    for o in s:
        if o["id"]:
            s_by_id.setdefault(o["id"], o)
    a_first, a_dups, a_noid = OrderedDict(), [], []
    for e in a:
        if e["id"] is None:
            a_noid.append(e)
        elif e["id"] in a_first:
            a_dups.append(e)
        else:
            a_first[e["id"]] = e
    matched = [i for i in a_first if i in s_by_id]
    only_a = [i for i in a_first if i not in s_by_id]
    only_s = [i for i in s_by_id if i not in a_first]
    s_total = sum(o["value"] for o in s)
    a_total = sum(e["value"] for e in a)
    dup_v = sum(e["value"] for e in a_dups)
    only_a_v = sum(a_first[i]["value"] for i in only_a)
    only_s_v = sum(s_by_id[i]["value"] for i in only_s)
    noid_v = sum(e["value"] for e in a_noid)
    diff_v = sum(a_first[i]["value"] - s_by_id[i]["value"] for i in matched)
    gap = a_total - s_total
    located = dup_v + only_a_v + diff_v - only_s_v
    unexplained = gap - located      # equals noid_v by construction (+ store rows without id)

    days = defaultdict(lambda: {"store_n": 0, "store_v": 0.0, "analytics_n": 0, "analytics_v": 0.0,
                                "platform_n": 0.0, "platform_v": 0.0, "matched_n": 0})
    for o in s:
        d = days[str(o["date"])]
        d["store_n"] += 1
        d["store_v"] += o["value"]
    for e in a:
        d = days[str(e["date"])]
        d["analytics_n"] += 1
        d["analytics_v"] += e["value"]
    for i in matched:
        days[str(s_by_id[i]["date"])]["matched_n"] += 1
    p_total_n = p_total_v = 0.0
    if platform:
        for r in platform:
            d = days[str(parse_date(pick(r, "date", "day")))]
            n = num(pick(r, "purchases", "platform_purchases", "conversions"))
            v = num(pick(r, "purchase_value", "platform_revenue", "conversion_value", "revenue"))
            d["platform_n"] += n
            d["platform_v"] += v
            p_total_n += n
            p_total_v += v
    per_day = [dict(date=k, **{kk: round(vv, 2) for kk, vv in v.items()}) for k, v in sorted(days.items())]
    return {
        "join_key": "store order_id = analytics transaction_id",
        "store_statuses_included": sorted(statuses) if statuses else "all",
        "store_orders": len(s), "store_value": round(s_total, 2),
        "analytics_rows": len(a), "analytics_value": round(a_total, 2),
        "matched": len(matched), "matched_value_store": round(sum(s_by_id[i]["value"] for i in matched), 2),
        "only_in_store": len(only_s), "only_in_store_value": round(only_s_v, 2), "only_in_store_ids": only_s,
        "only_in_analytics": len(only_a), "only_in_analytics_value": round(only_a_v, 2), "only_in_analytics_ids": only_a,
        "analytics_duplicates": len(a_dups), "analytics_duplicate_value": round(dup_v, 2),
        "analytics_no_id": len(a_noid), "analytics_no_id_value": round(noid_v, 2),
        "value_diff_on_matched": round(diff_v, 2),
        "value_diffs": [{"id": i, "store": s_by_id[i]["value"], "analytics": a_first[i]["value"],
                         "analytics_currency": a_first[i]["currency"] or None}
                        for i in matched if abs(a_first[i]["value"] - s_by_id[i]["value"]) > 0.005],
        "gap_analytics_minus_store": round(gap, 2),
        "gap_located_by_id": round(located, 2),
        "gap_unexplained": round(unexplained, 2),
        "match_rate_of_store": round(len(matched) / len(s_by_id), 4) if s_by_id else None,
        "platform_purchases": p_total_n if platform else None,
        "platform_value": round(p_total_v, 2) if platform else None,
        "gap_platform_minus_store": round(p_total_v - s_total, 2) if platform else None,
        "platform_gap_note": "platform totals have no order ids: this gap is attribution/definition difference and cannot be split with this data" if platform else None,
        "per_day": per_day,
    }


def print_reconcile(r):
    print("Reconcile — store vs analytics vs platform")
    print(f"  join key: {r['join_key']}; store statuses: {r['store_statuses_included']}")
    print(f"  store: {r['store_orders']} orders, {money(r['store_value'], 2)} | analytics: {r['analytics_rows']} rows, {money(r['analytics_value'], 2)}")
    print(f"  matched: {r['matched']} (match rate of store ids {pct(r['match_rate_of_store'])})")
    print(f"  only in store: {r['only_in_store']} ({money(r['only_in_store_value'], 2)}) {r['only_in_store_ids']}")
    print(f"  only in analytics: {r['only_in_analytics']} ({money(r['only_in_analytics_value'], 2)}) {r['only_in_analytics_ids']}")
    print(f"  analytics duplicates: {r['analytics_duplicates']} ({money(r['analytics_duplicate_value'], 2)}); rows with no id: {r['analytics_no_id']} ({money(r['analytics_no_id_value'], 2)})")
    for v in r["value_diffs"]:
        print(f"  value differs on {v['id']}: store {money(v['store'], 2)} vs analytics {money(v['analytics'], 2)}{' ' + v['analytics_currency'] if v['analytics_currency'] else ''}")
    print(f"  gap analytics − store = {money(r['gap_analytics_minus_store'], 2)}")
    print(f"    = duplicates {money(r['analytics_duplicate_value'], 2)} + only-in-analytics {money(r['only_in_analytics_value'], 2)}"
          f" + value diff on matched {money(r['value_diff_on_matched'], 2)} − only-in-store {money(r['only_in_store_value'], 2)}"
          f"  [located by id: {money(r['gap_located_by_id'], 2)}]")
    print(f"    + UNEXPLAINED (no join key) {money(r['gap_unexplained'], 2)}")
    if r["platform_value"] is not None:
        print(f"  platform: {money(r['platform_purchases'])} purchases, {money(r['platform_value'], 2)}; platform − store = {money(r['gap_platform_minus_store'], 2)}")
        print(f"    {r['platform_gap_note']}")
    print("  per day: date | store n/value | analytics n/value | platform n/value | matched")
    for d in r["per_day"]:
        print(f"    {d['date']} | {d['store_n']:g}/{money(d['store_v'], 2)} | {d['analytics_n']:g}/{money(d['analytics_v'], 2)}"
              f" | {d['platform_n']:g}/{money(d['platform_v'], 2)} | {d['matched_n']:g}")


# ── decompose ───────────────────────────────────────────────────────────────

FACTORS = ("sessions", "cvr", "aov", "delivery_rate")
FACTOR_LABEL = {"sessions": "Traffic (sessions)", "cvr": "Conversion (orders ÷ sessions)",
                "aov": "AOV (order value ÷ orders)", "delivery_rate": "Delivery rate (delivered value ÷ order value)"}


def factors_of(t):
    s, o, v, d = t["sessions"], t["orders"], t["order_value"], t["delivered_value"]
    return {
        "sessions": s,
        "cvr": o / s if s else 0.0,
        "aov": v / o if o else 0.0,
        "delivery_rate": d / v if v else 0.0,
        "delivered_value": d,
    }


def _logmean(x, y):
    if x == y:
        return x
    return (x - y) / (math.log(x) - math.log(y))


def decompose(a, b, method="lmdi"):
    """Delivered revenue = sessions × CVR × AOV × delivery rate (value-based, so the product is exact).

    LMDI-I: contribution_k = L(D_b, D_a) × ln(x_k,b ÷ x_k,a), L = log-mean. Sums exactly to D_b − D_a.
    Sequential substitution: swap factors in the order sessions → CVR → AOV → delivery rate.
    LMDI needs every factor > 0 in both periods; otherwise sequential is used and the result says so.

    >>> r = decompose({"sessions": 100, "orders": 10, "order_value": 1000, "delivered_value": 800},
    ...               {"sessions": 100, "orders": 10, "order_value": 1000, "delivered_value": 600})
    >>> r["delta"], r["contributions"]["delivery_rate"]
    (-200.0, -200.0)
    """
    fa, fb = factors_of(a), factors_of(b)
    da, db = fa["delivered_value"], fb["delivered_value"]
    used = method
    if method == "lmdi" and any(fa[k] <= 0 or fb[k] <= 0 for k in FACTORS):
        used = "sequential"
    contrib = OrderedDict()
    if used == "lmdi":
        L = _logmean(db, da)
        for k in FACTORS:
            contrib[k] = L * math.log(fb[k] / fa[k])
        formula = "LMDI-I: contribution = L(Db, Da) × ln(xb ÷ xa), L(x, y) = (x − y) ÷ (ln x − ln y)"
    else:
        cur = dict(fa)
        prev = da
        for k in FACTORS:
            cur[k] = fb[k]
            val = cur["sessions"] * cur["cvr"] * cur["aov"] * cur["delivery_rate"]
            contrib[k] = val - prev
            prev = val
        formula = "sequential substitution, order: sessions → CVR → AOV → delivery rate (order changes the split)"
    delta = db - da
    total = sum(contrib.values())
    # absorb float noise so the parts sum to the delta exactly at 2 decimals
    contrib = OrderedDict((k, round(v, 6)) for k, v in contrib.items())
    return {
        "method": used,
        "method_requested": method,
        "formula": formula,
        "identity": "delivered revenue = sessions × (orders ÷ sessions) × (order value ÷ orders) × (delivered value ÷ order value)",
        "a": {k: fa[k] for k in FACTORS + ("delivered_value",)},
        "b": {k: fb[k] for k in FACTORS + ("delivered_value",)},
        "factor_change": {k: change(fa[k], fb[k]) for k in FACTORS},
        "delivered_a": round(da, 2), "delivered_b": round(db, 2),
        "delta": round(float(delta), 6),
        "contributions": contrib,
        "share_of_delta": {k: (v / delta if delta else None) for k, v in contrib.items()},
        "check_sum_minus_delta": round(total - delta, 9),
    }


def decomp_table(r):
    rows = []
    for k in FACTORS:
        a, b = r["a"][k], r["b"][k]
        fmt = (lambda x: money(x)) if k == "sessions" else (lambda x: pct(x, 2)) if k in ("cvr", "delivery_rate") else (lambda x: money(x, 1))
        rows.append([FACTOR_LABEL[k], fmt(a), fmt(b), pct_s(r["factor_change"][k]), money(r["contributions"][k]),
                     pct(r["share_of_delta"][k], 0) if r["share_of_delta"][k] is not None else "n/a"])
    rows.append(["**Delivered revenue**", money(r["delivered_a"]), money(r["delivered_b"]),
                 pct_s(change(r["delivered_a"], r["delivered_b"])), f"**{money(r['delta'])}**", "100%"])
    return md_table(["Factor", "Period A", "Period B", "Change", "Contribution", "Share of change"], rows)


def parse_kv(s):
    out = {}
    for part in s.split(","):
        k, v = part.split("=")
        out[k.strip()] = float(v)
    for need in ("sessions", "orders", "order_value", "delivered_value"):
        if need not in out:
            raise SystemExit(f"--a/--b need {need}=...")
    return out


def period_totals(orders, traffic, period, exclude=(), channel=None):
    """Totals for one period from store orders + sessions, skipping excluded dates."""
    t = {"sessions": 0.0, "orders": 0, "order_value": 0.0, "delivered_value": 0.0, "delivered_orders": 0, "days": set()}
    for o in orders:
        if not in_period(o["date"], period) or o["date"] in exclude:
            continue
        if channel and o["channel"] != channel:
            continue
        t["orders"] += 1
        t["order_value"] += o["value"]
        t["days"].add(o["date"])
        if o["status"] == DELIVERED:
            t["delivered_value"] += o["value"]
            t["delivered_orders"] += 1
    for r in traffic:
        d = parse_date(pick(r, "date", "day"))
        if not in_period(d, period) or d in exclude:
            continue
        if channel and pick(r, "channel", "source").lower() != channel:
            continue
        t["sessions"] += num(pick(r, "sessions", "visits", "users"))
        t["days"].add(d)
    t["n_days"] = len(t["days"])
    del t["days"]
    return t


def per_day(t):
    n = t["n_days"] or 1
    return {k: (v / n if k in ("sessions", "orders", "order_value", "delivered_value", "delivered_orders") else v) for k, v in t.items()}


# ── traffic / store QA ──────────────────────────────────────────────────────

def qa_store_and_traffic(orders_raw, orders, traffic, periods, gap_ratio=0.5):
    """Checks run before any diagnosis. Returns a list of findings (most severe first) and gap dates.

    Tracking gap rule: a day whose sessions are < gap_ratio × its period's median sessions
    while its orders are ≥ gap_ratio × the period's median orders (orders kept coming, sessions vanished).
    """
    findings, gap_dates = [], set()
    ids = defaultdict(int)
    for o in orders:
        if o["id"]:
            ids[o["id"]] += 1
    dup_ids = {k: v for k, v in ids.items() if v > 1}
    unknown = sorted({o["status"] for o in orders if o["status"] not in KNOWN_STATUSES})
    no_value = [o for o in orders if o["value"] <= 0]
    s_by_day = defaultdict(float)
    for r in traffic:
        s_by_day[parse_date(pick(r, "date", "day"))] += num(pick(r, "sessions", "visits", "users"))
    o_by_day = defaultdict(int)
    for o in orders:
        o_by_day[o["date"]] += 1
    for name, per in periods:
        days = [per[0] + timedelta(days=i) for i in range((per[1] - per[0]).days + 1)]
        missing_t = [d for d in days if d not in s_by_day]
        missing_o = [d for d in days if o_by_day.get(d, 0) == 0]
        if missing_t:
            findings.append({"severity": "FAIL", "check": "traffic days present",
                             "detail": f"period {name}: no traffic rows for {', '.join(map(str, missing_t))}", "dates": [str(d) for d in missing_t]})
        if missing_o:
            findings.append({"severity": "WARN", "check": "order days present",
                             "detail": f"period {name}: no orders on {', '.join(map(str, missing_o))}", "dates": [str(d) for d in missing_o]})
        present = [d for d in days if d in s_by_day]
        if len(present) < 3:
            continue
        med_s = statistics.median(s_by_day[d] for d in present)
        med_o = statistics.median(o_by_day.get(d, 0) for d in present)
        gaps = [d for d in present if s_by_day[d] < gap_ratio * med_s and o_by_day.get(d, 0) >= gap_ratio * med_o]
        if gaps:
            gap_dates.update(gaps)
            lost = sum(med_s - s_by_day[d] for d in gaps)
            detail_days = "; ".join(f"{d}: {s_by_day[d]:,.0f} sessions vs {o_by_day.get(d, 0)} orders" for d in gaps)
            findings.insert(0, {
                "severity": "FAIL", "check": "tracking gap (sessions vanished, orders continued)",
                "detail": (f"period {name}: {len(gaps)} day(s) with sessions < {gap_ratio:.0%} of the period median "
                           f"({med_s:,.0f}/day) while orders stayed ≥ {gap_ratio:.0%} of median ({med_o:g}/day) — {detail_days}. "
                           f"Roughly {lost:,.0f} sessions are missing against the median; any CVR or traffic reading that includes these days is wrong."),
                "dates": [str(d) for d in gaps], "period": name, "median_sessions": med_s, "median_orders": med_o,
            })
    if dup_ids:
        findings.insert(0, {"severity": "FAIL", "check": "duplicate order ids in store export",
                            "detail": f"{len(dup_ids)} id(s) appear more than once: {', '.join(list(dup_ids)[:10])}"})
    if unknown:
        findings.append({"severity": "WARN", "check": "status values", "detail": f"unknown statuses: {', '.join(unknown)} — map them to registered/confirmed/delivered/returned"})
    if no_value:
        findings.append({"severity": "WARN", "check": "order values", "detail": f"{len(no_value)} order(s) with value ≤ 0"})
    passed = []
    if not dup_ids:
        passed.append("order ids unique in store export")
    if not unknown:
        passed.append("all statuses known (registered / confirmed / delivered / returned)")
    if not no_value:
        passed.append("every order has a value > 0")
    if not any(f["check"].startswith("traffic days") for f in findings):
        passed.append("a traffic row exists for every day in both periods")
    return findings, passed, gap_dates


# ── channels ────────────────────────────────────────────────────────────────

def channel_table(orders, traffic, spend, period, exclude=()):
    ch = defaultdict(lambda: {"spend": 0.0, "sessions": 0.0, "orders": 0, "order_value": 0.0,
                              "delivered_orders": 0, "delivered_value": 0.0, "returned_orders": 0})
    for o in orders:
        if not in_period(o["date"], period):
            continue
        c = ch[o["channel"]]
        c["orders"] += 1
        c["order_value"] += o["value"]
        if o["status"] == DELIVERED:
            c["delivered_orders"] += 1
            c["delivered_value"] += o["value"]
        elif o["status"] == "returned":
            c["returned_orders"] += 1
    for r in traffic:
        d = parse_date(pick(r, "date", "day"))
        if in_period(d, period) and d not in exclude:
            ch[pick(r, "channel", "source").lower()]["sessions"] += num(pick(r, "sessions", "visits"))
    for r in spend or []:
        d = parse_date(pick(r, "date", "day"))
        if in_period(d, period):
            ch[pick(r, "channel", "source").lower()]["spend"] += num(pick(r, "spend", "cost", "amount_spent"))
    for c in ch.values():
        c["delivery_rate_value"] = c["delivered_value"] / c["order_value"] if c["order_value"] else None
        c["return_rate_orders"] = c["returned_orders"] / c["orders"] if c["orders"] else None
        c["cost_per_delivered_order"] = c["spend"] / c["delivered_orders"] if c["spend"] and c["delivered_orders"] else None
        c["delivered_roas"] = c["delivered_value"] / c["spend"] if c["spend"] else None
        c["aov"] = c["order_value"] / c["orders"] if c["orders"] else None
    return dict(sorted(ch.items()))


# ── the full sales-drop report ──────────────────────────────────────────────

NEXT_STEP = {
    "delivery_rate": ("[cod-operations-analyst]({S}cod-operations-analyst/SKILL.md) + [experiment-coach]({S}experiment-coach/SKILL.md)",
                      "Pull return/refusal reason codes for period B by channel and courier (store or courier export) before changing any ad.",
                      "Holdout test on the channel with the worst delivery-rate drop: half of its new orders get the stricter confirmation step "
                      "(confirmation call + WhatsApp location check, or a small prepaid deposit), half keep today's flow; primary metric = delivered value per order placed, "
                      "decision rule written before it starts."),
    "cvr": ("[cro-audit]({S}cro-audit/SKILL.md) + [funnel-decomposition]({S}funnel-decomposition/SKILL.md)",
            "Split CVR by channel and device on the valid days; check checkout errors and page speed for period B.",
            "A/B test the checkout or product-page change the audit points to (size it with experiment-coach `ab`)."),
    "sessions": ("[mena-ads]({S}mena-ads/SKILL.md)",
                 "Check spend, CPM and CTR per channel for the drop days; confirm the sessions drop is real (tag health) before cutting budget.",
                 "Budget holdout or geo split on the channel that lost traffic, to measure what its sessions are really worth."),
    "aov": ("[offer-lab]({S}offer-lab/SKILL.md)",
            "Check product mix, discounts and bundle uptake in period B.",
            "A/B test a bundle or free-shipping threshold aimed at the AOV that was lost."),
}


def sales_drop_report(orders_path, traffic_path, spend_path, period_a, period_b, gap_ratio=0.5, title=None,
                      skills_prefix="../../../skills/"):
    """skills_prefix: relative path from the report file to the repo's skills/ folder."""
    orders_raw = read_csv(orders_path)
    orders = store_rows(orders_raw)
    traffic = read_csv(traffic_path)
    spend = read_csv(spend_path) if spend_path else []
    findings, passed, gap_dates = qa_store_and_traffic(orders_raw, orders, traffic, [("A", period_a), ("B", period_b)], gap_ratio)

    raw_a = period_totals(orders, traffic, period_a)
    raw_b = period_totals(orders, traffic, period_b)
    naive = decompose(raw_a, raw_b)
    adj_a = per_day(period_totals(orders, traffic, period_a, exclude=gap_dates))
    adj_b = per_day(period_totals(orders, traffic, period_b, exclude=gap_dates))
    adjusted = decompose(adj_a, adj_b)
    ch_a = channel_table(orders, traffic, spend, period_a, exclude=gap_dates)
    ch_b = channel_table(orders, traffic, spend, period_b, exclude=gap_dates)

    # status mix
    def status_mix(per):
        m = defaultdict(lambda: [0, 0.0])
        for o in orders:
            if in_period(o["date"], per):
                m[o["status"]][0] += 1
                m[o["status"]][1] += o["value"]
        return m
    st_a, st_b = status_mix(period_a), status_mix(period_b)

    # biggest negative driver (QA-adjusted)
    contrib = adjusted["contributions"]
    top = min(contrib, key=lambda k: contrib[k])
    naive_top = min(naive["contributions"], key=lambda k: naive["contributions"][k])

    # which channel carries the delivery-rate (or CVR) fall: within-channel change valued at period-B volume
    chan_effect = []
    for c in sorted(set(ch_a) | set(ch_b)):
        a, b = ch_a.get(c), ch_b.get(c)
        if not a or not b or not a["order_value"] or not b["order_value"]:
            continue
        if top == "delivery_rate":
            eff = b["order_value"] * (b["delivery_rate_value"] - a["delivery_rate_value"])
        elif top == "cvr" and a["sessions"] and b["sessions"]:
            eff = b["sessions"] * (b["orders"] / b["sessions"] - a["orders"] / a["sessions"]) * (b["aov"] or 0)
        elif top == "aov":
            eff = b["orders"] * (b["aov"] - a["aov"])
        else:
            eff = (b["sessions"] - a["sessions"]) * (a["orders"] / a["sessions"] if a["sessions"] else 0) * (a["aov"] or 0)
        chan_effect.append((c, eff))
    chan_effect.sort(key=lambda x: x[1])
    worst = chan_effect[0] if chan_effect else None

    L = []
    w = L.append
    title = title or "Sales-drop run «المبيعات نزلت ليه؟»"
    w(f"# {title}")
    w("")
    w(f"Generated by `skills/analytics-measurement/scripts/measure.py report` from `{orders_path.split('/')[-1]}`, "
      f"`{traffic_path.split('/')[-1]}`{', `' + spend_path.split('/')[-1] + '`' if spend_path else ''}. "
      f"Period A = {period_a[0]} → {period_a[1]}, period B = {period_b[0]} → {period_b[1]}. "
      "If these are the demo files: DEMO DATA — fictional, for learning.")
    w("")
    w("## 1. Measurement QA (read this first)")
    w("")
    if findings:
        for f in findings:
            w(f"- **{f['severity']} — {f['check']}:** {f['detail']}")
    else:
        w("- No measurement problem found by the automatic checks.")
    for p in passed:
        w(f"- PASS — {p}")
    w("")
    if gap_dates:
        w(f"**Consequence:** the {len(gap_dates)} tracking-gap day(s) ({', '.join(sorted(map(str, gap_dates)))}) are removed from the "
          "traffic and conversion reading below. Orders on those days are real (the store recorded them), so store revenue totals still include them; "
          "the decomposition compares **average days** built only from days where both sources are trustworthy.")
        w("")
    w("## 2. What happened (store truth, all days)")
    w("")
    rows = []
    for label, ka in (("Orders placed", "orders"), ("Order value (EGP)", "order_value"),
                      ("Delivered orders", "delivered_orders"), ("Delivered revenue (EGP)", "delivered_value")):
        rows.append([label, money(raw_a[ka]), money(raw_b[ka]), pct_s(change(raw_a[ka], raw_b[ka]))])
    w(md_table(["Metric", "Period A", "Period B", "Change"], rows))
    w("")
    rows = []
    for st in ("registered", "confirmed", "delivered", "returned"):
        na, nb = st_a.get(st, [0, 0])[0], st_b.get(st, [0, 0])[0]
        rows.append([st, na, pct(na / raw_a["orders"] if raw_a["orders"] else None), nb, pct(nb / raw_b["orders"] if raw_b["orders"] else None)])
    w("Order status mix (count, share of orders placed):")
    w("")
    w(md_table(["Status", "A orders", "A share", "B orders", "B share"], rows))
    w("")
    w("## 3. Decomposition — where the change in delivered revenue came from")
    w("")
    w(f"Identity: {adjusted['identity']}. Method: **{adjusted['method'].upper()}** — {adjusted['formula']}. "
      f"The contributions add up exactly to the change (check: sum − change = {adjusted['check_sum_minus_delta']:g}).")
    w("")
    if gap_dates:
        w(f"### 3a. QA-adjusted (average day, tracking-gap days removed: A uses {adj_a['n_days']} days, B uses {adj_b['n_days']} days)")
    else:
        w(f"### 3a. Average day (A {adj_a['n_days']} days, B {adj_b['n_days']} days)")
    w("")
    w(decomp_table(adjusted))
    w("")
    if gap_dates:
        w("### 3b. What you would have concluded from the raw data (do not use)")
        w("")
        w(decomp_table(naive))
        w("")
        w(f"With the broken days left in, the biggest negative factor looks like **{FACTOR_LABEL[naive_top]}** "
          f"({money(naive['contributions'][naive_top])} EGP) and conversion looks {'better' if naive['factor_change']['cvr'] and naive['factor_change']['cvr'] > 0 else 'worse'} "
          f"({pct_s(naive['factor_change']['cvr'])}). After QA the traffic change is {pct_s(adjusted['factor_change']['sessions'])} per day — "
          "the raw reading blames the wrong lever.")
        w("")
    w("## 4. Channels (QA-adjusted sessions; spend from channel_spend)")
    w("")
    rows = []
    for c in sorted(set(ch_a) | set(ch_b)):
        a, b = ch_a.get(c, {}), ch_b.get(c, {})
        rows.append([c, money(a.get("spend", 0)), money(b.get("spend", 0)), a.get("orders", 0), b.get("orders", 0),
                     pct(a.get("delivery_rate_value")), pct(b.get("delivery_rate_value")),
                     pct(a.get("return_rate_orders")), pct(b.get("return_rate_orders")),
                     money(a.get("cost_per_delivered_order")), money(b.get("cost_per_delivered_order"))])
    w(md_table(["Channel", "Spend A", "Spend B", "Orders A", "Orders B", "Delivery rate A", "Delivery rate B",
                "Return rate A", "Return rate B", "Cost / delivered order A", "Cost / delivered order B"], rows))
    w("")
    w("Delivery rate = delivered value ÷ order value; return rate = returned orders ÷ orders placed; cost per delivered order = spend ÷ delivered orders (EGP).")
    w("")
    if chan_effect:
        w(f"Within-channel effect of the **{FACTOR_LABEL[top]}** change, valued at period-B volume (EGP, all days of the period):")
        w("")
        w(md_table(["Channel", "Effect (EGP)"], [[c, money(e)] for c, e in chan_effect]))
        w("")
    w("## 5. Strongest supported explanation")
    w("")
    share = adjusted["share_of_delta"][top]
    w(f"- **Confirmed by data:** on a trustworthy average day, delivered revenue moved {money(adjusted['delta'])} EGP/day "
      f"({pct_s(change(adjusted['delivered_a'], adjusted['delivered_b']))}). The largest negative factor is **{FACTOR_LABEL[top]}**: "
      f"{pct_s(adjusted['factor_change'][top])}, worth {money(contrib[top])} EGP/day"
      f"{' (' + pct(share, 0) + ' of the change)' if share is not None else ''}.")
    if worst:
        cb, ca = ch_b.get(worst[0], {}), ch_a.get(worst[0], {})
        sa, sb = ca.get("spend", 0), cb.get("spend", 0)
        spend_note = ""
        if sa and sb > sa * 1.1:
            spend_note = f" Its spend rose {money(sa)} → {money(sb)} EGP ({pct_s(change(sa, sb))}), so a larger share of budget went to it."
        elif sa and sb < sa * 0.9:
            spend_note = f" Its spend fell {money(sa)} → {money(sb)} EGP ({pct_s(change(sa, sb))})."
        detail = {
            "delivery_rate": f"Its delivery rate went {pct(ca.get('delivery_rate_value'))} → {pct(cb.get('delivery_rate_value'))} and its return rate {pct(ca.get('return_rate_orders'))} → {pct(cb.get('return_rate_orders'))}.",
            "cvr": f"Its orders per session went {pct(ca['orders'] / ca['sessions'] if ca.get('sessions') else None, 2)} → {pct(cb['orders'] / cb['sessions'] if cb.get('sessions') else None, 2)}.",
            "aov": f"Its AOV went {money(ca.get('aov'))} → {money(cb.get('aov'))} EGP.",
            "sessions": f"Its sessions went {money(ca.get('sessions'))} → {money(cb.get('sessions'))} (valid days only).",
        }[top]
        w(f"- **Supported (partial data):** the fall is concentrated in **{worst[0]}** (effect {money(worst[1])} EGP). {detail}{spend_note}")
    why = {
        "delivery_rate": "why that channel's orders fail to deliver (audience quality, weak confirmation, courier change, offer mismatch). The data shows *where* revenue was lost, not *why* customers refused.",
        "cvr": "what on the site or in the traffic made fewer sessions order (checkout bug, price, audience change). The data shows *which* step moved, not *why*.",
        "aov": "whether the AOV drop is product mix, discounts or fewer bundles. The data shows the size, not the reason.",
        "sessions": "whether lost sessions were worth anything (they may have been low-intent). Only a holdout shows the value of traffic.",
    }[top]
    w(f"- **Hypothesis — verify with the check and test in section 7:** {why}")
    w("")
    w("## 6. Limits of this conclusion")
    w("")
    if gap_dates:
        w(f"- Sessions for {', '.join(sorted(map(str, gap_dates)))} are missing; CVR and traffic for period B rest on {adj_b['n_days']} days, not {raw_b['n_days']}.")
    w("- Orders still `registered` or `confirmed` may yet deliver or return; if period B is recent, its delivery rate will move. Re-run after the courier cycle closes.")
    w("- Channel is the store's last-touch channel field; it is not incrementality. A channel's real contribution needs a holdout.")
    w("- Correlation, not cause: the decomposition says which factor moved, not what moved it.")
    w("- Platform-reported purchases are not used here (no order ids to join); use `measure.py reconcile` when you have them.")
    w("")
    w("## 7. First check, then first experiment")
    w("")
    skills, check, test = NEXT_STEP[top]
    w(f"1. **Check (today):** {check}")
    w(f"2. **Experiment:** {test}")
    w(f"3. **Skills to use next:** {skills.replace('{S}', skills_prefix)}.")
    if gap_dates:
        w("4. **Fix the measurement too:** find why the analytics tag stopped on the gap days (deploy log, consent banner, theme update) and add a daily sessions-vs-orders alert.")
    w("")
    result = {
        "periods": {"A": [str(period_a[0]), str(period_a[1])], "B": [str(period_b[0]), str(period_b[1])]},
        "qa_findings": findings, "qa_passed": passed, "tracking_gap_dates": sorted(map(str, gap_dates)),
        "store_totals": {"A": raw_a, "B": raw_b},
        "decomposition_adjusted": adjusted, "decomposition_raw": naive,
        "top_factor": top, "top_channel": worst[0] if worst else None,
        "channels": {"A": ch_a, "B": ch_b},
    }
    return "\n".join(L), result


# ── cohort ──────────────────────────────────────────────────────────────────

def month_key(d):
    return f"{d.year:04d}-{d.month:02d}"


def months_between(a, b):
    return (b.year - a.year) * 12 + (b.month - a.month)


def cohort(rows, statuses=None):
    """Cohort = month of a customer's first order. Retention Mk = share of the cohort's customers
    who ordered again in month k after their first month (M0 = 100%).

    >>> rows = [{"_row": 2, "customer_id": "a", "date": "2026-01-05", "order_id": "1", "value": "10", "status": "delivered"},
    ...         {"_row": 3, "customer_id": "a", "date": "2026-02-07", "order_id": "2", "value": "10", "status": "delivered"},
    ...         {"_row": 4, "customer_id": "b", "date": "2026-01-09", "order_id": "3", "value": "10", "status": "delivered"}]
    >>> cohort(rows)["table"][0]["retention"]
    [1.0, 0.5]
    """
    orders = [o for o in store_rows(rows, statuses) if o["customer"] and o["date"]]
    if not orders:
        raise ValueError("cohort needs a customer_id column and dated orders")
    first = {}
    for o in sorted(orders, key=lambda x: x["date"]):
        first.setdefault(o["customer"], o["date"])
    last_month = max(o["date"] for o in orders)
    active = defaultdict(set)
    for o in orders:
        k = months_between(first[o["customer"]], o["date"])
        active[(month_key(first[o["customer"]]), k)].add(o["customer"])
    cohorts = defaultdict(set)
    for c, d in first.items():
        cohorts[month_key(d)].add(c)
    table = []
    for m in sorted(cohorts):
        y, mo = map(int, m.split("-"))
        max_k = months_between(date(y, mo, 1), last_month)
        size = len(cohorts[m])
        ret = [len(active.get((m, k), set())) / size for k in range(max_k + 1)]
        table.append({"cohort": m, "customers": size, "retention": [round(x, 4) for x in ret]})
    return {"rule": "cohort = month of first order; Mk = customers of the cohort with an order k months later ÷ cohort size",
            "statuses_included": sorted(statuses) if statuses else "all", "table": table,
            "note": "the latest months have fewer observed periods; an empty cell means not observable yet, not zero"}


def cohort_md(r):
    width = max(len(t["retention"]) for t in r["table"])
    rows = [[t["cohort"], t["customers"]] + [pct(x, 0) for x in t["retention"]] + [""] * (width - len(t["retention"])) for t in r["table"]]
    return md_table(["Cohort", "Customers"] + [f"M{k}" for k in range(width)], rows)


# ── weekly report ───────────────────────────────────────────────────────────

DERIVED = [
    ("CVR (orders ÷ sessions)", "orders", "sessions", "pct"),
    ("AOV (revenue ÷ orders)", "revenue", "orders", "money"),
    ("CPA (spend ÷ orders)", "spend", "orders", "money"),
    ("ROAS (revenue ÷ spend)", "revenue", "spend", "ratio"),
    ("Delivery rate (delivered orders ÷ orders)", "delivered_orders", "orders", "pct"),
    ("Cost per delivered order (spend ÷ delivered orders)", "spend", "delivered_orders", "money"),
]


def weekly(rows, flag=0.15, title=None):
    if len(rows) < 2:
        raise ValueError("weekly needs at least two weeks of rows")
    wkcol = "week" if "week" in rows[0] else "date" if "date" in rows[0] else list(rows[0])[0]
    metrics = [k for k in rows[0] if k not in (wkcol, "_row", "note", "notes")]
    weeks = [r[wkcol] for r in rows]
    last, prev = rows[-1], rows[-2]
    base = rows[-5:-1]
    checks = []
    table, moves = [], []
    for m in metrics:
        blanks = [r[wkcol] for r in rows if r.get(m, "") == ""]
        if blanks:
            checks.append(f"`{m}` is blank for {', '.join(blanks)}")
        lv, pv = num(last.get(m)), num(prev.get(m))
        avg = sum(num(r.get(m)) for r in base) / len(base)
        c, ca = change(pv, lv), change(avg, lv)
        table.append([m, money(pv, 0), money(lv, 0), pct_s(c), money(avg, 0), pct_s(ca)])
        if c is not None and abs(c) >= flag:
            moves.append((m, c, "week on week"))
        elif ca is not None and abs(ca) >= flag:
            moves.append((m, ca, f"vs {len(base)}-week average"))
        if lv == 0 and pv > 0:
            checks.append(f"`{m}` fell to 0 in {last[wkcol]} — tracking or data-feed break until proven otherwise")
    ratio_rows = []
    for label, n, d, kind in DERIVED:
        if n in metrics and d in metrics:
            def r_(row):
                dv = num(row.get(d))
                return num(row.get(n)) / dv if dv else None
            a, b = r_(prev), r_(last)
            f = (lambda x: pct(x, 2)) if kind == "pct" else (lambda x: money(x, 1)) if kind == "money" else (lambda x: "n/a" if x is None else f"{x:.2f}")
            ratio_rows.append([label, f(a), f(b), pct_s(change(a, b)) if a and b is not None else "n/a"])
            if a and b is not None and abs(change(a, b)) >= flag:
                moves.append((label, change(a, b), "week on week"))
    L = []
    w = L.append
    w(f"# {title or 'Weekly measurement report'} — week {last[wkcol]}")
    w("")
    w(f"Compared with the previous week ({prev[wkcol]}) and the average of the {len(base)} weeks before this one. "
      f"Moves of ±{flag:.0%} or more (week on week, or against that average) are flagged. Numbers are from the metrics file; nothing is estimated.")
    w("")
    w("## Headline moves")
    w("")
    if moves:
        for m, c, basis in sorted(moves, key=lambda x: -abs(x[1])):
            w(f"- **{m}**: {pct_s(c)} {basis}")
    else:
        w(f"- No metric moved by ±{flag:.0%} or more.")
    w("")
    w("## Metrics")
    w("")
    w(md_table(["Metric", f"Prev ({prev[wkcol]})", f"This ({last[wkcol]})", "WoW", f"Avg {len(base)} wks", "vs avg"], table))
    w("")
    if ratio_rows:
        w("## Ratios")
        w("")
        w(md_table(["Ratio", "Prev", "This", "Change"], ratio_rows))
        w("")
    w("## Data checks")
    w("")
    if checks:
        for c in checks:
            w(f"- WARN — {c}")
    else:
        w("- PASS — no blank or zeroed metric this week")
    w("")
    w("## What this report cannot tell you")
    w("")
    w("- Why a number moved: run `measure.py decompose` on the two weeks, then the cause check in the analytics-measurement skill.")
    w("- Whether platform-reported conversions match the store: run `measure.py reconcile`.")
    w("- Week-on-week moves on small numbers are noisy; treat a single flagged week as a question, not a conclusion.")
    w("")
    w("## Decisions needed this week")
    w("")
    w("- Write one line per flagged move: owner, the check to run, the date it is due. If nothing is flagged, write \"no change\".")
    return "\n".join(L), {"week": last[wkcol], "previous": prev[wkcol], "flag": flag, "moves": moves, "checks": checks, "weeks": weeks}


# ── selftest ────────────────────────────────────────────────────────────────

def selftest():
    import doctest
    failures, tests = doctest.testmod(verbose=False)
    # Hand-checked purchases case: T1 twice (value 100) → +1 purchase, +100 revenue.
    rows = [{"_row": 2, "event_name": "purchase", "transaction_id": "T1", "value": "100", "currency": "EGP", "event_date": "20261001"},
            {"_row": 3, "event_name": "purchase", "transaction_id": "T1", "value": "100", "currency": "EGP", "event_date": "20261001"},
            {"_row": 4, "event_name": "purchase", "transaction_id": "T2", "value": "50", "currency": "USD", "event_date": "20261001"},
            {"_row": 5, "event_name": "purchase", "transaction_id": "", "value": "30", "currency": "EGP", "event_date": "20261001"}]
    r = purchases_qa(rows, currency="EGP")
    assert r["inflated_count"] == 1 and r["inflated_revenue"] == 100.0, r
    assert r["missing_id_count"] == 1 and r["currency_mismatch_by_currency"]["USD"]["count"] == 1
    # Decomposition sums exactly to the delta (LMDI and sequential).
    a = {"sessions": 28000, "orders": 560, "order_value": 364000, "delivered_value": 273000}
    b = {"sessions": 28280, "orders": 540, "order_value": 340200, "delivered_value": 221130}
    for m in ("lmdi", "sequential"):
        d = decompose(a, b, m)
        assert abs(sum(d["contributions"].values()) - d["delta"]) < 1e-4, (m, d)
    # Reconcile: store S1,S2,S3 (100,200,300); analytics S1,S1(dup),S2(210),X9(40),no-id(25).
    store = [{"_row": i + 2, "order_id": k, "date": "2026-10-01", "value": v, "status": "delivered"}
             for i, (k, v) in enumerate([("S1", "100"), ("S2", "200"), ("S3", "300")])]
    an = [{"_row": i + 2, "transaction_id": k, "event_date": "20261001", "value": v}
          for i, (k, v) in enumerate([("S1", "100"), ("S1", "100"), ("S2", "210"), ("X9", "40"), ("", "25")])]
    rc = reconcile(store, an)
    # analytics 475 − store 600 = −125 = dup 100 + only-A 40 + diff 10 − only-S 300 (= −150) + no-id 25
    assert (rc["matched"], rc["only_in_store"], rc["only_in_analytics"]) == (2, 1, 1)
    assert rc["gap_analytics_minus_store"] == -125 and rc["gap_located_by_id"] == -150 and rc["gap_unexplained"] == 25
    msg = f"selftest: {tests} doctests, {failures} failures; purchases, decompose and reconcile hand checks passed"
    return failures == 0, msg


# ── CLI ─────────────────────────────────────────────────────────────────────

def emit(obj, as_json, printer=None):
    if as_json:
        print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    elif printer:
        printer(obj)
    else:
        print(obj)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--json", action="store_true", help="machine-readable output")
    sub = p.add_subparsers(dest="cmd", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="machine-readable output")

    s = sub.add_parser("purchases", parents=[common], help="QA a GA4-style purchase export")
    s.add_argument("--file", required=True)
    s.add_argument("--currency", help="expected currency code, e.g. EGP")
    s.add_argument("--tz", help="business timezone offset from UTC, e.g. +2 or +03:00")

    s = sub.add_parser("reconcile", parents=[common], help="store vs analytics vs platform")
    s.add_argument("--store", required=True, help="CSV: order_id, date, value, status")
    s.add_argument("--analytics", required=True, help="CSV: transaction_id, event_date, value")
    s.add_argument("--platform", help="CSV: date, purchases, purchase_value (no ids)")
    s.add_argument("--statuses", help="store statuses to include, comma-separated (default all)")

    s = sub.add_parser("decompose", parents=[common], help="sessions × CVR × AOV × delivery rate")
    s.add_argument("--a", help='period A totals: "sessions=…,orders=…,order_value=…,delivered_value=…"')
    s.add_argument("--b", help="period B totals, same keys")
    s.add_argument("--orders", help="orders CSV (instead of --a/--b)")
    s.add_argument("--traffic", help="traffic CSV: date, [channel,] sessions")
    s.add_argument("--period-a", help="YYYY-MM-DD:YYYY-MM-DD")
    s.add_argument("--period-b", help="YYYY-MM-DD:YYYY-MM-DD")
    s.add_argument("--exclude", default="", help="dates to drop, comma-separated (e.g. tracking-gap days)")
    s.add_argument("--per-day", action="store_true", help="compare average days (use when periods have different valid days)")
    s.add_argument("--method", choices=["lmdi", "sequential"], default="lmdi")

    s = sub.add_parser("cohort", parents=[common], help="monthly cohort retention")
    s.add_argument("--file", required=True, help="CSV: customer_id, date, order_id, value, status")
    s.add_argument("--statuses", help="statuses to count, e.g. delivered (default all)")

    s = sub.add_parser("weekly", parents=[common], help="one-page weekly report")
    s.add_argument("--file", required=True, help="CSV: week, then one numeric column per metric")
    s.add_argument("--flag", type=float, default=0.15, help="flag moves of this share or more, week on week or vs the 4-week average (0.15 = 15%%)")
    s.add_argument("--title")
    s.add_argument("--out", help="write the Markdown here")

    s = sub.add_parser("report", parents=[common], help="full sales-drop run → Markdown")
    s.add_argument("--orders", required=True)
    s.add_argument("--traffic", required=True)
    s.add_argument("--spend")
    s.add_argument("--period-a", required=True)
    s.add_argument("--period-b", required=True)
    s.add_argument("--gap-ratio", type=float, default=0.5)
    s.add_argument("--title")
    s.add_argument("--out", help="write the Markdown here")

    sub.add_parser("selftest", parents=[common], help="run built-in checks")
    a = p.parse_args(argv)
    as_json = getattr(a, "json", False)

    try:
        if a.cmd == "purchases":
            r = purchases_qa(read_csv(a.file), a.currency, parse_tz(a.tz) if a.tz else None)
            emit(r, as_json, print_purchases)
        elif a.cmd == "reconcile":
            st = {x.strip().lower() for x in a.statuses.split(",")} if a.statuses else None
            r = reconcile(read_csv(a.store), read_csv(a.analytics), read_csv(a.platform) if a.platform else None, st)
            emit(r, as_json, print_reconcile)
        elif a.cmd == "decompose":
            if a.orders:
                if not (a.traffic and a.period_a and a.period_b):
                    raise SystemExit("with --orders also give --traffic, --period-a and --period-b")
                ex = {parse_date(x) for x in a.exclude.split(",") if x.strip()}
                orders = store_rows(read_csv(a.orders))
                traffic = read_csv(a.traffic)
                ta = period_totals(orders, traffic, parse_period(a.period_a), ex)
                tb = period_totals(orders, traffic, parse_period(a.period_b), ex)
                if a.per_day:
                    ta, tb = per_day(ta), per_day(tb)
            else:
                if not (a.a and a.b):
                    raise SystemExit("give --a and --b, or --orders/--traffic/--period-a/--period-b")
                ta, tb = parse_kv(a.a), parse_kv(a.b)
            r = decompose(ta, tb, a.method)
            emit(r, as_json, lambda x: print(f"{x['identity']}\nmethod: {x['method']} — {x['formula']}\n\n{decomp_table(x)}\n\ncheck: sum of contributions − change = {x['check_sum_minus_delta']:g}"))
        elif a.cmd == "cohort":
            st = {x.strip().lower() for x in a.statuses.split(",")} if a.statuses else None
            r = cohort(read_csv(a.file), st)
            emit(r, as_json, lambda x: print(f"{x['rule']}\n\n{cohort_md(x)}\n\n{x['note']}"))
        elif a.cmd == "weekly":
            md, r = weekly(read_csv(a.file), a.flag, a.title)
            if a.out:
                with open(a.out, "w", encoding="utf-8") as f:
                    f.write(md + "\n")
            emit(r if as_json else md, as_json)
        elif a.cmd == "report":
            md, r = sales_drop_report(a.orders, a.traffic, a.spend, parse_period(a.period_a), parse_period(a.period_b), a.gap_ratio, a.title)
            if a.out:
                with open(a.out, "w", encoding="utf-8") as f:
                    f.write(md + "\n")
            emit(r if as_json else md, as_json)
        elif a.cmd == "selftest":
            ok, msg = selftest()
            emit({"ok": ok, "message": msg} if as_json else msg, as_json)
            return 0 if ok else 1
    except (ValueError, KeyError, OSError) as e:
        if as_json:
            print(json.dumps({"error": str(e)}))
        else:
            print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
