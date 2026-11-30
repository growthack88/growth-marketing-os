#!/usr/bin/env python3
"""Offer Lab calculator — discount vs free shipping vs bundle, per 100 visits. Standard library only.

It answers one question: "which offer leaves more money per 100 visits, and how much
must conversion rise for the offer to pay for itself?" COD-aware: undelivered / returned
orders (RTO) cost shipping and earn nothing, so the delivery rate changes the margin.

UNITS
  money      one currency for every money field (EGP, SAR, USD …), set by --currency.
  rates      shares between 0 and 1. On the CLI and in JSON you may write 0.07, 7% or 7
             (a bare number above 1 is read as a percent). Write 1% as 0.01 or "1%".
  per order  every "margin" is the expected money left per PLACED order (delivered and
             returned orders mixed by the return rate).
  per 100    every "contribution" is money per 100 visits to the page.

INPUTS — baseline (today's offer)
  price            P   price per unit the customer pays
  product_cost     C   landed cost per unit
  shipping_cost    S   what the courier charges the store per order (paid on every placed
                       order that ships, delivered or returned)
  shipping_fee     F   what the customer pays for shipping per order (0 if already free)
  payment_fee      f   payment / COD collection fee, share of the money collected
  return_rate      r   share of placed orders that never turn into kept revenue
                       (COD refusals, RTO, returns)
  return_cost      R   extra cost per returned order (return leg, handling, write-off).
                       Assumption: returned goods go back to stock; if they don't, add the
                       lost unit cost to R.
  cvr              c   orders ÷ visits
  units_per_order  q   average units in one order
  ad_cost_per_visit a  optional; paid traffic cost per visit (CPC ÷ landing ratio)

OFFERS (each may override cvr, return_rate, payment_fee; cvr defaults to the baseline CVR
and is then flagged as an assumption: "if conversion does not move")
  discount         percent (share) or amount (money off per unit). New unit price P' = P×(1−d) or P−amount.
  free_shipping    the store keeps paying S but charges F = 0. Optional threshold T (merchandise
                   value per order) with qualify_share s (share of orders that reach T, an
                   assumption until measured) and units_qualifying (default max(q, ceil(T ÷ P))).
                   Orders under T keep paying F at q units.
  bundle           bundle_units n at bundle_price B (money for all n units), attach_rate t =
                   share of orders that take the bundle instead of the usual order.

FORMULAS (one order "segment" = units u, merchandise value V, shipping fee charged F)
  collected if delivered        G = V + F
  margin per placed order       m = (1 − r) × (G × (1 − f) − u × C) − S − r × R
  offer with a mix of segments  m = Σ share_k × m_k   (shares add to 1)
  orders per 100 visits         O = 100 × c
  ad cost per 100 visits        A = 100 × a
  contribution per 100 visits   K = O × m − A
  break-even CVR                c* = c_base × m_base ÷ m_offer      (ad cost cancels out)
      m_offer ≤ 0              → no break-even: every order loses money, more orders lose more
      c_base × m_base ≤ 0 < m_offer → beats today at any CVR above 0
      c* > 1                   → impossible (needs over 100% conversion)
  required lift                 c* ÷ c_base − 1
  CVR to pay for ads            a ÷ m (only when a > 0 and m > 0)
  break-even AOV (threshold free shipping and bundle offers)
      the average merchandise value per order V̄* at which the offer, at its own CVR,
      earns the same per 100 visits as today. With the offer's mix fixed:
      cost ratio  k_c = Σ share×u×C ÷ Σ share×V      average fee charged  F̄ = Σ share×F
      target margin per order  m* = c_base × m_base ÷ c_offer
      V̄* = ((m* + S + r×R) ÷ (1 − r) − F̄ × (1 − f)) ÷ (1 − f − k_c)
      r = 1 or (1 − f − k_c) ≤ 0 → no break-even AOV exists (each extra unit of value loses money)

Worked example (hand-checked, references/formulas.md): P 300, C 120, S 40, F 30, f 2%,
r 20%, R 25, c 2%, q 1, a 1.5 → m = 0.8 × (330 × 0.98 − 120) − 40 − 5 = 117.72 per order,
K = 2 × 117.72 − 150 = 85.44 per 100 visits; 10% off → m = 94.20, c* = 2.4994%.

Usage:
  python3 offer_calc.py compare --price 300 --product-cost 120 --shipping-cost 40 --shipping-fee 30 \
      --payment-fee 2% --return-rate 20% --return-cost 25 --cvr 2% --ad-cost-per-visit 1.5 \
      --offer "discount percent=10% name=10%_off" \
      --offer "free_shipping threshold=500 qualify_share=40% name=free_ship_500" \
      --offer "bundle units=2 price=500 attach=30% name=2_for_500"
  python3 offer_calc.py compare --file scenario.json --json
  python3 offer_calc.py experiment --file scenario.json --offer-index 0 --daily-visitors 800
  python3 offer_calc.py selftest
"""
import argparse
import json
import math
import sys

