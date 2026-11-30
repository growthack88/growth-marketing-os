#!/usr/bin/env python3
"""MENA Ads calculator — the numbers behind every scale / hold / kill call.

Standard library only. Works anywhere Python 3.8+ runs (Claude Code, Codex,
Gemini CLI, a terminal, or a code-interpreter sandbox in ChatGPT/Claude.ai).

Commands
  breakeven  Break-even ROAS / CPA from unit economics (COD-aware)
  cod        Real ROAS / CPA after confirmation + delivery, RTO tax, break-even delivery rate
  learning   Minimum daily budget to exit the learning phase per platform
  verdict    SCALE / HOLD / REDUCE / PAUSE (+ REFRESH) call for one campaign or ad set
  vat        Ad spend including platform VAT by country
  split      Split a monthly budget across funnel stages and platforms
  decide     scale / hold / investigate / stop per campaign from a CSV (delivered-order basis when available)
  reconcile  Platform purchases vs store placed/confirmed/delivered/returned per campaign: real CPA, real ROAS, gap %
  selftest   Run the built-in hand-checked cases

Examples
  python3 ads_calc.py breakeven --price 499 --cogs 150 --shipping 45 --fees 3 --confirm 0.85 --deliver 0.78 --return-cost 30
  python3 ads_calc.py cod --spend 20000 --orders 400 --aov 499 --confirm 0.85 --deliver 0.78 \
      --cogs 150 --ship-out 45 --return-cost 30
  python3 ads_calc.py learning --platform meta --cpa 120
  python3 ads_calc.py verdict --spend 3000 --conversions 4 --target-cpa 400 --days 5
  python3 ads_calc.py vat --budget 10000 --country SA
  python3 ads_calc.py split --budget 30000 --goal sales --market KSA
  python3 ads_calc.py decide --csv ../examples/demo-campaigns.csv --price 499 --cogs 150 --shipping 45 \
      --fees 3 --confirm 0.85 --deliver 0.78 --return-cost 30
  python3 ads_calc.py reconcile --csv ../examples/demo-reconcile.csv

Add --json to any command for machine-readable output.
"""
import argparse
import csv
import os
import json
import sys

# Learning-phase rules of thumb (events per optimisation unit per 7 days).
# Platforms change these — verify in the platform's help centre.
LEARNING = {
    "meta": {"events": 50, "window_days": 7, "unit": "ad set",
             "note": "~50 optimisation events per ad set within 7 days of the last significant edit"},
    "tiktok": {"events": 50, "window_days": 7, "unit": "ad group",
               "note": "~50 conversions per ad group within 7 days; TikTok also advises budget well above target CPA"},
    "snap": {"events": 50, "window_days": 7, "unit": "ad squad",
             "note": "~50 conversions per ad squad per week for goal-based bidding to stabilise"},
    "google": {"events": 30, "window_days": 30, "unit": "campaign",
               "note": "tCPA works best with ~30+ conversions in 30 days (tROAS ~50); learning lasts ~7 days or ~3 conversion cycles"},
}

# VAT charged on ad spend by country — verify current rates before quoting.
VAT = {"SA": 0.15, "AE": 0.05, "EG": 0.14, "BH": 0.10, "OM": 0.05,
       "QA": 0.0, "KW": 0.0, "JO": 0.16, "MA": 0.20}
COUNTRY_NAMES = {"SA": "Saudi Arabia", "AE": "UAE", "EG": "Egypt", "BH": "Bahrain",
                 "OM": "Oman", "QA": "Qatar", "KW": "Kuwait", "JO": "Jordan", "MA": "Morocco"}

# Starting platform mixes by goal and market (share of the paid budget).
# These are starting hypotheses for a new plan, not benchmarks.
MIX = {
    ("sales", "KSA"): {"Meta": 0.30, "Snapchat": 0.25, "TikTok": 0.20, "Google": 0.25},
    ("sales", "UAE"): {"Meta": 0.40, "Google": 0.35, "TikTok": 0.15, "Snapchat": 0.10},
    ("sales", "EGYPT"): {"Meta": 0.55, "TikTok": 0.25, "Google": 0.20},
    ("sales", "GCC"): {"Meta": 0.35, "Google": 0.30, "Snapchat": 0.20, "TikTok": 0.15},
    ("leads", "KSA"): {"Meta": 0.35, "Google": 0.35, "Snapchat": 0.15, "TikTok": 0.15},
    ("leads", "UAE"): {"Google": 0.45, "Meta": 0.40, "LinkedIn": 0.15},
    ("leads", "EGYPT"): {"Meta": 0.55, "Google": 0.35, "TikTok": 0.10},
    ("leads", "GCC"): {"Google": 0.40, "Meta": 0.40, "Snapchat": 0.10, "TikTok": 0.10},
    ("b2b", "ANY"): {"LinkedIn": 0.45, "Google": 0.40, "Meta": 0.15},
    ("app", "ANY"): {"Meta": 0.35, "Google App Campaigns": 0.30, "TikTok": 0.20, "Snapchat": 0.15},
}
FUNNEL = {"sales": (0.30, 0.25, 0.45), "leads": (0.30, 0.25, 0.45),
          "b2b": (0.35, 0.30, 0.35), "app": (0.50, 0.20, 0.30), "awareness": (0.70, 0.20, 0.10)}


def pct(x):
    return f"{x * 100:.1f}%"


def money(x):
    return f"{x:,.2f}"


def out(args, data, lines):
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print("\n".join(lines))


def rate(value, name, small=False):
    """Accept 0.78 or 78 for 78%.

    small=True is for parameters that are normally a few percent (fees, margins,
    CTR drops): there, 1 means 1%, not 100%.
    """
    if value is None:
        return None
    if value > 1 or (small and value == 1):
        value = value / 100.0
    if not 0 < value <= 1:
        sys.exit(f"{name} must be between 0 and 1 (or 0-100 as a percentage)")
    return value


