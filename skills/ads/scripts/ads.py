#!/usr/bin/env python3
"""ads.py - the numbers and the memory behind the /ads skill.

Standard library only (Python 3.8+). It never calls an ad platform and never
stores a secret: it works on rows that Claude read through a connected source
or that the user exported, and on per-client state kept outside any repo in
$ADS_HOME (default ~/.ads).

Commands
  client      init | list | show            per-client workspace
  connection  set | table                   what /ads connect found, per source
  check       which needed sources are proven, and the export to ask for
  exports     exact export spec for one platform or source
  cod         cost per DELIVERED order and contribution margin per ad
  saas        signup -> activated -> paid by cohort, CAC and payback
  funnel      step-to-step conversion with numerator and denominator
  budget      a capped budget shift with its maths and rollback condition
  test        sample size and duration for an A/B test
  log         add | list | review           decision log

Exit codes: 0 ok, 2 answered only in part because a source is missing, 1 error.
Add --json to any command for machine-readable output.
"""
import argparse
import csv
import datetime as dt
import json
import math
import os
import statistics
import sys
from collections import defaultdict
from pathlib import Path

VERSION = "0.1.0"
MIN_RESOLVED_ORDERS = 30   # below this a delivery rate is a hint, not a fact
MIN_PAID = 10              # below this a paid rate is a hint, not a fact

# --------------------------------------------------------------------------
# Export specs: what to ask the user for when a source is not connected.
# --------------------------------------------------------------------------
EXPORTS = {
    "google": {
        "name": "Google Ads / YouTube",
        "official": "google-ads-mcp 0.0.6",
        "report": "Campaigns + Ad groups + Ads, and a separate Search terms report",
        "columns": "Day, Campaign, Campaign type, Ad group, Ad (final URL), Cost, Impr., Clicks, "
                   "Conversions, Conv. value, Conversion action, Search term (terms report)",
        "breakdown": "by day; segment by Conversion action",
        "period": "last 30 full days + the 30 days before",
    },
    "meta": {
        "name": "Meta (Facebook / Instagram)",
        "official": "Meta Ads MCP https://mcp.facebook.com/ads",
        "report": "Ads Manager > Ads level export (.csv)",
        "columns": "Day, Campaign name, Ad set name, Ad name, Ad ID, Amount spent, Impressions, Reach, "
                   "Frequency, Outbound clicks, Landing page views, Adds to cart, Checkouts initiated, "
                   "Purchases, Purchase conversion value, Website URL, Attribution setting",
        "breakdown": "by day",
        "period": "last 30 full days + the 30 days before",
    },
    "tiktok": {
        "name": "TikTok Ads",
        "official": "TikTok for Business MCP .../open_mcp/tt-ads-mcp-layer",
        "report": "Reporting > Custom report, Ad level",
        "columns": "Date, Campaign, Ad group, Ad name, Ad ID, Cost, Impressions, Clicks (destination), "
                   "2s and 6s video views, Conversions, Complete payment, Landing page URL",
        "breakdown": "by day",
        "period": "last 30 full days + the 30 days before",
    },
    "snapchat": {
        "name": "Snapchat Ads",
        "official": "Snap Ads MCP https://mcp.snapchat.com/ads (read-only)",
        "report": "Ads Manager > Ad level table export",
        "columns": "Date, Campaign, Ad set, Ad, Spend, Paid impressions, Swipe ups, 2s video views, "
                   "Purchases (pixel), Purchase value, Attribution window",
        "breakdown": "by day",
        "period": "last 30 full days + the 30 days before",
    },
    "microsoft": {
        "name": "Microsoft Advertising",
        "official": "official MCP announced; endpoint not verified - use export",
        "report": "Reports > Ad performance and Search term reports",
        "columns": "Time period, Campaign, Ad group, Final URL, Spend, Impr., Clicks, Conversions, Revenue, Search term",
        "breakdown": "by day",
        "period": "last 30 full days + the 30 days before",
    },
    "linkedin": {
        "name": "LinkedIn Ads",
        "official": "official API only - use Campaign Manager export",
        "report": "Campaign Manager > Export > Ad performance",
        "columns": "Start date (daily), Campaign group, Campaign, Creative name, Total spent, Impressions, "
                   "Clicks to landing page, Leads, Lead form opens, Conversions",
        "breakdown": "by day",
        "period": "last 60 full days",
    },
    "apple": {
        "name": "Apple Search Ads",
        "official": "official API only - use the Ads export",
        "report": "Campaigns > Search terms and Keywords reports",
        "columns": "Date, Campaign, Ad group, Keyword, Search term, Spend, Impressions, Taps, Installs (tap-through), "
                   "New downloads, Redownloads",
        "breakdown": "by day",
        "period": "last 30 full days + the 30 days before",
    },
    "amazon": {
        "name": "Amazon Ads",
        "official": "official MCP in open beta for API partners only - use export otherwise",
        "report": "Sponsored Products > Search term and Advertised product reports",
        "columns": "Date, Campaign, Ad group, Advertised ASIN, Customer search term, Spend, Impressions, Clicks, "
                   "7-day total orders, 7-day total sales",
        "breakdown": "by day",
        "period": "last 30 full days + the 30 days before",
    },
    "pinterest": {
        "name": "Pinterest Ads",
        "official": "official MCP for approved partners only - use export",
        "report": "Ads > Reporting, Pin promotion level",
        "columns": "Date, Campaign, Ad group, Ad name, Spend, Impressions, Outbound clicks, Checkouts, "
                   "Checkout value, Destination URL",
        "breakdown": "by day",
        "period": "last 30 full days + the 30 days before",
    },
    "reddit": {
        "name": "Reddit Ads",
        "official": "official API only - use the dashboard export",
        "report": "Dashboard > Ads tab export",
        "columns": "Date, Campaign, Ad group, Ad name, Spend, Impressions, Clicks, Purchases, Purchase value, URL",
        "breakdown": "by day",
        "period": "last 30 full days + the 30 days before",
    },
    "x": {
        "name": "X Ads",
        "official": "X Ads MCP https://ads-api.x.com/mcp (scope ads.read)",
        "report": "Ads Manager > Ads level export",
        "columns": "Time (day), Campaign, Ad group, Ad name, Spend, Impressions, Link clicks, Purchases, Sale amount, Website URL",
        "breakdown": "by day",
        "period": "last 30 full days + the 30 days before",
    },
    "ga4": {
        "name": "GA4",
        "official": "analytics-mcp 1.1.0 (read-only)",
        "report": "Explore > Free form, session scope",
        "columns": "Date, Session source / medium, Session campaign, Session manual ad content, Landing page, "
                   "Device category, Sessions, Engaged sessions, Key events (by name), Purchase revenue",
        "breakdown": "by day",
        "period": "same period as the ad data",
    },
    "store": {
        "name": "Store orders (Shopify / WooCommerce / Salla / Zid / sheet)",
        "official": "store connector or admin export",
        "report": "Orders export, one row per order, with the final shipping status",
        "columns": "order_id, created_at, ad_id or utm_content, utm_campaign, utm_source, status "
                   "(delivered / returned / cancelled / unconfirmed / in_transit), revenue, discount, cogs, "
                   "shipping_cost, return_cost",
        "breakdown": "one row per order",
        "period": "orders created in the ad period, exported after their delivery window has closed",
    },
    "subscriptions": {
        "name": "Sign-ups and subscriptions (app database / Stripe / PostHog)",
        "official": "database query, Stripe connector or PostHog",
        "report": "One row per user who signed up in the period",
        "columns": "user_id, signup_date, campaign (first-touch utm_campaign), activated_at (first valuable use), "
                   "paid_at (first payment), mrr, churned_at",
        "breakdown": "one row per user",
        "period": "at least the last 3 full months of sign-up cohorts",
    },
    "crm": {
        "name": "CRM (leads to revenue)",
        "official": "CRM connector or export",
        "report": "Leads export with stage dates",
        "columns": "lead_id, created_at, utm_campaign, utm_content, first_response_at, qualified_at, booked_at, "
                   "showed_at, won_at, revenue",
        "breakdown": "one row per lead",
        "period": "leads created in the ad period, exported after a full sales cycle",
    },
}