VISITS = 100


# ── input normalisation ─────────────────────────────────────────────────────

def to_rate(x):
    """0.07, 7, "7%" → 0.07. Strings ending in % are percents; bare numbers > 1 are percents."""
    if x is None:
        return None
    if isinstance(x, str):
        s = x.strip()
        if s.endswith("%"):
            return float(s[:-1]) / 100
        x = float(s)
    x = float(x)
    return x / 100 if x > 1 else x


RATE_KEYS_BASE = ("payment_fee", "return_rate", "cvr")
RATE_KEYS_OFFER = ("percent", "qualify_share", "attach_rate", "cvr", "return_rate", "payment_fee")


def normalise(scenario):
    """Turn user-friendly rates (7, "7%") into shares. Returns a new dict; the core works on shares."""
    base = dict(scenario.get("baseline") or {})
    for k in RATE_KEYS_BASE:
        if base.get(k) is not None:
            base[k] = to_rate(base[k])
    offers = []
    for o in scenario.get("offers") or []:
        o = dict(o)
        for k in RATE_KEYS_OFFER:
            if o.get(k) is not None:
                o[k] = to_rate(o[k])
        offers.append(o)
    return {"currency": scenario.get("currency", ""), "baseline": base, "offers": offers}


# ── core maths (shares only; mirrored line by line in tools/offer-compare/offer.js) ──

def segment_margin(units, value, fee_charged, b, f, r):
    """Expected money left per placed order for one order shape (see module docstring)."""
    collected = value + fee_charged
    delivered = collected * (1 - f) - units * b["product_cost"]
    return (1 - r) * delivered - b["shipping_cost"] - r * b["return_cost"]


def _check_rate(name, v, low_open=False):
    if v is None or not isinstance(v, (int, float)) or math.isnan(v):
        return f"{name} is missing or not a number"
    if v < 0 or v > 1 or (low_open and v == 0):
        rng = "above 0% and at most 100%" if low_open else "between 0% and 100%"
        return f"{name} must be {rng}"
    return None


def _check_money(name, v, positive=False):
    if v is None or not isinstance(v, (int, float)) or math.isnan(v) or math.isinf(v):
        return f"{name} is missing or not a number"
    if v < 0 or (positive and v == 0):
        return f"{name} must be {'above 0' if positive else '0 or more'}"
    return None


def validate_baseline(b):
    for name, req_pos in (("price", True), ("product_cost", False), ("shipping_cost", False),
                          ("shipping_fee", False), ("return_cost", False), ("units_per_order", True),
                          ("ad_cost_per_visit", False)):
        err = _check_money(name, b.get(name), req_pos)
        if err:
            return "baseline: " + err
    for name, low_open in (("payment_fee", False), ("return_rate", False), ("cvr", True)):
        err = _check_rate(name, b.get(name), low_open)
        if err:
            return "baseline: " + err
    return None