def cmd_breakeven(a):
    fees = rate(a.fees, "fees", small=True) if a.fees else 0.0
    c = rate(a.confirm, "confirm") if a.confirm else 1.0
    d = rate(a.deliver, "deliver") if a.deliver else 1.0
    cash_rate = c * d  # share of PLACED orders that become cash
    margin_per_delivered = a.price - a.cogs - a.shipping - a.other - a.price * fees
    if margin_per_delivered <= 0:
        sys.exit("Unit margin is zero or negative before ads: fix price/costs first; no ROAS can save it.")
    # Unconfirmed orders are never shipped (no cost). Confirmed-but-failed ones cost shipping out + return.
    rto_cost_per_placed = c * (1 - d) * (a.shipping + a.return_cost)
    profit_per_placed = cash_rate * margin_per_delivered - rto_cost_per_placed
    if profit_per_placed <= 0:
        sys.exit(f"At {pct(c)} confirmation x {pct(d)} delivery, each placed order loses money before ads: fix ops first.")
    be_cpa_placed = profit_per_placed
    be_cpa_delivered = profit_per_placed / cash_rate
    be_roas_platform = a.price / be_cpa_placed  # platforms count placed orders at full price
    be_roas_real = (a.price * cash_rate) / be_cpa_placed
    target_cpa = be_cpa_placed / 1.2  # 20% safety buffer: the default working target
    data = {
        "cash_rate_of_placed_orders": round(cash_rate, 4),
        "margin_per_delivered_order": round(margin_per_delivered, 2),
        "profit_per_placed_order_before_ads": round(profit_per_placed, 2),
        "breakeven_cpa_per_placed_order": round(be_cpa_placed, 2),
        "breakeven_cpa_per_delivered_order": round(be_cpa_delivered, 2),
        "breakeven_platform_roas": round(be_roas_platform, 2),
        "breakeven_real_roas": round(be_roas_real, 2),
        "suggested_target_cpa_placed": round(target_cpa, 2),
        "suggested_target_platform_roas": round(a.price / target_cpa, 2),
    }
    lines = [
        "BREAK-EVEN",
        f"  Margin per delivered order ........ {money(margin_per_delivered)}",
        f"  Placed orders that become cash .... {pct(cash_rate)}  (confirm {pct(c)} x deliver {pct(d)})",
        f"  Profit per PLACED order before ads  {money(profit_per_placed)}",
        f"  Break-even CPA (placed order) ..... {money(be_cpa_placed)}",
        f"  Break-even CPA (delivered order) .. {money(be_cpa_delivered)}",
        f"  Break-even ROAS as platforms show it (placed revenue) ... {be_roas_platform:.2f}",
        f"  Break-even REAL ROAS (delivered revenue) ............... {be_roas_real:.2f}",
        f"  Suggested working target (break-even / 1.2): CPA <= {money(target_cpa)} "
        f"-> platform ROAS >= {a.price / target_cpa:.2f}",
    ]
    target_margin = rate(a.target_margin, "target-margin", small=True) if a.target_margin else None
    if target_margin:
        tm_cpa = be_cpa_placed - a.price * cash_rate * target_margin
        if tm_cpa <= 0:
            lines.append(f"  A {pct(target_margin)} net margin on delivered revenue is not reachable with paid traffic.")
            data["target_cpa_placed"] = None
        else:
            data["target_cpa_placed"] = round(tm_cpa, 2)
            data["target_platform_roas"] = round(a.price / tm_cpa, 2)
            lines.append(f"  For {pct(target_margin)} net margin on delivered revenue: CPA <= {money(tm_cpa)} "
                         f"-> platform ROAS >= {a.price / tm_cpa:.2f}")
    lines.append("  Use the suggested target as --target-cpa in `verdict`. Below break-even, every sale loses money.")
    out(a, data, lines)


def cmd_cod(a):
    c = rate(a.confirm, "confirm")
    d = rate(a.deliver, "deliver")
    confirmed = a.orders * c
    delivered = confirmed * d
    failed = confirmed - delivered
    placed_rev = a.orders * a.aov
    real_rev = delivered * a.aov
    platform_roas = placed_rev / a.spend if a.spend else 0
    real_roas = real_rev / a.spend if a.spend else 0
    platform_cpa = a.spend / a.orders if a.orders else 0
    real_cpa = a.spend / delivered if delivered else float("inf")
    rto_tax = failed * (a.ship_out + a.return_cost)
    data = {"confirmed": round(confirmed, 1), "delivered": round(delivered, 1), "failed": round(failed, 1),
            "platform_roas": round(platform_roas, 2), "real_roas": round(real_roas, 2),
            "platform_cpa": round(platform_cpa, 2), "real_cpa": round(real_cpa, 2),
            "rto_tax": round(rto_tax, 2), "end_to_end_rate": round(c * d, 4)}
    lines = [
        "COD REAL ECONOMICS",
        f"  Orders placed {a.orders:,.0f} → confirmed {confirmed:,.0f} ({pct(c)}) → delivered {delivered:,.0f} ({pct(d)})",
        f"  End-to-end: {pct(c * d)} of placed orders become cash",
        f"  ROAS   platform {platform_roas:.2f}  →  REAL {real_roas:.2f}",
        f"  CPA    platform {money(platform_cpa)}  →  REAL {money(real_cpa)} per delivered order",
        f"  RTO tax (shipping out + return on {failed:,.0f} failed) ........ {money(rto_tax)}",
    ]
    if a.cogs is not None:
        fees = rate(a.fees, "fees", small=True) if a.fees else 0.0
        margin = a.aov - a.cogs - a.ship_out - a.other - a.aov * fees
        profit = delivered * margin - rto_tax - a.spend
        data["net_profit"] = round(profit, 2)
        lines.append(f"  Net profit after ads + RTO ......... {money(profit)}")
        # Break-even delivery rate: delivered margin covers failed-order cost and ad spend per confirmed order.
        spend_per_confirmed = a.spend / confirmed if confirmed else 0
        denom = margin + a.ship_out + a.return_cost
        be_dr = (a.ship_out + a.return_cost + spend_per_confirmed) / denom if denom > 0 else None
        if be_dr is not None:
            data["breakeven_delivery_rate"] = round(be_dr, 4)
            verdict = ("delivery economics allow scaling (now run `verdict` per campaign and check tracking)"
                       if d > be_dr + 0.05 else
                       ("HOLD: delivery barely covers costs, fix delivery first" if d >= be_dr
                        else "STOP SCALING: losing money per order"))
            data["delivery_verdict"] = verdict
            lines.append(f"  Break-even delivery rate at this spend: {pct(min(be_dr, 1))}  (now {pct(d)}) → {verdict}")
    lines.append("  Optimise and report on delivered orders. Placed-order ROAS is a forecast, not revenue.")
    out(a, data, lines)


def cmd_learning(a):
    rule = LEARNING[a.platform]
    events_per_day = rule["events"] / rule["window_days"]
    daily = events_per_day * a.cpa
    data = {"platform": a.platform, "unit": rule["unit"], "min_daily_budget": round(daily, 2),
            "comfortable_daily_budget": round(daily * 1.3, 2), "rule": rule["note"]}
    lines = [
        f"LEARNING PHASE — {a.platform}",
        f"  Rule: {rule['note']} (verify — platforms change this)",
        f"  At CPA {money(a.cpa)}: minimum ≈ {money(daily)}/day per {rule['unit']}",
        f"  Comfortable (+30% buffer) ≈ {money(daily * 1.3)}/day",
        "  If the budget can't reach this: optimise for a higher-volume event (AddToCart / InitiateCheckout /",
        "  confirmed lead), consolidate ad sets, or widen the audience — don't fragment.",
    ]
    out(a, data, lines)