# What each business model needs before a business decision is possible.
NEEDS = {
    "cod": ["ads_platform", "store"],
    "ecommerce": ["ads_platform", "store"],
    "saas": ["ads_platform", "subscriptions"],
    "edtech": ["ads_platform", "subscriptions"],
    "app": ["ads_platform", "subscriptions"],
    "leadgen": ["ads_platform", "crm"],
}
AD_PLATFORMS = ["google", "meta", "tiktok", "snapchat", "microsoft", "linkedin", "apple",
                "amazon", "pinterest", "reddit", "x"]


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def ads_home():
    return Path(os.environ.get("ADS_HOME", str(Path.home() / ".ads")))


def client_dir(slug):
    return ads_home() / "clients" / slug


def fail(msg, code=1):
    print("error: " + msg, file=sys.stderr)
    sys.exit(code)


def read_csv(path):
    p = Path(path)
    if not p.is_file():
        fail("file not found: %s" % path)
    with p.open(newline="", encoding="utf-8-sig") as fh:
        return [{(k or "").strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(fh)]


def num(v, default=0.0):
    try:
        return float(str(v).replace(",", "")) if str(v).strip() != "" else default
    except ValueError:
        return default


def ratio(n, d):
    """A rate that always carries its numerator and denominator."""
    return {"num": n, "den": d, "rate": (n / d) if d else None}


def pct(r):
    return "n/a" if r["rate"] is None else "%.1f%% (%s/%s)" % (r["rate"] * 100, fmt(r["num"]), fmt(r["den"]))


def fmt(x):
    if x is None:
        return "n/a"
    if isinstance(x, float) and not x.is_integer():
        return "{:,.2f}".format(x)
    return "{:,}".format(int(x))


def wilson(n, d, z=1.96):
    """95% interval for a proportion; honest about small samples."""
    if not d:
        return None
    p = n / d
    den = 1 + z * z / d
    centre = (p + z * z / (2 * d)) / den
    half = z * math.sqrt(p * (1 - p) / d + z * z / (4 * d * d)) / den
    return [max(0.0, centre - half), min(1.0, centre + half)]


def demo_label(*paths):
    """Fixtures carry a _DEMO_DATA marker so a demo result can never pass as real."""
    for p in paths:
        if p and (Path(p).parent / "_DEMO_DATA").exists():
            return "DEMO DATA - invented for testing, not a real account"
    return None


def emit(args, payload, text):
    if getattr(args, "json", False):
        print(json.dumps(payload, ensure_ascii=False, indent=2, default=str))
    else:
        if payload.get("data_label"):
            print("!! " + payload["data_label"] + "\n")
        print(text)


def parse_date(s):
    return dt.date.fromisoformat(s[:10]) if s else None


# --------------------------------------------------------------------------
# client / connection / check / exports
# --------------------------------------------------------------------------
def cmd_client(args):
    if args.action == "list":
        root = ads_home() / "clients"
        slugs = sorted(p.name for p in root.iterdir() if (p / "client.json").exists()) if root.exists() else []
        return emit(args, {"clients": slugs, "ads_home": str(ads_home())},
                    "\n".join(slugs) if slugs else "no clients yet in %s" % root)
    if not args.slug:
        fail("--slug is required")
    d = client_dir(args.slug)
    f = d / "client.json"
    if args.action == "init":
        if f.exists():
            fail("client already exists: %s" % f)
        for sub in ("evidence", "exports"):
            (d / sub).mkdir(parents=True, exist_ok=True)
        data = {
            "slug": args.slug,
            "name": args.name or args.slug,
            "business_model": args.model,
            "currency": args.currency,
            "timezone": args.timezone,
            "markets": [],
            "platforms": [],
            "unit_costs": {"note": "fill what is known; leave null when unknown and say so in the report",
                           "cogs_per_order": None, "shipping_cost": None, "return_cost": None,
                           "gross_margin_pct": None},
            "success_metric": None,
            "created": dt.date.today().isoformat(),
        }
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (d / "connections.json").write_text("{}\n", encoding="utf-8")
        return emit(args, {"created": str(f)}, "created %s\nno secrets go in this folder: ids and settings only" % f)
    if not f.exists():
        fail("unknown client '%s' - run: ads.py client init --slug %s --model <model>" % (args.slug, args.slug))
    data = json.loads(f.read_text(encoding="utf-8"))
    emit(args, data, json.dumps(data, ensure_ascii=False, indent=2))


def load_connections(slug):
    f = client_dir(slug) / "connections.json"
    if not f.exists():
        fail("unknown client '%s' - run: ads.py client init --slug %s --model <model>" % (slug, slug))
    return f, json.loads(f.read_text(encoding="utf-8") or "{}")


def cmd_connection(args):
    f, conns = load_connections(args.slug)
    if args.action == "set":
        if not args.source:
            fail("--source is required")
        if args.read == "ok" and not args.proof:
            fail("read access counts only after a successful read query from the right account: pass --proof")
        conns[args.source] = {
            "method": args.method, "account": args.account, "currency": args.currency,
            "timezone": args.timezone, "read": args.read, "proof": args.proof,
            "write": args.write, "last_data_date": args.last_date,
            "checked": dt.date.today().isoformat(), "note": args.note,
        }
        f.write_text(json.dumps(conns, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rows = []
    for src in sorted(conns):
        c = conns[src]
        rows.append("%-14s %-10s %-22s %-4s %-18s read:%-8s write:%-22s last:%s" % (
            src, c.get("method") or "-", c.get("account") or "-", c.get("currency") or "-",
            c.get("timezone") or "-", c.get("read") or "-", c.get("write") or "none",
            c.get("last_data_date") or "-"))
    emit(args, {"client": args.slug, "connections": conns},
         "\n".join(rows) if rows else "no source checked yet for '%s'" % args.slug)


def cmd_exports(args):
    key = args.platform
    if key not in EXPORTS:
        fail("unknown source '%s'. known: %s" % (key, ", ".join(sorted(EXPORTS))))
    e = EXPORTS[key]
    emit(args, {key: e}, "%s\n  direct route : %s\n  report       : %s\n  columns      : %s\n  breakdown    : %s\n  period       : %s" % (
        e["name"], e["official"], e["report"], e["columns"], e["breakdown"], e["period"]))


def cmd_check(args):
    """Which sources are proven for this client, and what exactly is still missing."""
    cfile = client_dir(args.slug) / "client.json"
    if not cfile.exists():
        fail("unknown client '%s' - run: ads.py client init --slug %s --model <model>" % (args.slug, args.slug))
    client = json.loads(cfile.read_text(encoding="utf-8"))
    _, conns = load_connections(args.slug)
    model = client.get("business_model") or "ecommerce"
    needs = [s.strip() for s in args.need.split(",")] if args.need else NEEDS.get(model, ["ads_platform"])
    proven = sorted(s for s, c in conns.items() if c.get("read") == "ok")
    have, missing = [], []
    for need in needs:
        if need == "ads_platform":
            got = [s for s in proven if s in AD_PLATFORMS]
            if got:
                have.extend(got)
            else:
                wanted = client.get("platforms") or ["meta", "google"]
                for w in wanted:
                    if w in EXPORTS:
                        missing.append({"source": w, "why": "no ad platform has a proven read", "ask_for": EXPORTS[w]})
        elif need in proven:
            have.append(need)
        else:
            state = conns.get(need, {}).get("read") or "not checked"
            missing.append({"source": need, "why": "read access: %s" % state, "ask_for": EXPORTS.get(need)})
    biz = [n for n in needs if n != "ads_platform"]
    biz_ok = all(n in proven for n in biz)
    if not missing:
        level, can = "full", "platform numbers and the business outcome"
    elif have:
        level = "partial"
        can = ("platform-reported numbers only: no business decision" if not biz_ok
               else "business outcome without platform detail")
    else:
        level, can = "blocked", "nothing yet: one read query or one export is needed"
    payload = {"client": args.slug, "business_model": model, "level": level, "can_answer": can,
               "proven": sorted(set(have)), "missing": missing}
    lines = ["level      : %s" % level, "can answer : %s" % can,
             "proven     : %s" % (", ".join(sorted(set(have))) or "none")]
    for m in missing:
        lines.append("missing    : %s (%s)" % (m["source"], m["why"]))
        if m["ask_for"]:
            lines.append("  ask for  : %s | %s | %s" % (m["ask_for"]["report"], m["ask_for"]["period"], m["ask_for"]["columns"]))
    emit(args, payload, "\n".join(lines))
    sys.exit(0 if level == "full" else 2)


# --------------------------------------------------------------------------
# cod
# --------------------------------------------------------------------------
RESOLVED = {"delivered", "returned", "cancelled", "unconfirmed"}


def cod_rows(ads_path, orders_path):
    ads = read_csv(ads_path)
    by_ad = {}
    for a in ads:
        aid = a.get("ad_id") or a.get("Ad ID")
        if not aid:
            fail("ads file needs an ad_id column")
        r = by_ad.setdefault(aid, {"ad_id": aid, "ad_name": a.get("ad_name") or a.get("Ad name") or aid,
                                   "spend": 0.0, "platform_purchases": 0.0})
        r["spend"] += num(a.get("spend"))
        r["platform_purchases"] += num(a.get("platform_purchases"))
    if not orders_path:
        return by_ad, None
    agg = defaultdict(lambda: defaultdict(float))
    unmatched = 0
    for o in read_csv(orders_path):
        aid = o.get("ad_id") or o.get("utm_content")
        if aid not in by_ad:
            unmatched += 1
            continue
        st = (o.get("status") or "").lower()
        g = agg[aid]
        g["orders"] += 1
        g[st] += 1
        if st == "delivered":
            g["net"] += num(o.get("revenue")) - num(o.get("discount")) - num(o.get("cogs")) - num(o.get("shipping_cost"))
            g["revenue"] += num(o.get("revenue")) - num(o.get("discount"))
        elif st == "returned":
            g["return_cost"] += num(o.get("return_cost")) + num(o.get("shipping_cost"))
    return by_ad, (agg, unmatched)


def cod_compute(ads_path, orders_path):
    by_ad, got = cod_rows(ads_path, orders_path)
    label = demo_label(ads_path, orders_path)
    if got is None:
        rows = []
        for a in by_ad.values():
            rows.append({"ad_id": a["ad_id"], "ad_name": a["ad_name"], "spend": a["spend"],
                         "platform_purchases": a["platform_purchases"],
                         "platform_cost_per_purchase": ratio(a["spend"], a["platform_purchases"])})
        return {"status": "partial", "data_label": label,
                "can_answer": "platform-reported cost per purchase only. It is not a count of delivered orders "
                              "and cannot rank ads by profit.",
                "missing": [{"source": "store", "ask_for": EXPORTS["store"]}], "ads": rows}
    agg, unmatched = got
    rows = []
    for aid, a in by_ad.items():
        g = agg.get(aid, {})
        orders, delivered = g.get("orders", 0), g.get("delivered", 0)
        resolved = sum(g.get(s, 0) for s in RESOLVED)
        contribution = g.get("net", 0) - g.get("return_cost", 0) - a["spend"]
        pre_ad = g.get("net", 0) - g.get("return_cost", 0)
        rows.append({
            "ad_id": aid, "ad_name": a["ad_name"], "spend": a["spend"],
            "orders": int(orders), "delivered": int(delivered), "returned": int(g.get("returned", 0)),
            "cancelled": int(g.get("cancelled", 0) + g.get("unconfirmed", 0)),
            "in_transit": int(g.get("in_transit", 0)),
            "cost_per_order": ratio(a["spend"], orders),
            "delivery_rate": ratio(delivered, resolved),
            "delivery_rate_95": wilson(delivered, resolved),
            "cost_per_delivered": ratio(a["spend"], delivered),
            "contribution_before_ads_per_delivered": ratio(pre_ad, delivered),
            "contribution_after_ads": contribution,
            "contribution_per_delivered": ratio(contribution, delivered),
            "low_sample": resolved < MIN_RESOLVED_ORDERS,
        })
    ranked = [r for r in rows if r["orders"]]
    cheapest = min(ranked, key=lambda r: r["cost_per_order"]["rate"]) if ranked else None
    best = max(ranked, key=lambda r: r["contribution_after_ads"]) if ranked else None
    best_cpd = min((r for r in ranked if r["delivered"]), key=lambda r: r["cost_per_delivered"]["rate"], default=None)
    flags = []
    if cheapest and best and cheapest["ad_id"] != best["ad_id"]:
        flags.append("cheapest_cost_per_order_is_not_most_profitable")
    if cheapest and best and cheapest["delivered"] < best["delivered"]:
        flags.append("cheapest_ad_delivers_fewer_orders")
    if any(r["low_sample"] for r in ranked):
        flags.append("some_ads_below_%d_resolved_orders" % MIN_RESOLVED_ORDERS)
    if any(r["in_transit"] for r in ranked):
        flags.append("orders_still_in_transit_excluded_from_delivery_rate")
    if unmatched:
        flags.append("%d_orders_without_a_known_ad_id" % unmatched)
    return {"status": "ok", "data_label": label, "ads": rows, "flags": flags,
            "cheapest_cost_per_order": cheapest and cheapest["ad_id"],
            "lowest_cost_per_delivered": best_cpd and best_cpd["ad_id"],
            "highest_contribution": best and best["ad_id"],
            "unmatched_orders": unmatched}


def cmd_cod(args):
    res = cod_compute(args.ads, args.orders)
    if res["status"] == "partial":
        lines = ["PARTIAL - store orders are missing", res["can_answer"], ""]
        for r in res["ads"]:
            lines.append("%-28s spend %10s  platform purchases %6s  platform cost/purchase %s" % (
                r["ad_name"][:28], fmt(r["spend"]), fmt(r["platform_purchases"]),
                fmt(r["platform_cost_per_purchase"]["rate"])))
        e = EXPORTS["store"]
        lines += ["", "To finish, ask for: %s" % e["report"], "  columns: %s" % e["columns"], "  period : %s" % e["period"]]
        emit(args, res, "\n".join(lines))
        sys.exit(2)
    lines = ["%-26s %9s %6s %9s %7s %-19s %9s %12s" % ("ad", "spend", "orders", "cost/ord", "deliv.", "delivery rate",
                                                         "cost/del", "contribution")]
    for r in sorted(res["ads"], key=lambda r: -r["contribution_after_ads"]):
        lines.append("%-26s %9s %6s %9s %7s %-19s %9s %12s%s" % (
            r["ad_name"][:26], fmt(r["spend"]), fmt(r["orders"]), fmt(r["cost_per_order"]["rate"]),
            fmt(r["delivered"]), pct(r["delivery_rate"]), fmt(r["cost_per_delivered"]["rate"]),
            fmt(r["contribution_after_ads"]), "  (low sample)" if r["low_sample"] else ""))
    lines += ["", "cheapest cost per order   : %s" % res["cheapest_cost_per_order"],
              "lowest cost per delivered : %s" % res["lowest_cost_per_delivered"],
              "highest contribution      : %s" % res["highest_contribution"],
              "flags: " + (", ".join(res["flags"]) or "none"),
              "contribution = delivered (revenue - discount - cogs - shipping) - returned (return cost + shipping) - ad spend"]
    emit(args, res, "\n".join(lines))


# --------------------------------------------------------------------------
# budget (built on the cod result)
# --------------------------------------------------------------------------
def cmd_budget(args):
    res = cod_compute(args.ads, args.orders)
    if res["status"] != "ok":
        emit(args, {"status": "blocked", "data_label": res["data_label"],
                    "reason": "no budget move without the business outcome", "missing": res["missing"]},
             "BLOCKED - no budget move without store orders. Ask for: %s" % EXPORTS["store"]["report"])
        sys.exit(2)
    days = args.days
    usable = [r for r in res["ads"] if r["delivered"] and not r["low_sample"]]
    if len(usable) < 2:
        emit(args, {"status": "hold", "data_label": res["data_label"],
                    "reason": "fewer than two ads with %d+ resolved orders" % MIN_RESOLVED_ORDERS},
             "HOLD - not enough resolved orders to compare two ads. Keep the split and wait for deliveries.")
        return
    to = max(usable, key=lambda r: r["contribution_per_delivered"]["rate"])
    frm = min(usable, key=lambda r: r["contribution_per_delivered"]["rate"])
    if to["ad_id"] == frm["ad_id"] or to["contribution_per_delivered"]["rate"] <= frm["contribution_per_delivered"]["rate"]:
        emit(args, {"status": "hold", "data_label": res["data_label"], "reason": "no gap between ads"},
             "HOLD - no gap in contribution per delivered order.")
        return
    to_daily, frm_daily = to["spend"] / days, frm["spend"] / days
    amount = round(min(to_daily * args.max_step, frm_daily * 0.5), 2)
    breakeven = to["contribution_before_ads_per_delivered"]["rate"]
    cpd = to["cost_per_delivered"]["rate"]
    # If the moved money bought delivered orders at today's rate in both ads. Stated as a ceiling, not a forecast.
    gain_to = (amount / cpd) * breakeven - amount
    loss_frm = (amount / frm["cost_per_delivered"]["rate"]) * frm["contribution_before_ads_per_delivered"]["rate"] - amount
    payload = {
        "status": "proposal", "data_label": res["data_label"],
        "from": {"ad_id": frm["ad_id"], "ad_name": frm["ad_name"], "daily_spend": round(frm_daily, 2),
                 "contribution_per_delivered": frm["contribution_per_delivered"]["rate"]},
        "to": {"ad_id": to["ad_id"], "ad_name": to["ad_name"], "daily_spend": round(to_daily, 2),
               "contribution_per_delivered": to["contribution_per_delivered"]["rate"]},
        "amount_per_day": amount,
        "step_rule": "min(%d%% of the receiver's daily spend, 50%% of the donor's daily spend)" % round(args.max_step * 100),
        "daily_contribution_change_if_rates_hold": round(gain_to - loss_frm, 2),
        "why_this_is_a_ceiling": "cost per delivered order usually rises as spend rises, so the real change is at most this",
        "rollback_if": "cost per delivered order on '%s' goes above %s (its contribution before ads per delivered order) "
                       "or its delivery rate drops below %.0f%% once the new orders resolve" % (
                           to["ad_name"], fmt(breakeven), (to["delivery_rate_95"][0] * 100)),
        "review_after": "one full delivery window after the change (orders must resolve before judging)",
        # One period never earns "high". Medium needs delivery-rate intervals that do not overlap.
        "confidence": "medium" if frm["delivery_rate_95"][1] < to["delivery_rate_95"][0] else "low",
    }
    text = "\n".join([
        "MOVE %s per day" % fmt(amount),
        "  from : %s (daily %s, contribution per delivered %s)" % (frm["ad_name"], fmt(frm_daily), fmt(frm["contribution_per_delivered"]["rate"])),
        "  to   : %s (daily %s, contribution per delivered %s)" % (to["ad_name"], fmt(to_daily), fmt(to["contribution_per_delivered"]["rate"])),
        "  step : %s" % payload["step_rule"],
        "  daily contribution change if today's rates hold: %s (a ceiling, not a forecast)" % fmt(payload["daily_contribution_change_if_rates_hold"]),
        "  roll back if: %s" % payload["rollback_if"],
        "  review after: %s" % payload["review_after"],
        "  confidence: %s" % payload["confidence"]])
    emit(args, payload, text)


# --------------------------------------------------------------------------
# saas
# --------------------------------------------------------------------------
def cmd_saas(args):
    users = read_csv(args.signups)
    spend_rows = read_csv(args.spend) if args.spend else []
    label = demo_label(args.signups, args.spend)
    as_of = parse_date(args.as_of) if args.as_of else dt.date.today()
    lags = sorted((parse_date(u["paid_at"]) - parse_date(u["signup_date"])).days
                  for u in users if u.get("paid_at") and u.get("signup_date"))
    lag_p90 = lags[min(len(lags) - 1, int(math.ceil(0.9 * len(lags))) - 1)] if lags else None
    lag_med = statistics.median(lags) if lags else None
    spend = defaultdict(float)
    for s in spend_rows:
        spend[(s["month"], s.get("campaign") or "all")] += num(s.get("spend"))
    cells = defaultdict(lambda: defaultdict(float))
    for u in users:
        month = u["signup_date"][:7]
        for key in ((month, "ALL"), (month, u.get("campaign") or "unknown")):
            c = cells[key]
            c["signups"] += 1
            c["activated"] += 1 if u.get("activated_at") else 0
            if u.get("paid_at"):
                c["paid"] += 1
                c["mrr"] += num(u.get("mrr"))
    months = sorted({k[0] for k in cells})

    def month_end(m):
        y, mo = int(m[:4]), int(m[5:7])
        nxt = dt.date(y + (mo == 12), (mo % 12) + 1, 1)
        return nxt - dt.timedelta(days=1)

    def row(month, camp):
        c = cells[(month, camp)]
        sp = sum(v for (m, _), v in spend.items() if m == month) if camp == "ALL" else spend.get((month, camp), 0.0)
        arpa = (c["mrr"] / c["paid"]) if c["paid"] else None
        cac = (sp / c["paid"]) if c["paid"] and sp else None
        payback = (cac / (arpa * args.gross_margin)) if cac and arpa else None
        return {"month": month, "campaign": camp, "spend": sp, "signups": int(c["signups"]),
                "activation": ratio(int(c["activated"]), int(c["signups"])),
                "signup_to_paid": ratio(int(c["paid"]), int(c["signups"])),
                "cost_per_signup": ratio(sp, int(c["signups"])) if sp else ratio(0, 0),
                "cac": cac, "arpa": arpa, "payback_months": payback,
                "low_sample": c["paid"] < MIN_PAID}

    out, mature = [], []
    for m in months:
        age = (as_of - month_end(m)).days
        is_mature = lag_p90 is not None and age >= lag_p90
        r = row(m, "ALL")
        r["mature"] = is_mature
        r["by_campaign"] = [row(m, c) for (mm, c) in sorted(cells) if mm == m and c != "ALL"]
        out.append(r)
        if is_mature:
            mature.append(r)
    flags, driver = [], None
    if not spend_rows:
        flags.append("no_spend_file_so_no_cac")
    if any(not r["mature"] for r in out):
        flags.append("immature_cohorts_excluded_from_comparison")
    if len(mature) >= 2:
        prev, last = mature[-2], mature[-1]
        up = last["signups"] > prev["signups"]
        down = (last["signup_to_paid"]["rate"] or 0) < (prev["signup_to_paid"]["rate"] or 0)
        if up and down:
            flags.append("signups_up_paid_rate_down")
            prev_c = {c["campaign"]: c for c in prev["by_campaign"]}
            # Driver: the campaign that added the most sign-ups while converting below the earlier blended rate.
            best_add = 0
            for c in last["by_campaign"]:
                added = c["signups"] - prev_c.get(c["campaign"], {"signups": 0})["signups"]
                if added > best_add and (c["signup_to_paid"]["rate"] or 0) < (prev["signup_to_paid"]["rate"] or 0):
                    best_add, driver = added, c["campaign"]
            # Was it a mix shift or did each campaign get worse?
            same_mix = sum((prev_c[c["campaign"]]["signups"] / prev["signups"]) * (c["signup_to_paid"]["rate"] or 0)
                           for c in last["by_campaign"] if c["campaign"] in prev_c and prev["signups"])
            if same_mix >= (prev["signup_to_paid"]["rate"] or 0) * 0.9:
                flags.append("drop_is_mostly_mix_shift_not_worse_conversion_inside_campaigns")
    else:
        flags.append("fewer_than_two_mature_cohorts")
    payload = {"status": "ok", "data_label": label, "as_of": as_of.isoformat(),
               "signup_to_paid_lag_days": {"median": lag_med, "p90": lag_p90, "n": len(lags)},
               "gross_margin_used": args.gross_margin, "cohorts": out, "flags": flags, "driver_campaign": driver}
    lines = ["signup -> paid lag: median %s days, p90 %s days (n=%s). Cohorts younger than p90 are immature." % (
        fmt(lag_med), fmt(lag_p90), len(lags)), "",
        "%-8s %-26s %9s %7s %-17s %-17s %9s %8s" % ("cohort", "campaign", "spend", "signups", "activated", "paid", "CAC", "payback")]
    for r in out:
        for x in [r] + r["by_campaign"]:
            lines.append("%-8s %-26s %9s %7s %-17s %-17s %9s %8s%s" % (
                x["month"], x["campaign"][:26], fmt(x["spend"]), fmt(x["signups"]), pct(x["activation"]),
                pct(x["signup_to_paid"]) if r["mature"] else "wait",
                fmt(x["cac"]) if r["mature"] else "wait",
                ("%.1f mo" % x["payback_months"]) if (x["payback_months"] and r["mature"]) else ("n/a" if r["mature"] else "wait"),
                "" if r["mature"] else "  IMMATURE: paid still arriving"))
    lines += ["", "flags: " + (", ".join(flags) or "none"), "driver campaign: %s" % (driver or "none found"),
              "payback = CAC / (ARPA x gross margin %.0f%%)" % (args.gross_margin * 100)]
    emit(args, payload, "\n".join(lines))


# --------------------------------------------------------------------------
# funnel
# --------------------------------------------------------------------------
def parse_steps(s):
    steps = []
    for part in s.split(","):
        if "=" not in part:
            fail("steps look like: impressions=100000,clicks=2000,lpv=1400")
        k, v = part.split("=", 1)
        steps.append((k.strip(), num(v)))
    return steps


def cmd_funnel(args):
    steps = parse_steps(args.steps)
    base = dict(parse_steps(args.baseline)) if args.baseline else {}
    base_order = [k for k, _ in parse_steps(args.baseline)] if args.baseline else []
    rows, worst = [], None
    for (a, av), (b, bv) in zip(steps, steps[1:]):
        r = ratio(bv, av)
        row = {"from": a, "to": b, "conversion": r, "baseline": None, "change_vs_baseline": None}
        if a in base and b in base and base[a] and base_order.index(b) == base_order.index(a) + 1:
            br = ratio(base[b], base[a])
            row["baseline"] = br
            if br["rate"]:
                row["change_vs_baseline"] = (r["rate"] or 0) / br["rate"] - 1
                if worst is None or row["change_vs_baseline"] < worst["change_vs_baseline"]:
                    worst = row
        rows.append(row)
    payload = {"status": "ok", "steps": rows,
               "largest_drop_vs_baseline": worst and {"from": worst["from"], "to": worst["to"],
                                                       "change": worst["change_vs_baseline"]},
               "note": None if args.baseline else "no baseline given: rates are shown, but nothing says which step is abnormal"}
    lines = []
    for r in rows:
        extra = ""
        if r["baseline"]:
            extra = "   baseline %s   change %+.0f%%" % (pct(r["baseline"]), r["change_vs_baseline"] * 100)
        lines.append("%-22s -> %-22s %s%s" % (r["from"], r["to"], pct(r["conversion"]), extra))
    if worst:
        lines.append("\nlargest drop vs baseline: %s -> %s (%+.0f%%)" % (worst["from"], worst["to"], worst["change_vs_baseline"] * 100))
    elif payload["note"]:
        lines.append("\n" + payload["note"])
    emit(args, payload, "\n".join(lines))


# --------------------------------------------------------------------------
# test
# --------------------------------------------------------------------------
def cmd_test(args):
    p1 = args.baseline_rate
    p2 = p1 * (1 + args.mde)
    if not 0 < p1 < 1 or not 0 < p2 < 1:
        fail("rates must stay between 0 and 1")
    za, zb = 1.959964, 0.841621  # two-sided alpha 0.05, power 0.80
    pbar = (p1 + p2) / 2
    n = ((za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2) / ((p2 - p1) ** 2)
    n = int(math.ceil(n))
    days = math.ceil(2 * n / args.daily) if args.daily else None
    run_days = max(days, 7) if days else None
    verdict = "feasible" if run_days and run_days <= args.max_days else "too slow at this traffic"
    payload = {"baseline_rate": p1, "smallest_lift_worth_detecting": args.mde, "sample_per_arm": n,
               "daily_units": args.daily, "days_needed": days, "run_days": run_days, "verdict": verdict,
               "stop_rules": ["do not stop before %s days and a full week" % (run_days or "the planned"),
                              "stop early only for a guardrail breach (spend, error rate, refunds)",
                              "judge on the primary metric only; one planned look at the end"],
               "if_too_slow": "test a bolder change (bigger lift), move the metric up the funnel, or run a before/after "
                              "with a holdout instead of an A/B"}
    emit(args, payload, "\n".join([
        "baseline %.2f%%, smallest lift worth detecting %+.0f%% -> %.2f%%" % (p1 * 100, args.mde * 100, p2 * 100),
        "sample per arm : %s (alpha 0.05 two-sided, power 0.80)" % fmt(n),
        "days needed    : %s at %s per day -> run %s days (never under 7)" % (fmt(days), fmt(args.daily), fmt(run_days)),
        "verdict        : %s" % verdict] + (["if too slow    : " + payload["if_too_slow"]] if verdict != "feasible" else [])))


# --------------------------------------------------------------------------
# decision log
# --------------------------------------------------------------------------
def log_file(slug):
    d = client_dir(slug)
    if not (d / "client.json").exists():
        fail("unknown client '%s' - run: ads.py client init --slug %s --model <model>" % (slug, slug))
    return d / "decisions.jsonl"


def read_log(slug):
    f = log_file(slug)
    return [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()] if f.exists() else []


def cmd_log(args):
    f = log_file(args.slug)
    rows = read_log(args.slug)
    today = dt.date.today().isoformat()
    if args.action == "add":
        for req in ("title", "metric", "review_date"):
            if not getattr(args, req):
                fail("--%s is required" % req.replace("_", "-"))
        rec = {"id": "D%03d" % (len(rows) + 1), "date": today, "title": args.title, "status": args.status,
               "metric": args.metric, "baseline": args.baseline, "expected": args.expected,
               "evidence": args.evidence, "change": args.change, "rollback_if": args.rollback_if,
               "review_date": args.review_date, "actual": None, "verdict": None, "history": [[today, args.status]]}
        rows.append(rec)
    elif args.action in ("status", "review"):
        rec = next((r for r in rows if r["id"] == args.id), None)
        if not rec:
            fail("no decision %s for '%s'" % (args.id, args.slug))
        if args.action == "status":
            if args.status == "applied" and rec["status"] != "approved":
                fail("a decision is applied only after it is approved by the user (current status: %s)" % rec["status"])
            rec["status"] = args.status
            rec["history"].append([today, args.status])
        else:
            if args.actual is None:
                fail("--actual is required")
            rec["actual"] = args.actual
            exp, base = rec.get("expected"), rec.get("baseline")
            if exp is not None and base is not None and exp != base:
                rec["share_of_expected_change"] = round((args.actual - base) / (exp - base), 2)
                share = rec["share_of_expected_change"]
                rec["verdict"] = "met" if share >= 0.8 else ("partly met" if share > 0 else "not met")
            else:
                rec["verdict"] = "no expectation was logged: compare by hand"
            rec["status"] = "reviewed"
            rec["history"].append([today, "reviewed"])
    else:
        rec = None
    if args.action != "list":
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    due = [r for r in rows if r["status"] not in ("reviewed", "rejected") and r["review_date"] <= today]
    lines = ["%s  %-9s %-40s %s: %s -> expected %s, actual %s  review %s%s" % (
        r["id"], r["status"], r["title"][:40], r["metric"], fmt(r["baseline"]), fmt(r["expected"]), fmt(r["actual"]),
        r["review_date"], ("  [" + r["verdict"] + "]") if r.get("verdict") else "") for r in rows]
    if due:
        lines.append("\ndue for review: " + ", ".join(r["id"] for r in due))
    emit(args, {"client": args.slug, "decision": rec, "decisions": rows, "due": [r["id"] for r in due]},
         "\n".join(lines) if lines else "no decisions logged for '%s'" % args.slug)


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version="ads.py " + VERSION)
    sub = ap.add_subparsers(dest="cmd")

    def add(name, fn, help_):
        p = sub.add_parser(name, help=help_)
        p.add_argument("--json", action="store_true")
        p.set_defaults(fn=fn)
        return p

    p = add("client", cmd_client, "per-client workspace in $ADS_HOME")
    p.add_argument("action", choices=["init", "list", "show"])
    p.add_argument("--slug")
    p.add_argument("--name")
    p.add_argument("--model", choices=sorted(NEEDS), default="ecommerce")
    p.add_argument("--currency", default=None)
    p.add_argument("--timezone", default=None)

    p = add("connection", cmd_connection, "record or show what /ads connect proved")
    p.add_argument("action", choices=["set", "table"])
    p.add_argument("--slug", required=True)
    p.add_argument("--source", help="google, meta, tiktok, ga4, store, subscriptions, crm ...")
    p.add_argument("--method", choices=["mcp", "connector", "ui", "export", "database"])
    p.add_argument("--account", help="account id or name (an id is not a secret)")
    p.add_argument("--currency")
    p.add_argument("--timezone")
    p.add_argument("--read", choices=["ok", "denied", "expired", "not_checked"], default="not_checked")
    p.add_argument("--proof", help="the read query that succeeded, e.g. 'spend last 7d = 4,210 EGP'")
    p.add_argument("--write", help="mutations really available, e.g. 'pause/budget via MCP' or 'none'")
    p.add_argument("--last-date", dest="last_date")
    p.add_argument("--note")

    p = add("check", cmd_check, "what is proven and what is missing for this client")
    p.add_argument("--slug", required=True)
    p.add_argument("--need", help="comma list, e.g. meta,ga4,store (default: by business model)")

    p = add("exports", cmd_exports, "exact export to ask for")
    p.add_argument("platform")

    p = add("cod", cmd_cod, "cost per delivered order and contribution per ad")
    p.add_argument("--ads", required=True, help="csv: ad_id, ad_name, spend[, platform_purchases]")
    p.add_argument("--orders", help="csv: order_id, ad_id, status, revenue, discount, cogs, shipping_cost, return_cost")

    p = add("budget", cmd_budget, "capped budget shift between ads, with rollback")
    p.add_argument("--ads", required=True)
    p.add_argument("--orders")
    p.add_argument("--days", type=int, required=True, help="days covered by the ads file")
    p.add_argument("--max-step", type=float, default=0.2, help="largest share of the receiver's daily spend to add")

    p = add("saas", cmd_saas, "cohort funnel, CAC and payback")
    p.add_argument("--signups", required=True, help="csv: user_id, signup_date, campaign, activated_at, paid_at, mrr")
    p.add_argument("--spend", help="csv: month (YYYY-MM), campaign, spend")
    p.add_argument("--as-of", dest="as_of")
    p.add_argument("--gross-margin", type=float, default=0.8)

    p = add("funnel", cmd_funnel, "step conversion with numerator and denominator")
    p.add_argument("--steps", required=True, help="impressions=100000,clicks=2000,lpv=1400,purchase=40")
    p.add_argument("--baseline", help="same format, the account's own earlier period")

    p = add("test", cmd_test, "sample size and duration")
    p.add_argument("--baseline-rate", type=float, required=True)
    p.add_argument("--mde", type=float, required=True, help="smallest relative lift worth detecting, e.g. 0.2")
    p.add_argument("--daily", type=float, help="units entering the test per day (both arms)")
    p.add_argument("--max-days", type=int, default=28)

    p = add("log", cmd_log, "decision log")
    p.add_argument("action", choices=["add", "list", "status", "review"])
    p.add_argument("--slug", required=True)
    p.add_argument("--id")
    p.add_argument("--title")
    p.add_argument("--metric")
    p.add_argument("--baseline", type=float)
    p.add_argument("--expected", type=float)
    p.add_argument("--actual", type=float)
    p.add_argument("--evidence")
    p.add_argument("--change")
    p.add_argument("--rollback-if", dest="rollback_if")
    p.add_argument("--review-date", dest="review_date")
    p.add_argument("--status", choices=["proposed", "approved", "applied", "verified", "rejected"], default="proposed")

    args = ap.parse_args()
    if not args.cmd:
        ap.print_help()
        return
    args.fn(args)


if __name__ == "__main__":
    main()