def _with_defaults(b):
    b = dict(b)
    for k, d in (("shipping_fee", 0.0), ("return_cost", 0.0), ("units_per_order", 1.0),
                 ("ad_cost_per_visit", 0.0), ("payment_fee", 0.0), ("return_rate", 0.0)):
        if b.get(k) is None:
            b[k] = d
    return b


def offer_segments(o, b):
    """List of (share, units, merchandise value, shipping fee charged) for an offer, or an error string."""
    P, q, F = b["price"], b["units_per_order"], b["shipping_fee"]
    t = o.get("type")
    if t == "baseline":
        return [(1.0, q, P * q, F)]
    if t == "discount":
        pct, amt = o.get("percent"), o.get("amount")
        if pct is None and amt is None:
            return "discount needs percent or amount"
        if pct is not None and amt is not None:
            return "discount takes percent or amount, not both"
        if pct is not None:
            err = _check_rate("percent", pct)
            if err:
                return err
            unit = P * (1 - pct)
        else:
            err = _check_money("amount", amt)
            if err:
                return err
            unit = P - amt
        if unit <= 0:
            return "the discount leaves a unit price of 0 or less"
        return [(1.0, q, unit * q, F)]
    if t == "free_shipping":
        T = o.get("threshold")
        if T is None or T == 0:
            return [(1.0, q, P * q, 0.0)]
        err = _check_money("threshold", T, True)
        if err:
            return err
        s = o.get("qualify_share")
        if s is None:
            return "free shipping with a threshold needs qualify_share (share of orders that reach it)"
        err = _check_rate("qualify_share", s)
        if err:
            return err
        uq = o.get("units_qualifying")
        if uq is None:
            uq = max(q, math.ceil(T / P - 1e-12))
        else:
            err = _check_money("units_qualifying", uq, True)
            if err:
                return err
            if uq * P < T - 1e-9:
                return "units_qualifying × price is below the threshold"
        return [(s, uq, uq * P, 0.0), (1 - s, q, P * q, F)]
    if t == "bundle":
        n, B, at = o.get("bundle_units"), o.get("bundle_price"), o.get("attach_rate")
        err = (_check_money("bundle_units", n, True) or _check_money("bundle_price", B, True)
               or _check_rate("attach_rate", at))
        if err:
            return err
        return [(at, n, B, F), (1 - at, q, P * q, F)]
    return f"unknown offer type: {t!r} (use discount, free_shipping or bundle)"