def cmd_verdict(a):
    t = a.target_cpa
    n = a.conversions
    cpa = a.spend / n if n else None
    reasons = []
    if n == 0 and a.spend >= 3 * t:
        call = "PAUSE"
        reasons.append(f"Spent {a.spend / t:.1f}x target CPA with zero conversions (rule: 0 conv after 3x target CPA -> pause).")
    elif cpa is not None and n >= 20 and cpa > 2 * t:
        call = "PAUSE"
        reasons.append(f"CPA {money(cpa)} is {cpa / t:.2f}x target on {n:.0f} conversions (rule: >2x target with 20+ conv -> pause).")
    elif cpa is not None and a.spend >= 3 * t and cpa > 2 * t:
        call = "PAUSE"
        reasons.append(f"Spent {a.spend / t:.1f}x target CPA and CPA is {cpa / t:.2f}x target "
                       "(rule: 3x target spent without getting near target -> pause, unless still inside the conversion-lag window).")
    elif cpa is not None and a.spend >= 3 * t and cpa > 1.5 * t:
        call = "REDUCE"
        reasons.append(f"Spent {a.spend / t:.1f}x target CPA at {cpa / t:.2f}x target. Cut ~20% and fix the weakest layer; "
                       "pause if it doesn't recover within 3-5 days.")
    elif a.spend < 3 * t and n < 10:
        call = "NOT ENOUGH DATA"
        reasons.append(f"Only {a.spend / t:.1f}x target CPA spent and {n:.0f} conversions (need 3x spend or 10 conv). "
                       "Don't edit; edits reset learning.")
    elif a.days < 7 or n < 30:
        call = "HOLD"
        reasons.append(f"{a.days} days / {n:.0f} conversions: below the 7-day / 30-conversion bar for scale or cut decisions. "
                       f"Current CPA {money(cpa) if cpa else 'n/a'} vs target {money(t)}.")
    elif cpa <= 0.85 * t:
        call = "SCALE"
        reasons.append(f"CPA {money(cpa)} is {pct(1 - cpa / t)} better than target on {n:.0f} conversions.")
        reasons.append("+15-20% budget per step, one step per 72h (vertical), or duplicate into a new campaign/geo "
                       "(horizontal). Roll back if CPA runs >20% over target for 3 days.")
    elif cpa <= 1.15 * t:
        call = "HOLD"
        reasons.append(f"CPA {money(cpa)} is within +/-15% of target. Keep spending; add new creative angles.")
    elif cpa <= 1.25 * t:
        call = "HOLD + FIX"
        reasons.append(f"CPA {money(cpa)} is {pct(cpa / t - 1)} over target: keep the budget, fix the weakest layer "
                       "(creative/landing page/offer), re-check in 3-5 days.")
    elif cpa <= 2 * t:
        call = "REDUCE"
        reasons.append(f"CPA {money(cpa)} is {pct(cpa / t - 1)} over target on {n:.0f} conversions. Cut budget ~20% and "
                       "diagnose the broken layer (signal -> auction -> hook/CTR -> landing page -> post-conversion).")
    else:
        call = "PAUSE"
        reasons.append(f"CPA {money(cpa)} is {cpa / t:.2f}x target. Pause (don't delete) and rebuild the angle/offer.")
    if a.frequency and a.ctr_drop is not None:
        drop = rate(a.ctr_drop, "ctr-drop") if a.ctr_drop else 0
        if a.frequency >= 3 and drop >= 0.2:
            reasons.append(f"Fatigue: frequency {a.frequency:.1f} with CTR down {pct(drop)} → REFRESH creative "
                           "(new angle, not a new font).")
            if call in ("HOLD", "SCALE", "NOT ENOUGH DATA"):
                call += " + REFRESH"
    data = {"verdict": call, "cpa": round(cpa, 2) if cpa else None, "target_cpa": t, "reasons": reasons}
    lines = [f"VERDICT: {call}"] + [f"  - {r}" for r in reasons]
    out(a, data, lines)


def cmd_vat(a):
    code = a.country.upper()
    if code not in VAT:
        sys.exit(f"Unknown country {code}. Known: {', '.join(sorted(VAT))}")
    v = VAT[code]
    total = a.budget * (1 + v)
    data = {"country": COUNTRY_NAMES[code], "vat_rate": v, "budget_ex_vat": a.budget, "total_inc_vat": round(total, 2)}
    lines = [f"VAT — {COUNTRY_NAMES[code]} ({pct(v)}, verify current rate)",
             f"  Media budget {money(a.budget)} → invoice ≈ {money(total)} incl. VAT",
             "  State in every plan whether CPA/ROAS targets are ex- or incl. VAT."]
    out(a, data, lines)


def cmd_split(a):
    goal = a.goal.lower()
    market = a.market.upper()
    mix = MIX.get((goal, market)) or MIX.get((goal, "ANY")) or MIX.get((goal, "GCC")) or MIX[("sales", "GCC")]
    top, mid, bottom = FUNNEL.get(goal, FUNNEL["sales"])
    test = a.budget * 0.10
    core = a.budget - test
    data = {"goal": goal, "market": market, "test_budget": round(test, 2),
            "platforms": {p: round(core * s, 2) for p, s in mix.items()},
            "funnel": {"prospecting": round(core * top, 2), "consideration": round(core * mid, 2),
                       "conversion_retargeting": round(core * bottom, 2)}}
    lines = [f"BUDGET SPLIT — {goal} / {market} — {money(a.budget)} per month (starting hypothesis, not a benchmark)",
             f"  10% test budget (new platform / angle) ... {money(test)}"]
    for p, s in mix.items():
        lines.append(f"  {p:<24} {pct(s):>6}  {money(core * s)}")
    lines += [f"  Funnel: prospecting {pct(top)} · consideration {pct(mid)} · conversion/retargeting {pct(bottom)}",
              "  Re-weight after 2-4 weeks toward the platform with the best REAL CPA, never by CPM."]
    out(a, data, lines)


# ---------------------------------------------------------------------------
# v2 — decide / reconcile / selftest
# ---------------------------------------------------------------------------
# Decision thresholds mirror references/budget-scaling.md §3 and references/decision-rules.md.
# They are practitioner heuristics, not platform law: recalibrate on the account's own 90-day baseline.
SCALE_BETTER = 0.85      # cost per result at or below 85% of target -> scale candidate
HOLD_BAND = 1.15         # within +/-15% of target -> hold
FIX_BAND = 1.25          # 15-25% over target -> hold + fix
STOP_RATIO = 2.0         # more than 2x target -> stop (with enough evidence)
MIN_SCALE_CONV = 30      # conversions needed before a scale call
MIN_STOP_CONV = 20       # conversions needed before a stop call on CPA alone
MIN_DATA_CONV = 10       # below this and below 3x target spend: not enough data
MIN_DAYS = 7             # days since launch / last significant edit before scale or cut
FATIGUE_FREQ = 3.0       # 7-day frequency at which a CTR drop reads as fatigue
FATIGUE_DROP = 0.20      # CTR (or hook rate) down 20%+ vs the previous period
DELIVERY_GAP = 0.85      # delivered share below 85% of the expected share -> delivery flag
TRACKING_GAP = 0.20      # platform vs store placed orders differ by more than 20% -> signal problem