def evaluate(o, b, base_row=None):
    """One results row. base_row is None for the baseline itself."""
    segs = offer_segments(o, b)
    if isinstance(segs, str):
        return {"name": o.get("name") or o.get("type"), "type": o.get("type"), "error": segs}
    cvr_given = o.get("cvr") is not None
    c = o["cvr"] if cvr_given else b["cvr"]
    f = o["payment_fee"] if o.get("payment_fee") is not None else b["payment_fee"]
    r = o["return_rate"] if o.get("return_rate") is not None else b["return_rate"]
    for name, v, lo in (("cvr", c, True), ("payment_fee", f, False), ("return_rate", r, False)):
        err = _check_rate(name, v, lo)
        if err:
            return {"name": o.get("name") or o.get("type"), "type": o.get("type"), "error": err}

    m = sum(sh * segment_margin(u, v, fee, b, f, r) for sh, u, v, fee in segs)
    units = sum(sh * u for sh, u, v, fee in segs)
    aov = sum(sh * v for sh, u, v, fee in segs)
    fee_avg = sum(sh * fee for sh, u, v, fee in segs)
    cost_avg = sum(sh * u * b["product_cost"] for sh, u, v, fee in segs)
    orders = VISITS * c
    ads = VISITS * b["ad_cost_per_visit"]
    contrib = orders * m - ads
    row = {
        "name": o.get("name") or o.get("type"), "type": o.get("type"),
        "cvr": c, "cvr_is_assumption": (o.get("type") != "baseline" and not cvr_given),
        "payment_fee": f, "return_rate": r,
        "units_per_order": units, "aov": aov, "order_value": aov + fee_avg,
        "margin_per_order": m, "orders_per_100": orders,
        "contribution_before_ads_per_100": orders * m, "ad_cost_per_100": ads,
        "contribution_per_100": contrib,
        "ads_breakeven_cvr": (b["ad_cost_per_visit"] / m) if (b["ad_cost_per_visit"] > 0 and m > 0) else None,
    }
    if base_row is None:
        row.update({"delta_vs_baseline_per_100": 0.0, "breakeven_cvr": c, "breakeven_status": "baseline",
                    "required_lift": 0.0, "breakeven_aov": None, "breakeven_aov_status": "n/a"})
        return row

    cb, mb = base_row["cvr"], base_row["margin_per_order"]
    row["delta_vs_baseline_per_100"] = contrib - base_row["contribution_per_100"]
    if m <= 0:
        be, status = None, "no_breakeven"
    elif cb * mb <= 0:
        be, status = 0.0, "any_cvr"
    else:
        be = cb * mb / m
        status = "above_100" if be > 1 else "ok"
    row["breakeven_cvr"] = be
    row["breakeven_status"] = status
    row["required_lift"] = (be / cb - 1) if status in ("ok", "above_100") else None

    has_aov = (o.get("type") == "bundle") or (o.get("type") == "free_shipping" and o.get("threshold"))
    if not has_aov:
        row["breakeven_aov"], row["breakeven_aov_status"] = None, "n/a"
    else:
        k = 1 - f - (cost_avg / aov)
        if r >= 1 or k <= 0:
            row["breakeven_aov"], row["breakeven_aov_status"] = None, "no_breakeven"
        else:
            target = cb * mb / c
            v = ((target + b["shipping_cost"] + r * b["return_cost"]) / (1 - r) - fee_avg * (1 - f)) / k
            if v <= 0:
                row["breakeven_aov"], row["breakeven_aov_status"] = 0.0, "any_aov"
            else:
                row["breakeven_aov"], row["breakeven_aov_status"] = v, "ok"
    return row


def compare(scenario):
    """Full comparison. Input uses shares (run normalise() first for user input). Returns a dict;
    on bad input returns {"error": "..."} and never NaN or Infinity."""
    if not isinstance(scenario, dict) or not isinstance(scenario.get("baseline"), dict):
        return {"error": "scenario needs a baseline object"}
    b = _with_defaults(scenario["baseline"])
    err = validate_baseline(b)
    if err:
        return {"error": err}
    offers = scenario.get("offers") or []
    if not offers:
        return {"error": "add at least one offer (discount, free_shipping or bundle)"}
    base = evaluate({"type": "baseline", "name": "baseline"}, b)
    rows = [evaluate(o, b, base) for o in offers]
    valid = [(i, r) for i, r in enumerate(rows) if "error" not in r]
    best_i, best_v = -1, base["contribution_per_100"]
    for i, r in valid:
        if r["contribution_per_100"] > best_v + 1e-12:
            best_i, best_v = i, r["contribution_per_100"]
    return {
        "currency": scenario.get("currency", ""), "visits": VISITS, "baseline": base, "offers": rows,
        "winner_index": best_i, "winner": base["name"] if best_i < 0 else rows[best_i]["name"],
        "winner_uses_assumed_cvr": best_i >= 0 and rows[best_i]["cvr_is_assumption"],
    }


# ── experiment card ──────────────────────────────────────────────────────────

def pick_offer_for_test(result, index=None):
    """The offer to test: the given index, else the offer with the lowest valid break-even lift."""
    if index is not None:
        if not 0 <= index < len(result["offers"]):
            return None
        return index
    best, best_lift = None, None
    for i, r in enumerate(result["offers"]):
        if "error" in r or r["breakeven_status"] not in ("ok", "any_cvr"):
            continue
        lift = r["required_lift"] if r["required_lift"] is not None else -1.0
        if best is None or lift < best_lift:
            best, best_lift = i, lift
    return best


def experiment_plan(result, index=None, daily_visitors=None):
    """Numbers for an Experiment Coach card. Returns a dict or {"error": ...}."""
    if "error" in result:
        return {"error": result["error"]}
    i = pick_offer_for_test(result, index)
    if i is None:
        return {"error": "no offer can break even; fix the offer's economics before testing it"}
    o, b = result["offers"][i], result["baseline"]
    if "error" in o:
        return {"error": o["error"]}
    if o["breakeven_status"] == "no_breakeven":
        return {"error": f"'{o['name']}' loses money on every order; no conversion rate makes it pay. Don't test it."}
    if o["breakeven_status"] == "above_100":
        return {"error": f"'{o['name']}' needs more than 100% conversion to match today. Don't test it."}
    cb = b["cvr"]
    be = o["breakeven_cvr"]
    mde = abs(be - cb)
    direction = "rise" if be > cb else "not_fall_below"
    cmd = None
    if mde > 0 and cb + mde < 1:
        cmd = ("python3 skills/experiment-coach/scripts/exp_calc.py ab "
               f"--baseline {_fmt(cb)} --mde {_fmt(mde)}")
        if daily_visitors:
            cmd += f" --daily-visitors {daily_visitors:g}"
    return {"offer_index": i, "offer": o["name"], "baseline_cvr": cb, "breakeven_cvr": be,
            "mde_absolute": mde, "direction": direction, "exp_calc_command": cmd,
            "baseline_contribution_per_100": b["contribution_per_100"],
            "offer_margin_per_order": o["margin_per_order"], "baseline_margin_per_order": b["margin_per_order"],
            "return_rate": o["return_rate"], "aov": o["aov"], "baseline_aov": b["aov"]}


def _fmt(x):
    return f"{x:.6g}"


def pct(x, d=2):
    return "—" if x is None else f"{x * 100:.{d}f}%"


def money(x, cur=""):
    return "—" if x is None else f"{x:,.2f}{(' ' + cur) if cur else ''}"


STATUS_TEXT = {
    "ok": "", "baseline": "today",
    "any_cvr": "beats today at any CVR (today loses money per order)",
    "no_breakeven": "no break-even: every order loses money",
    "above_100": "impossible: needs over 100% CVR",
    "any_aov": "beats today at any AOV", "n/a": "",
}


def print_compare(res):
    cur = res["currency"]
    b = res["baseline"]
    print(f"OFFER COMPARISON — per {res['visits']} visits ({cur or 'one currency'})")
    print("  margin per order m = (1 − return rate) × ((order value + shipping fee) × (1 − payment fee) − units × product cost)"
          " − shipping cost − return rate × return cost")
    print("  contribution per 100 visits = 100 × CVR × m − 100 × ad cost per visit")
    print("  break-even CVR = baseline CVR × baseline m ÷ offer m\n")
    head = f"  {'offer':<22}{'CVR':>9}{'m/order':>12}{'orders':>8}{'contrib/100':>14}{'vs today':>12}{'break-even CVR':>16}{'lift needed':>13}"
    print(head)
    rows = [b] + res["offers"]
    for r in rows:
        if "error" in r:
            print(f"  {str(r['name'])[:21]:<22}  ERROR: {r['error']}")
            continue
        flag = "*" if r.get("cvr_is_assumption") else " "
        be = pct(r["breakeven_cvr"]) if r["breakeven_cvr"] is not None else "none"
        lift = f"{r['required_lift'] * 100:+.1f}%" if r.get("required_lift") is not None else "—"
        print(f"  {str(r['name'])[:21]:<22}{pct(r['cvr']):>8}{flag}{r['margin_per_order']:>12,.2f}{r['orders_per_100']:>8.2f}"
              f"{r['contribution_per_100']:>14,.2f}{r['delta_vs_baseline_per_100']:>+12,.2f}{be:>16}{lift:>13}")
        note = STATUS_TEXT.get(r["breakeven_status"], "")
        if note and r["breakeven_status"] != "baseline":
            print(f"  {'':<22}↳ {note}")
        if r.get("breakeven_aov_status") not in (None, "n/a"):
            if r["breakeven_aov"] is None:
                print(f"  {'':<22}↳ break-even AOV: none ({STATUS_TEXT['no_breakeven']})")
            else:
                print(f"  {'':<22}↳ AOV {money(r['aov'], cur)} vs break-even AOV {money(r['breakeven_aov'], cur)}")
    if any(r.get("cvr_is_assumption") for r in res["offers"] if "error" not in r):
        print("\n  * CVR not given for this offer: shown at today's CVR (\"if conversion does not move\"). "
              "The break-even CVR is the real decision line.")
    if b["ad_cost_per_100"] > 0 and b["ads_breakeven_cvr"] is not None:
        print(f"  Today's CVR needed just to pay for the ads: {pct(b['ads_breakeven_cvr'])}")
    w = res["winner"]
    print(f"\n  Highest contribution per 100 visits at the CVRs shown: {w}"
          + (" (uses an assumed CVR — test it)" if res["winner_uses_assumed_cvr"] else ""))