DECIDE_REQUIRED = ("campaign", "spend", "platform_purchases")
DECIDE_OPTIONAL = ("delivered_orders", "returned_orders", "revenue_delivered", "frequency", "ctr_now",
                   "ctr_prev", "hook_rate_now", "hook_rate_prev", "days_live", "target_cpa", "target_cpa_delivered")
RECONCILE_REQUIRED = ("campaign", "spend", "platform_purchases", "placed", "confirmed", "delivered")
RECONCILE_OPTIONAL = ("returned", "revenue_delivered", "platform_revenue")


def read_csv_rows(path, required):
    """Read a CSV; lines starting with # are comments (e.g. the DEMO DATA header). Header names are case-insensitive."""
    if not os.path.exists(path):
        raise ValueError(f"CSV not found: {path}")
    with open(path, encoding="utf-8-sig", newline="") as fh:
        lines = [ln for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
    reader = csv.DictReader(lines)
    if not reader.fieldnames:
        raise ValueError("CSV has no header row")
    rows = []
    for raw in reader:
        rows.append({(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()})
    if not rows:
        raise ValueError("CSV has a header but no rows")
    missing = [c for c in required if c not in rows[0]]
    if missing:
        raise ValueError(f"CSV is missing required column(s): {', '.join(missing)}")
    return rows


def cell(row, key, line):
    """Blank -> None. Accepts 1,200 and 2.1%. Negative numbers are rejected."""
    v = row.get(key, "")
    if v is None or v == "":
        return None
    try:
        x = float(v.replace(",", "").replace("%", ""))
    except ValueError:
        raise ValueError(f"row {line} ({row.get('campaign', '?')}): {key} = '{v}' is not a number")
    if x < 0:
        raise ValueError(f"row {line} ({row.get('campaign', '?')}): {key} cannot be negative")
    return x


def economics_targets(price, cogs, shipping=0.0, fees=0.0, other=0.0, confirm=None, deliver=None, return_cost=0.0):
    """Same maths as `breakeven`, as a function. Returns break-even and working targets (break-even / 1.2)."""
    fees = rate(fees, "fees", small=True) if fees else 0.0
    c = rate(confirm, "confirm") if confirm else 1.0
    d = rate(deliver, "deliver") if deliver else 1.0
    cash = c * d
    margin = price - cogs - shipping - other - price * fees
    if margin <= 0:
        raise ValueError("Unit margin is zero or negative before ads: no CPA target exists.")
    profit_placed = cash * margin - c * (1 - d) * (shipping + return_cost)
    if profit_placed <= 0:
        raise ValueError("Each placed order loses money before ads at these confirmation/delivery rates.")
    return {"cash_rate": round(cash, 4), "breakeven_cpa_placed": round(profit_placed, 2),
            "breakeven_cpa_delivered": round(profit_placed / cash, 2),
            "target_cpa_placed": round(profit_placed / 1.2, 2),
            "target_cpa_delivered": round(profit_placed / cash / 1.2, 2),
            "source": "break-even / 1.2 from the economics flags"}


def _brief(kind, target, basis):
    goal = (f"real CPA <= {money(target)} per delivered order after 7 days" if basis == "delivered"
            else f"CPA <= {money(target)} per platform purchase, then confirm on delivered orders")
    briefs = {
        "scale": {"why": "Scaling raises frequency; prepare the next creatives before fatigue, not after.",
                  "angle": "Keep the winning angle. Add 1 new angle from the angle matrix as a reserve.",
                  "hook": "3 new first-3-second hooks on the winning angle (different archetypes: contrast, confession, demo).",
                  "must_show": "Same offer, price and delivery terms as the winner so results stay comparable."},
        "fatigue": {"why": "Frequency is up while CTR/hook rate fell: people have seen it.",
                    "angle": "A genuinely new angle (different buying driver), not a re-edit of the tired one.",
                    "hook": "New first frame and first line; test 3 hooks.",
                    "must_show": "The product in use within 3 seconds; keep the offer that worked."},
        "delivery": {"why": "Orders are placed but not delivered: the ad may be attracting the wrong buyer or over-promising.",
                     "angle": "Expectation-setting: real size, real result, who it is NOT for.",
                     "hook": "A qualifying hook (calls out the exact buyer) instead of a curiosity hook.",
                     "must_show": "Full price incl. delivery, COD terms, delivery time, and the product as it arrives."},
        "cpa": {"why": "Cost per result is above target without a clear fatigue signal.",
                "angle": "Test 1 new angle and 1 offer change, one variable at a time.",
                "hook": "New hook on the strongest customer reason to buy (from reviews / comments / sales calls).",
                "must_show": "The page must repeat the ad's promise above the fold (ad-to-page match)."},
        "stop": {"why": "This angle/offer loses money on the evidence available.",
                 "angle": "Replace the angle or the offer entirely; do not relaunch a re-edit.",
                 "hook": "Start from the angle matrix: pick an untested driver.",
                 "must_show": "One clear claim, one proof, the price, and the COD/delivery promise."},
        "data": {"why": "Not enough evidence yet; creative changes would reset learning.",
                 "angle": "Keep the current creatives live.",
                 "hook": "Prepare (don't launch) 1 new angle so it is ready if the call turns to investigate.",
                 "must_show": "-"},
    }
    b = dict(briefs[kind])
    b["kind"] = kind
    b["format"] = "9:16 master + 4:5 cut; Arabic captions in the market's dialect"
    b["success_metric"] = goal
    return b


def decide_row(row, line=0, targets=None, platform="meta"):
    """One campaign/ad set -> scale / hold / investigate / stop, with reasons, evidence needed and the next brief."""
    targets = targets or {}
    name = row.get("campaign") or f"row {line}"
    spend = cell(row, "spend", line)
    purchases = cell(row, "platform_purchases", line)
    if spend is None or purchases is None:
        raise ValueError(f"row {line} ({name}): spend and platform_purchases are required")
    delivered = cell(row, "delivered_orders", line)
    returned = cell(row, "returned_orders", line)
    revenue = cell(row, "revenue_delivered", line)
    freq = cell(row, "frequency", line)
    ctr_now, ctr_prev = cell(row, "ctr_now", line), cell(row, "ctr_prev", line)
    hook_now, hook_prev = cell(row, "hook_rate_now", line), cell(row, "hook_rate_prev", line)
    days = cell(row, "days_live", line)
    tp = cell(row, "target_cpa", line) or targets.get("target_cpa_placed")
    td = cell(row, "target_cpa_delivered", line) or targets.get("target_cpa_delivered")
    if not tp and not td:
        raise ValueError(f"row {line} ({name}): no target. Give target_cpa in the CSV, --target-cpa, "
                         "or the economics flags (--price --cogs ...) to derive one")
    gate = tp or td
    reasons, evidence, flags = [], [], []
    platform_cpa = spend / purchases if purchases else None
    real_cpa = spend / delivered if delivered else None
    real_roas = revenue / spend if (revenue is not None and spend) else None
    delivered_share = delivered / purchases if (delivered is not None and purchases) else None
    return_rate = (returned / (delivered + returned)) if (returned is not None and delivered is not None
                                                          and delivered + returned > 0) else None
    ctr_change = (ctr_now - ctr_prev) / ctr_prev if (ctr_now is not None and ctr_prev) else None
    hook_change = (hook_now - hook_prev) / hook_prev if (hook_now is not None and hook_prev) else None

    # Signals ------------------------------------------------------------
    fatigue = False
    if freq is None or ctr_change is None:
        flags.append("fatigue not checked (needs frequency + ctr_now + ctr_prev)")
    elif freq >= FATIGUE_FREQ and -ctr_change >= FATIGUE_DROP:
        fatigue = True
        reasons.append(f"Fatigue: frequency {freq:.1f} with CTR down {pct(-ctr_change)} ({ctr_prev:g}% -> {ctr_now:g}%).")
    if hook_change is not None and -hook_change >= FATIGUE_DROP:
        fatigue = fatigue or (freq is not None and freq >= FATIGUE_FREQ)
        reasons.append(f"Hook rate down {pct(-hook_change)} ({hook_prev:g}% -> {hook_now:g}%): the first 3 seconds stopped working.")
    delivery_problem = False
    if delivered_share is not None and targets.get("cash_rate"):
        expected = targets["cash_rate"]
        if delivered_share < expected * DELIVERY_GAP:
            delivery_problem = True
            reasons.append(f"Delivered share {pct(delivered_share)} of platform purchases vs {pct(expected)} expected "
                           "from your confirmation x delivery rates.")
    if return_rate is not None:
        reasons.append(f"Return/RTO rate {pct(return_rate)} of resolved shipments ({returned:.0f} returned, {delivered:.0f} delivered).")
    if delivered is not None and purchases and delivered > purchases * 1.2:
        flags.append("store delivered more than the platform reports: the platform under-counts (CTWA/phone orders?)")

    # Basis --------------------------------------------------------------
    if delivered is not None and td:
        basis, target = "delivered", td
        cost = real_cpa if delivered else float("inf")
    else:
        basis, target = "platform", tp or td
        cost = platform_cpa if purchases else float("inf")
        if delivered is None:
            flags.append("no delivered orders: judged on platform purchases (unverified)")
        elif not td:
            flags.append("delivered orders given but no delivered-order target: pass the economics flags or target_cpa_delivered")
    ratio = cost / target if cost != float("inf") else float("inf")
    in_learning = days is not None and days < MIN_DAYS

    # Decision -----------------------------------------------------------
    brief = "cpa"
    if purchases == 0:
        if spend >= 3 * gate:
            decision = "stop"
            reasons.insert(0, f"Spent {spend / gate:.1f}x target CPA with zero purchases (rule: 0 after 3x target -> stop).")
            evidence = ["Store orders for this campaign are also zero (rules out a tracking break)",
                        "Ads were delivering (impressions/clicks present), not stuck in review or payment failure"]
            brief = "stop"
        else:
            decision = "hold"
            reasons.insert(0, f"0 purchases on {spend / gate:.1f}x target CPA spend: not enough data yet.")
            evidence = [f"Let it reach 3x target CPA ({money(3 * gate)}) before judging; no edits meanwhile"]
            brief = "data"
    elif delivered == 0 and purchases >= MIN_DATA_CONV:
        decision = "investigate"
        reasons.insert(0, f"{purchases:.0f} platform purchases but 0 delivered: delivery data not in yet, or the orders are junk.")
        evidence = ["Order statuses for this campaign (pending / unreachable / refused / delivered)",
                    "Delivery lag: how many days from order to delivery in your store",
                    "Tracking: does the Purchase event fire on order placement or on a page reload?"]
        brief = "delivery"
    elif spend < 3 * gate and purchases < MIN_DATA_CONV:
        decision = "hold"
        reasons.insert(0, f"Only {spend / gate:.1f}x target CPA spent and {purchases:.0f} purchases "
                          f"(needs 3x spend or {MIN_DATA_CONV} purchases). Don't edit; edits reset learning.")
        evidence = [f"Wait for 3x target CPA spend ({money(3 * gate)}) or {MIN_DATA_CONV}+ purchases"]
        brief = "data"
    elif in_learning:
        if platform_cpa and platform_cpa > STOP_RATIO * (tp or gate) and spend >= 3 * gate:
            decision = "stop"
            reasons.insert(0, f"Day {days:.0f} of learning, but platform CPA {money(platform_cpa)} is "
                              f"{platform_cpa / (tp or gate):.2f}x target after {spend / gate:.1f}x target spend.")
            evidence = ["Store orders confirm the platform is not under-counting",
                        "No tracking change during the period"]
            brief = "stop"
        else:
            decision = "hold"
            reasons.insert(0, f"Day {days:.0f} since launch/last edit (< {MIN_DAYS}): learning phase. "
                              "No scale or cut yet; delivered orders also lag in the first week.")
            evidence = [f"Re-check on day {MIN_DAYS} with delivered orders for the same dates"]
            brief = "data"
    elif ratio > STOP_RATIO and (purchases >= MIN_STOP_CONV or spend >= 3 * gate):
        decision = "stop"
        unit = "delivered order" if basis == "delivered" else "purchase"
        if ratio == float("inf"):
            reasons.insert(0, f"0 delivered orders from {purchases:.0f} purchases after {spend / gate:.1f}x target spend.")
        else:
            reasons.insert(0, f"Cost per {unit} {money(cost)} is {ratio:.2f}x target {money(target)} "
                              f"on {purchases:.0f} purchases.")
        evidence = ["Store orders for this campaign confirm the platform is not under-counting (CTWA/phone orders)",
                    "The conversion-lag and delivery window have passed",
                    "Pause, don't delete: keep the learnings and the comments"]
        brief = "stop"
    elif ratio > FIX_BAND:
        decision = "investigate"
        reasons.insert(0, f"Cost per {'delivered order' if basis == 'delivered' else 'purchase'} {money(cost)} is "
                          f"{pct(ratio - 1)} over target {money(target)}. Cut ~20% while you find the broken layer.")
        evidence = ["Layer check, current vs previous period: CPM (auction), CTR/hook rate (attention), "
                    "landing-page CVR (page), confirmation + delivery rate (operations)"]
        brief = "fatigue" if fatigue else ("delivery" if delivery_problem else "cpa")
    elif ratio > HOLD_BAND:
        decision = "hold"
        reasons.insert(0, f"{pct(ratio - 1)} over target {money(target)}: keep the budget, fix the weakest layer, "
                          "re-check in 3-5 days.")
        evidence = ["Re-check in 3-5 days on the same basis"]
        brief = "fatigue" if fatigue else ("delivery" if delivery_problem else "cpa")
    elif ratio > SCALE_BETTER:
        decision = "hold"
        reasons.insert(0, f"Within +/-15% of target ({ratio:.2f}x {money(target)}). Keep spending; add new angles.")
        evidence = ["Re-check weekly; watch frequency and CTR trend"]
        brief = "fatigue" if fatigue else ("delivery" if delivery_problem else "scale")
    else:
        better = f"{pct(1 - ratio)} better than target {money(target)}"
        if purchases < MIN_SCALE_CONV:
            decision = "hold"
            reasons.insert(0, f"{better}, but only {purchases:.0f} purchases (scale needs {MIN_SCALE_CONV}+).")
            evidence = [f"Reach {MIN_SCALE_CONV}+ purchases at this cost"]
            brief = "scale"
        elif basis != "delivered":
            decision = "investigate"
            reasons.insert(0, f"Looks scalable on platform numbers ({better}), but there are no delivered orders "
                              "to confirm it. Scale calls on COD need delivered orders: capped at investigate.")
            evidence = ["Delivered (and returned) orders for this campaign, same date range: run `reconcile`",
                        "Give target_cpa_delivered or the economics flags so the delivered basis can be judged"]
            brief = "scale"
        elif days is None:
            decision = "hold"
            reasons.insert(0, f"{better} on delivered orders, but days_live is missing: can't confirm "
                              f"{MIN_DAYS}+ days at target.")
            evidence = ["Days since launch or last significant edit"]
            brief = "scale"
        elif fatigue:
            decision = "hold"
            reasons.insert(0, f"{better} on delivered orders, but the creative is tiring: refresh first, "
                              "scale after the new creatives hold the cost.")
            evidence = ["New creatives live for 3-5 days at or below target", "Frequency back under 3"]
            brief = "fatigue"
        else:
            decision = "scale"
            reasons.insert(0, f"Real CPA {money(cost)} per delivered order is {better} on {purchases:.0f} purchases "
                              f"over {days:.0f} days.")
            reasons.append("+15-20% budget per step, one step per 72 h, or duplicate into a new campaign/geo. "
                           "Roll back if real CPA runs > 20% over target for 3 days.")
            evidence = ["The same result on delivered orders for 7+ days, not one good day",
                        "No significant edit in the last 72 h",
                        "Stock and confirmation-call capacity for +15-20% more orders"]
            brief = "fatigue" if fatigue else "scale"
    if fatigue and decision in ("investigate", "stop") and "Frequency and CTR by ad" not in " ".join(evidence):
        evidence.append("Frequency and CTR by ad (not campaign) over 14 days; hook rate trend per concept")
    metrics = {"spend": spend, "platform_purchases": purchases,
               "platform_cpa": round(platform_cpa, 2) if platform_cpa else None,
               "delivered_orders": delivered, "returned_orders": returned,
               "real_cpa": round(real_cpa, 2) if real_cpa else None,
               "real_roas": round(real_roas, 2) if real_roas is not None else None,
               "delivered_share": round(delivered_share, 4) if delivered_share is not None else None,
               "return_rate": round(return_rate, 4) if return_rate is not None else None,
               "frequency": freq, "ctr_change": round(ctr_change, 4) if ctr_change is not None else None,
               "hook_rate_change": round(hook_change, 4) if hook_change is not None else None,
               "days_live": days}
    return {"campaign": name, "decision": decision, "basis": basis, "target_cpa_used": round(target, 2),
            "cost_vs_target": None if ratio == float("inf") else round(ratio, 2),
            "metrics": metrics, "reasons": reasons, "evidence_needed": evidence, "flags": flags,
            "next_brief": _brief(brief, target, basis)}


def decide_targets(a):
    if a.price is not None:
        if a.cogs is None:
            raise ValueError("--price needs --cogs to derive targets")
        t = economics_targets(a.price, a.cogs, a.shipping, a.fees, a.other, a.confirm, a.deliver, a.return_cost)
    else:
        t = {}
    if a.target_cpa:
        t["target_cpa_placed"] = a.target_cpa
        t["source"] = "--target-cpa" + (" (+ economics for delivered)" if a.price is not None else "")
    if a.target_cpa_delivered:
        t["target_cpa_delivered"] = a.target_cpa_delivered
    return t


def cmd_decide(a):
    try:
        rows = read_csv_rows(a.csv, DECIDE_REQUIRED)
        targets = decide_targets(a)
        results = [decide_row(r, i + 1, targets, a.platform) for i, r in enumerate(rows)]
    except ValueError as e:
        sys.exit(f"decide: {e}")
    summary = {k: sum(1 for r in results if r["decision"] == k) for k in ("scale", "hold", "investigate", "stop")}
    data = {"targets": targets, "summary": summary, "rows": results}
    tl = []
    if targets.get("target_cpa_placed"):
        tl.append(f"placed {money(targets['target_cpa_placed'])}")
    if targets.get("target_cpa_delivered"):
        tl.append(f"delivered {money(targets['target_cpa_delivered'])}")
    lines = [f"DECIDE — {len(results)} campaigns · target CPA {' / '.join(tl) if tl else 'per row (CSV)'}"
             + (f" · source: {targets['source']}" if targets.get("source") else ""),
             "  " + " · ".join(f"{k} {v}" for k, v in summary.items())]
    for r in results:
        m = r["metrics"]
        lines.append("")
        lines.append(f"[{r['decision'].upper()}] {r['campaign']}  (basis: {r['basis']}, target {money(r['target_cpa_used'])})")
        parts = [f"spend {money(m['spend'])}", f"platform CPA {money(m['platform_cpa']) if m['platform_cpa'] else 'n/a'}"]
        if m["real_cpa"]:
            parts.append(f"real CPA {money(m['real_cpa'])}")
        if m["real_roas"] is not None:
            parts.append(f"real ROAS {m['real_roas']:.2f}")
        lines.append("  " + " · ".join(parts))
        lines += [f"  why: {x}" for x in r["reasons"]]
        lines += [f"  evidence needed: {x}" for x in r["evidence_needed"]]
        lines += [f"  note: {x}" for x in r["flags"]]
        b = r["next_brief"]
        lines.append(f"  next brief ({b['kind']}): {b['angle']} Hook: {b['hook']} Success: {b['success_metric']}.")
    lines.append("")
    lines.append("  Thresholds are heuristics (references/decision-rules.md). Live-account changes need the owner's yes.")
    out(a, data, lines)


def reconcile_row(row, line=0, aov=None):
    name = row.get("campaign") or f"row {line}"
    spend = cell(row, "spend", line)
    p = cell(row, "platform_purchases", line)
    placed = cell(row, "placed", line)
    confirmed = cell(row, "confirmed", line)
    delivered = cell(row, "delivered", line)
    returned = cell(row, "returned", line)
    revenue = cell(row, "revenue_delivered", line)
    p_rev = cell(row, "platform_revenue", line)
    for k, v in (("spend", spend), ("platform_purchases", p), ("placed", placed), ("confirmed", confirmed),
                 ("delivered", delivered)):
        if v is None:
            raise ValueError(f"row {line} ({name}): {k} is required")
    if confirmed > placed:
        raise ValueError(f"row {line} ({name}): confirmed ({confirmed:g}) > placed ({placed:g}); check the columns")
    if delivered + (returned or 0) > confirmed:
        raise ValueError(f"row {line} ({name}): delivered + returned > confirmed; check the columns")
    if revenue is None and aov:
        revenue = delivered * aov
    flags = []
    tracking_gap = (p - placed) / placed if placed else None
    if tracking_gap is not None and abs(tracking_gap) > TRACKING_GAP:
        flags.append(f"platform vs store placed orders differ by {pct(abs(tracking_gap))} (> 20%): "
                     "fix the signal before judging this campaign")
    pending = confirmed - delivered - returned if returned is not None else None
    if pending is not None and confirmed and pending / confirmed > 0.10:
        flags.append(f"{pending:.0f} confirmed orders still in transit ({pct(pending / confirmed)}): numbers not final")
    res = {"campaign": name, "spend": spend, "platform_purchases": p, "placed": placed, "confirmed": confirmed,
           "delivered": delivered, "returned": returned, "pending": pending,
           "tracking_gap_pct": round(tracking_gap * 100, 1) if tracking_gap is not None else None,
           "confirmation_rate": round(confirmed / placed, 4) if placed else None,
           "delivery_rate": round(delivered / confirmed, 4) if confirmed else None,
           "return_rate": round(returned / (delivered + returned), 4) if (returned is not None and delivered + returned) else None,
           "platform_cpa": round(spend / p, 2) if p else None,
           "real_cpa": round(spend / delivered, 2) if delivered else None,
           "platform_roas": round(p_rev / spend, 2) if (p_rev is not None and spend) else None,
           "real_roas": round(revenue / spend, 2) if (revenue is not None and spend) else None,
           "gap_pct": round((p - delivered) / p * 100, 1) if p else None,
           "flags": flags}
    if not delivered:
        res["flags"].append("0 delivered: real CPA has no denominator")
    return res


def cmd_reconcile(a):
    try:
        rows = read_csv_rows(a.csv, RECONCILE_REQUIRED)
        results = [reconcile_row(r, i + 1, a.aov) for i, r in enumerate(rows)]
    except ValueError as e:
        sys.exit(f"reconcile: {e}")
    tot = {"campaign": "TOTAL"}
    for k in ("spend", "platform_purchases", "placed", "confirmed", "delivered"):
        tot[k] = sum(r[k] for r in results)
    rev = [r["real_roas"] * r["spend"] for r in results if r["real_roas"] is not None]
    total_row = reconcile_row({k: str(v) for k, v in tot.items()}, 0, None)
    if len(rev) == len(results):
        total_row["real_roas"] = round(sum(rev) / tot["spend"], 2) if tot["spend"] else None
    data = {"rows": results, "total": total_row}
    lines = ["RECONCILE — platform purchases vs store orders (real = delivered)",
             f"  {'campaign':<30}{'spend':>11}{'platf.':>8}{'placed':>8}{'deliv.':>8}{'track gap':>11}"
             f"{'gap':>8}{'pCPA':>9}{'realCPA':>9}{'realROAS':>9}"]

    def fmt(r):
        g = f"{r['tracking_gap_pct']:+.1f}%" if r["tracking_gap_pct"] is not None else "n/a"
        gp = f"{r['gap_pct']:.1f}%" if r["gap_pct"] is not None else "n/a"
        roas = f"{r['real_roas']:.2f}" if r["real_roas"] is not None else "n/a"
        return (f"  {r['campaign'][:29]:<30}{money(r['spend']):>11}{r['platform_purchases']:>8.0f}{r['placed']:>8.0f}"
                f"{r['delivered']:>8.0f}{g:>11}{gp:>8}"
                f"{(money(r['platform_cpa']) if r['platform_cpa'] else 'n/a'):>9}"
                f"{(money(r['real_cpa']) if r['real_cpa'] else 'n/a'):>9}"
                f"{roas:>9}")
    for r in results:
        lines.append(fmt(r))
    lines.append(fmt(total_row))
    for r in results:
        for f in r["flags"]:
            lines.append(f"  ! {r['campaign']}: {f}")
    lines += ["  track gap = (platform purchases - store placed) / placed; gap = platform purchases that never became",
              "  a delivered order. Judge and report on real CPA / real ROAS (delivered), not platform numbers."]
    out(a, data, lines)


def selftest_checks():
    """Hand-checked cases. Returns a list of (name, ok, detail)."""
    checks = []

    def eq(name, got, want, tol=0.01):
        ok = got is not None and abs(got - want) <= tol
        checks.append((name, ok, f"got {got}, want {want}"))

    # Economics of the SKILL.md example: margin 499-150-45-14.97 = 289.03; cash 0.85*0.78 = 0.663;
    # profit/placed = 0.663*289.03 - 0.85*0.22*(45+30) = 191.627 - 14.025 = 177.60; delivered 177.60/0.663 = 267.88.
    t = economics_targets(499, 150, 45, 3, 0, 0.85, 0.78, 30)
    eq("breakeven placed", t["breakeven_cpa_placed"], 177.60)
    eq("breakeven delivered", t["breakeven_cpa_delivered"], 267.88)
    eq("target delivered", t["target_cpa_delivered"], 223.23)
    # Scale: spend 9000, 60 purchases, 40 delivered -> real CPA 225... use 45 delivered -> 200 <= 0.85*250=212.5.
    r = decide_row({"campaign": "s", "spend": "9000", "platform_purchases": "60", "delivered_orders": "45",
                    "frequency": "1.8", "ctr_now": "1.5", "ctr_prev": "1.6", "days_live": "14",
                    "target_cpa": "150", "target_cpa_delivered": "250"})
    checks.append(("scale on delivered basis", r["decision"] == "scale", r["decision"]))
    eq("scale real CPA", r["metrics"]["real_cpa"], 200.0)
    # Same row without delivered data -> capped at investigate.
    r = decide_row({"campaign": "s2", "spend": "9000", "platform_purchases": "60", "frequency": "1.8",
                    "ctr_now": "1.5", "ctr_prev": "1.6", "days_live": "14", "target_cpa": "180"})
    checks.append(("scale capped without delivered", r["decision"] == "investigate", r["decision"]))
    # Stop: 0 purchases after 3x target (spend 600 >= 3*150=450).
    r = decide_row({"campaign": "z", "spend": "600", "platform_purchases": "0", "days_live": "9", "target_cpa": "150"})
    checks.append(("stop at 0 after 3x", r["decision"] == "stop", r["decision"]))
    # Learning: day 3 -> hold.
    r = decide_row({"campaign": "l", "spend": "2000", "platform_purchases": "15", "days_live": "3", "target_cpa": "150"})
    checks.append(("learning hold", r["decision"] == "hold", r["decision"]))
    # Reconcile: 100 platform, 80 placed, 68 confirmed, 50 delivered, 10 returned, spend 5000, revenue 25000.
    # tracking gap (100-80)/80 = 25%; real CPA 5000/50 = 100; real ROAS 25000/5000 = 5; gap (100-50)/100 = 50%.
    rr = reconcile_row({"campaign": "r", "spend": "5000", "platform_purchases": "100", "placed": "80",
                        "confirmed": "68", "delivered": "50", "returned": "10", "revenue_delivered": "25000"})
    eq("reconcile tracking gap", rr["tracking_gap_pct"], 25.0)
    eq("reconcile real CPA", rr["real_cpa"], 100.0)
    eq("reconcile real ROAS", rr["real_roas"], 5.0)
    eq("reconcile gap", rr["gap_pct"], 50.0)
    checks.append(("reconcile flags tracking", any("20%" in f for f in rr["flags"]), rr["flags"]))
    return checks


def cmd_selftest(a):
    checks = selftest_checks()
    bad = [c for c in checks if not c[1]]
    data = {"passed": len(checks) - len(bad), "failed": len(bad), "failures": [f"{n}: {d}" for n, _, d in bad]}
    lines = [f"SELFTEST {'OK' if not bad else 'FAILED'} — {len(checks) - len(bad)}/{len(checks)} checks"]
    lines += [f"  FAIL {n}: {d}" for n, _, d in bad]
    out(a, data, lines)
    if bad:
        sys.exit(1)



def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="machine-readable output")
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("breakeven", parents=[common], help="break-even ROAS/CPA from unit economics")
    b.add_argument("--price", type=float, required=True, help="selling price / AOV")
    b.add_argument("--cogs", type=float, required=True, help="product cost")
    b.add_argument("--shipping", type=float, default=0, help="outbound shipping per order")
    b.add_argument("--fees", type=float, default=0, help="payment/COD/platform fee as %% of price (3 or 0.03)")
    b.add_argument("--other", type=float, default=0, help="other per-order cost (packaging, call centre)")
    b.add_argument("--confirm", type=float, help="COD confirmation rate of placed orders (default 100%%)")
    b.add_argument("--deliver", type=float, help="COD delivery rate of CONFIRMED orders (default 100%%)")
    b.add_argument("--return-cost", type=float, default=0, help="extra cost per failed delivery (return leg)")
    b.add_argument("--target-margin", type=float, help="desired net margin %% after ads")

    c = sub.add_parser("cod", parents=[common], help="real ROAS/CPA after confirmation and delivery")
    c.add_argument("--spend", type=float, required=True)
    c.add_argument("--orders", type=float, required=True, help="placed orders")
    c.add_argument("--aov", type=float, required=True)
    c.add_argument("--confirm", type=float, required=True, help="confirmation rate")
    c.add_argument("--deliver", type=float, required=True, help="delivery rate of confirmed orders")
    c.add_argument("--cogs", type=float, help="product cost per order (enables profit + break-even DR)")
    c.add_argument("--ship-out", type=float, default=0, help="outbound shipping per order")
    c.add_argument("--return-cost", type=float, default=0, help="return leg + repack per failed delivery")
    c.add_argument("--fees", type=float, default=0, help="payment/COD fee as %% of AOV")
    c.add_argument("--other", type=float, default=0, help="other per-order cost (packaging, call centre)")

    l = sub.add_parser("learning", parents=[common], help="min daily budget to exit learning")
    l.add_argument("--platform", choices=sorted(LEARNING), required=True)
    l.add_argument("--cpa", type=float, required=True, help="expected CPA of the optimisation event")

    v = sub.add_parser("verdict", parents=[common], help="scale / hold / kill call")
    v.add_argument("--spend", type=float, required=True)
    v.add_argument("--conversions", type=float, required=True)
    v.add_argument("--target-cpa", type=float, required=True)
    v.add_argument("--days", type=int, default=7, help="days since launch or last significant edit")
    v.add_argument("--platform", choices=sorted(LEARNING), default="meta")
    v.add_argument("--frequency", type=float, help="7-day frequency")
    v.add_argument("--ctr-drop", type=float, help="CTR drop vs first week (20 or 0.2)")

    t = sub.add_parser("vat", parents=[common], help="spend including VAT")
    t.add_argument("--budget", type=float, required=True)
    t.add_argument("--country", required=True, help="SA, AE, EG, BH, OM, QA, KW, JO, MA")

    s = sub.add_parser("split", parents=[common], help="monthly budget split by platform and funnel")
    s.add_argument("--budget", type=float, required=True)
    s.add_argument("--goal", default="sales", choices=sorted(FUNNEL))
    s.add_argument("--market", default="GCC", help="KSA, UAE, EGYPT, GCC, ANY")

    dc = sub.add_parser("decide", parents=[common], help="scale / hold / investigate / stop per campaign from a CSV")
    dc.add_argument("--csv", required=True, help="columns: campaign, spend, platform_purchases [, delivered_orders, "
                    "returned_orders, revenue_delivered, frequency, ctr_now, ctr_prev, hook_rate_now, hook_rate_prev, "
                    "days_live, target_cpa, target_cpa_delivered]")
    dc.add_argument("--target-cpa", type=float, help="target CPA per platform purchase (placed order)")
    dc.add_argument("--target-cpa-delivered", type=float, help="target CPA per delivered order")
    dc.add_argument("--platform", choices=sorted(LEARNING), default="meta")
    dc.add_argument("--price", type=float, help="economics: selling price (derives targets = break-even / 1.2)")
    dc.add_argument("--cogs", type=float, help="economics: product cost")
    dc.add_argument("--shipping", type=float, default=0, help="economics: outbound shipping per order")
    dc.add_argument("--fees", type=float, default=0, help="economics: COD/payment fee %% of price")
    dc.add_argument("--other", type=float, default=0, help="economics: other per delivered order (fixed COD fee...)")
    dc.add_argument("--confirm", type=float, help="economics: confirmation rate of placed orders")
    dc.add_argument("--deliver", type=float, help="economics: delivery rate of confirmed orders")
    dc.add_argument("--return-cost", type=float, default=0, help="economics: return leg per failed delivery")

    rc = sub.add_parser("reconcile", parents=[common], help="platform purchases vs store orders per campaign")
    rc.add_argument("--csv", required=True, help="columns: campaign, spend, platform_purchases, placed, confirmed, "
                    "delivered [, returned, revenue_delivered, platform_revenue]")
    rc.add_argument("--aov", type=float, help="revenue per delivered order when revenue_delivered is missing")

    sub.add_parser("selftest", parents=[common], help="run the built-in hand-checked cases")

    a = p.parse_args()
    {"breakeven": cmd_breakeven, "cod": cmd_cod, "learning": cmd_learning,
     "verdict": cmd_verdict, "vat": cmd_vat, "split": cmd_split, "decide": cmd_decide,
     "reconcile": cmd_reconcile, "selftest": cmd_selftest}[a.cmd](a)


if __name__ == "__main__":
    main()