def print_experiment(res, plan, daily_visitors=None):
    if "error" in plan:
        print(f"NO EXPERIMENT: {plan['error']}")
        return
    cur = res["currency"]
    o = res["offers"][plan["offer_index"]]
    name = plan["offer"]
    be, cb = plan["breakeven_cvr"], plan["baseline_cvr"]
    print(f"### EXP-[number] · Offer test: {name} vs today\n")
    print("**Before**")
    print("- Stage: post-launch")
    base_r = res["baseline"]["return_rate"]
    if abs(o["return_rate"] - base_r) > 1e-12:
        risk = f"the return / RTO rate really moves from {pct(base_r)} to {pct(o['return_rate'])} with '{name}'"
    elif o.get("breakeven_aov") is not None:
        risk = f"enough orders change shape (threshold / bundle) to keep AOV at or above {money(o['breakeven_aov'], cur)}"
    elif plan["direction"] == "rise":
        risk = f"'{name}' lifts conversion enough to pay for what it gives away"
    else:
        risk = f"'{name}' does not cost more conversion than it earns back per order"
    print(f"- Riskiest assumption this tests: {risk}")
    if plan["direction"] == "rise":
        print(f"- Hypothesis: We believe visitors will convert at {pct(be)} or more with '{name}' "
              f"(today {pct(cb)}) because [reason from customer research].")
    else:
        print(f"- Hypothesis: We believe '{name}' keeps conversion at or above {pct(be)} (today {pct(cb)}) "
              f"while raising money per order, because [reason].")
    print(f"- Test: A/B on the same traffic. A = today's offer, B = '{name}'. One change only.")
    print(f"- Primary metric (one only): contribution per 100 visits ({cur}), read as CVR against the break-even line")
    print(f"- Guardrail metric: delivery / return rate (today {pct(res['baseline']['return_rate'])} returned) and AOV "
          f"(today {money(plan['baseline_aov'], cur)})")
    if plan["exp_calc_command"]:
        print(f"- Sample needed: run `{plan['exp_calc_command']}`")
    else:
        print("- Sample needed: break-even equals today's CVR; test on contribution per visit with Experiment Coach `calc`")
    print("- Decision rule:")
    print(f"  - Pass: if B's CVR ≥ {pct(be)} at the full sample AND the return rate does not rise → roll out '{name}'")
    print(f"  - Fail: if B's CVR < {pct(be)} → keep today's offer")
    print("  - In between (interval crosses the line): one change, rerun once")
    print(f"- Where the lines came from: offer_calc.py — break-even CVR = {pct(cb)} × {money(plan['baseline_margin_per_order'])} "
          f"÷ {money(plan['offer_margin_per_order'])} = {pct(be)}")
    if o.get("breakeven_aov") is not None:
        print(f"- Also check: AOV must stay ≥ {money(o['breakeven_aov'], cur)} (break-even AOV)")
    print("\nPrompt for Experiment Coach:")
    print(f"  \"Plan an A/B test: today's CVR {pct(cb)}, offer '{name}' needs {pct(be)} to break even "
          f"(margin per order {money(plan['baseline_margin_per_order'])} → {money(plan['offer_margin_per_order'])} {cur}). "
          "Size the sample, set the decision rule and the return-rate guardrail.\"")


# ── CLI ──────────────────────────────────────────────────────────────────────

OFFER_ALIASES = {"units": "bundle_units", "price": "bundle_price", "attach": "attach_rate",
                 "pct": "percent", "share": "qualify_share"}


def parse_offer(spec):
    """'discount percent=10% name=ten_off' → dict. First word is the type."""
    parts = spec.split()
    if not parts:
        raise ValueError("empty --offer")
    o = {"type": parts[0]}
    for p in parts[1:]:
        if "=" not in p:
            raise ValueError(f"--offer part {p!r} should be key=value")
        k, v = p.split("=", 1)
        k = OFFER_ALIASES.get(k, k)
        if k == "name":
            o[k] = v.replace("_", " ")
        elif k in RATE_KEYS_OFFER:
            o[k] = v
        else:
            o[k] = float(v)
    return o


def build_scenario(a):
    sc = {"currency": "", "baseline": {}, "offers": []}
    if a.file:
        with open(a.file, encoding="utf-8") as fh:
            sc = json.load(fh)
        sc.setdefault("baseline", {})
        sc.setdefault("offers", [])
    flags = {"price": a.price, "product_cost": a.product_cost, "shipping_cost": a.shipping_cost,
             "shipping_fee": a.shipping_fee, "payment_fee": a.payment_fee, "return_rate": a.return_rate,
             "return_cost": a.return_cost, "cvr": a.cvr, "units_per_order": a.units,
             "ad_cost_per_visit": a.ad_cost_per_visit}
    for k, v in flags.items():
        if v is not None:
            sc["baseline"][k] = v if k in RATE_KEYS_BASE else float(v)
    if a.currency:
        sc["currency"] = a.currency
    for spec in a.offer or []:
        sc["offers"].append(parse_offer(spec))
    return normalise(sc)


def add_inputs(s):
    s.add_argument("--file", help="scenario JSON (see references/formulas.md)")
    s.add_argument("--currency")
    s.add_argument("--price")
    s.add_argument("--product-cost")
    s.add_argument("--shipping-cost")
    s.add_argument("--shipping-fee", help="what the customer pays for shipping today (0 if free)")
    s.add_argument("--payment-fee", help="payment / COD fee share, e.g. 2%%")
    s.add_argument("--return-rate", help="RTO + returns share of placed orders, e.g. 20%%")
    s.add_argument("--return-cost", help="extra cost per returned order")
    s.add_argument("--cvr", help="orders ÷ visits, e.g. 2%%")
    s.add_argument("--units", help="units per order (default 1)")
    s.add_argument("--ad-cost-per-visit")
    s.add_argument("--offer", action="append", help="e.g. \"discount percent=10%%\" · \"free_shipping threshold=500 "
                   "qualify_share=40%%\" · \"bundle units=2 price=500 attach=30%%\" (+ name=, cvr=, return_rate=)")
    s.add_argument("--json", action="store_true")


def cmd_compare(a):
    res = compare(build_scenario(a))
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 1 if "error" in res else 0
    if "error" in res:
        print(f"error: {res['error']}", file=sys.stderr)
        return 1
    print_compare(res)
    return 0


def cmd_experiment(a):
    res = compare(build_scenario(a))
    plan = experiment_plan(res, a.offer_index, a.daily_visitors) if "error" not in res else {"error": res["error"]}
    if a.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 1 if "error" in plan else 0
    print_experiment(res, plan, a.daily_visitors)
    return 1 if "error" in plan else 0


# Hand-checked worked example (references/formulas.md §4)
WORKED = {
    "currency": "EGP",
    "baseline": {"price": 300, "product_cost": 120, "shipping_cost": 40, "shipping_fee": 30,
                 "payment_fee": 0.02, "return_rate": 0.20, "return_cost": 25, "cvr": 0.02,
                 "units_per_order": 1, "ad_cost_per_visit": 1.5},
    "offers": [
        {"name": "10% off", "type": "discount", "percent": 0.10},
        {"name": "Free shipping over 500", "type": "free_shipping", "threshold": 500, "qualify_share": 0.40},
        {"name": "2 for 500", "type": "bundle", "bundle_units": 2, "bundle_price": 500, "attach_rate": 0.30},
    ],
}


def cmd_selftest(_):
    checks = 0

    def close(x, y, tol=1e-9):
        nonlocal checks
        checks += 1
        assert abs(x - y) <= tol, (x, y)

    r = compare(WORKED)
    b, d, fs, bu = r["baseline"], r["offers"][0], r["offers"][1], r["offers"][2]
    # baseline: 0.8 × (330 × 0.98 − 120) − 40 − 0.2 × 25 = 117.72
    close(b["margin_per_order"], 117.72)
    close(b["contribution_per_100"], 2 * 117.72 - 150)          # 85.44
    # 10% off: 0.8 × (300 × 0.98 − 120) − 45 = 94.20 ; c* = 0.02 × 117.72 ÷ 94.2
    close(d["margin_per_order"], 94.2)
    close(d["breakeven_cvr"], 0.02 * 117.72 / 94.2)
    # free shipping ≥ 500: qualifying = 2 units, value 600, fee 0 → 0.8 × (588 − 240) − 45 = 233.40
    close(fs["margin_per_order"], 0.4 * 233.4 + 0.6 * 117.72)  # 163.992
    # bundle: 0.8 × (530 × 0.98 − 240) − 45 = 178.52 ; mix 0.3/0.7
    close(bu["margin_per_order"], 0.3 * 178.52 + 0.7 * 117.72)  # 135.96
    # break-even AOV bundle: ((117.72 + 45) / 0.8 − 30 × 0.98) / (0.98 − 156/360) = 318.2926…
    close(bu["breakeven_aov"], (203.4 - 29.4) / (0.98 - 156 / 360))
    # zero / negative margin → no break-even, no division by zero
    z = compare({"baseline": dict(WORKED["baseline"]), "offers": [{"type": "discount", "percent": 0.6}]})
    assert z["offers"][0]["breakeven_status"] == "no_breakeven" and z["offers"][0]["breakeven_cvr"] is None
    checks += 1
    # bad input → error object
    assert "error" in compare({"baseline": {"price": 0}, "offers": [{"type": "discount", "percent": 0.1}]})
    checks += 1
    assert "error" in compare({"baseline": dict(WORKED["baseline"], cvr=0), "offers": [{"type": "discount", "percent": 0.1}]})
    checks += 1
    print(f"selftest: {checks} checks passed")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Compare offers by contribution per 100 visits.",
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("compare", help="compare offers per 100 visits")
    add_inputs(s)
    s.set_defaults(fn=cmd_compare)
    s = sub.add_parser("experiment", help="ready Experiment Coach card + exp_calc command")
    add_inputs(s)
    s.add_argument("--offer-index", type=int, help="0-based offer to test (default: lowest break-even lift)")
    s.add_argument("--daily-visitors", type=float)
    s.set_defaults(fn=cmd_experiment)
    s = sub.add_parser("selftest", help="run built-in checks")
    s.set_defaults(fn=cmd_selftest)
    a = p.parse_args(argv)
    try:
        return a.fn(a)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
