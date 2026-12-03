#!/usr/bin/env python3
"""Tests for the /ads helper. Run: python3 skills/ads/tests/run_tests.py

Every input is DEMO DATA from fixtures/ (rebuild with make_fixtures.py). State
is written to a temporary ADS_HOME, never to the real ~/.ads.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SCRIPT = SKILL / "scripts" / "ads.py"
COD = SKILL / "fixtures" / "demo-cod"
SAAS = SKILL / "fixtures" / "demo-saas"
HOME = tempfile.mkdtemp(prefix="ads-test-")
results = []


def run(*args, expect=0):
    env = dict(os.environ, ADS_HOME=HOME)
    p = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, env=env)
    assert p.returncode == expect, "exit %s (wanted %s) for %s\n%s%s" % (p.returncode, expect, args, p.stdout, p.stderr)
    try:
        return json.loads(p.stdout)
    except ValueError:
        return {"text": p.stdout, "err": p.stderr}


def test(fn):
    try:
        fn()
        results.append((fn.__name__, True, ""))
    except AssertionError as e:
        results.append((fn.__name__, False, str(e)))
    return fn


@test
def skill_file_is_discoverable():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\nname: ads\n"), "frontmatter name must be 'ads'"
    assert len(text.splitlines()) < 500, "SKILL.md must stay under 500 lines"
    desc = text.split("description: >")[1].split("argument-hint")[0]
    assert len(" ".join(desc.split())) <= 1536, "description is cut at 1,536 characters in the listing"
    for sub in ("connect", "audit", "funnel", "creative", "budget", "test", "apply", "review"):
        assert "`%s" % sub in text, "sub-command %s missing from the router" % sub
    for ref in ("connect", "diagnosis", "business-models", "decisions", "sources"):
        assert (SKILL / "references" / (ref + ".md")).is_file(), "missing reference " + ref


@test
def cod_cheapest_ad_is_not_the_profitable_one():
    r = run("cod", "--ads", COD / "ads.csv", "--orders", COD / "orders.csv", "--json")
    assert "DEMO" in r["data_label"]
    ads = {a["ad_id"]: a for a in r["ads"]}
    a, b = ads["DEMO-A"], ads["DEMO-B"]
    assert r["cheapest_cost_per_order"] == "DEMO-A"
    assert r["highest_contribution"] == "DEMO-B" and r["lowest_cost_per_delivered"] == "DEMO-B"
    assert a["cost_per_order"]["rate"] == 40 and b["cost_per_order"]["rate"] == 75
    assert a["delivered"] == 90 and b["delivered"] == 150
    assert a["delivery_rate"] == {"num": 90, "den": 300, "rate": 0.3}
    assert round(a["cost_per_delivered"]["rate"], 2) == 133.33 and b["cost_per_delivered"]["rate"] == 100
    # A: 90 x (450-160-50) - 170 x (35+50) - 12,000 = -4,850 ; B: 150 x 240 - 30 x 85 - 15,000 = 18,450
    assert a["contribution_after_ads"] == -4850 and b["contribution_after_ads"] == 18450
    assert "cheapest_cost_per_order_is_not_most_profitable" in r["flags"]
    assert "cheapest_ad_delivers_fewer_orders" in r["flags"]
    # in-transit orders are not counted as failures
    assert ads["DEMO-C"]["delivery_rate"]["den"] == 60 and ads["DEMO-C"]["in_transit"] == 4


@test
def budget_moves_from_cheap_ad_to_profitable_ad_with_rollback():
    r = run("budget", "--ads", COD / "ads.csv", "--orders", COD / "orders.csv", "--days", 14, "--json")
    assert r["status"] == "proposal"
    assert r["from"]["ad_id"] == "DEMO-A" and r["to"]["ad_id"] == "DEMO-B"
    assert r["amount_per_day"] == 214.29, r["amount_per_day"]  # 20% of B's 1,071.43 a day
    assert "goes above" in r["rollback_if"] and r["review_after"]
    assert r["confidence"] in ("low", "medium")


@test
def saas_signups_up_paid_rate_down_and_names_the_driver():
    r = run("saas", "--signups", SAAS / "signups.csv", "--spend", SAAS / "spend.csv", "--as-of", "2026-12-01", "--json")
    c = {x["month"]: x for x in r["cohorts"]}
    assert c["2026-09"]["signups"] == 300 and c["2026-10"]["signups"] == 610
    assert c["2026-09"]["signup_to_paid"] == {"num": 29, "den": 300, "rate": 29 / 300}
    assert c["2026-10"]["signup_to_paid"]["num"] == 37
    assert "signups_up_paid_rate_down" in r["flags"]
    assert r["driver_campaign"] == "DEMO meta - broad lead magnet"
    assert "drop_is_mostly_mix_shift_not_worse_conversion_inside_campaigns" in r["flags"]
    assert c["2026-11"]["mature"] is False and c["2026-10"]["mature"] is True
    assert round(c["2026-10"]["cac"], 2) == 1918.92
    meta = [x for x in c["2026-10"]["by_campaign"] if "meta" in x["campaign"]][0]
    assert round(meta["payback_months"], 1) == 13.9  # 3,333.33 / (299 x 0.8)


@test
def missing_store_data_gives_partial_answer_and_exact_export():
    r = run("cod", "--ads", COD / "ads.csv", "--json", expect=2)
    assert r["status"] == "partial" and r["missing"][0]["source"] == "store"
    assert "status" in r["missing"][0]["ask_for"]["columns"]
    assert "cannot rank ads by profit" in r["can_answer"]
    b = run("budget", "--ads", COD / "ads.csv", "--days", 14, "--json", expect=2)
    assert b["status"] == "blocked", "no budget move without the business outcome"


@test
def missing_permission_is_reported_not_hidden():
    run("client", "init", "--slug", "demo-shop", "--model", "cod", "--currency", "EGP", "--timezone", "Africa/Cairo")
    r = run("check", "--slug", "demo-shop", "--json", expect=2)
    assert r["level"] == "blocked"
    # read access only counts with proof of a real query
    bad = run("connection", "set", "--slug", "demo-shop", "--source", "meta", "--read", "ok", expect=1)
    assert "proof" in bad["err"]
    run("connection", "set", "--slug", "demo-shop", "--source", "meta", "--method", "mcp", "--account", "act_DEMO",
        "--currency", "EGP", "--timezone", "Africa/Cairo", "--read", "ok", "--proof", "DEMO spend last 7d = 4,210",
        "--write", "none", "--last-date", "2026-12-02")
    run("connection", "set", "--slug", "demo-shop", "--source", "store", "--method", "connector", "--read", "denied")
    r = run("check", "--slug", "demo-shop", "--json", expect=2)
    assert r["level"] == "partial" and r["proven"] == ["meta"]
    assert "no business decision" in r["can_answer"]
    assert r["missing"][0]["source"] == "store" and "denied" in r["missing"][0]["why"]
    run("connection", "set", "--slug", "demo-shop", "--source", "store", "--method", "export", "--read", "ok",
        "--proof", "DEMO 564 order rows", "--last-date", "2026-11-14")
    assert run("check", "--slug", "demo-shop", "--json")["level"] == "full"


@test
def unknown_client_is_an_error_not_a_guess():
    r = run("check", "--slug", "nobody", expect=1)
    assert "unknown client" in r["err"]


@test
def funnel_shows_numerator_denominator_and_the_abnormal_step():
    r = run("funnel", "--steps", "outbound_clicks=2000,lpv=1100,atc=130,purchase=30",
            "--baseline", "outbound_clicks=2100,lpv=1750,atc=210,purchase=50", "--json")
    assert r["steps"][0]["conversion"] == {"num": 1100.0, "den": 2000.0, "rate": 0.55}
    assert r["largest_drop_vs_baseline"]["to"] == "lpv"
    r = run("funnel", "--steps", "clicks=100,leads=10", "--json")
    assert r["largest_drop_vs_baseline"] is None and "no baseline" in r["note"]


@test
def test_design_says_when_traffic_is_too_low():
    r = run("test", "--baseline-rate", 0.02, "--mde", 0.2, "--daily", 600, "--json")
    assert 20000 < r["sample_per_arm"] < 22000 and r["verdict"] != "feasible"
    assert run("test", "--baseline-rate", 0.02, "--mde", 0.2, "--daily", 6000, "--json")["verdict"] == "feasible"


@test
def decisions_need_approval_before_apply_and_can_be_reviewed():
    run("client", "init", "--slug", "demo-log", "--model", "cod")
    r = run("log", "add", "--slug", "demo-log", "--title", "DEMO move 214/day A to B", "--metric", "cost per delivered order",
            "--baseline", 133.33, "--expected", 110, "--review-date", "2026-01-01", "--json")
    assert r["decision"]["id"] == "D001" and r["decision"]["status"] == "proposed"
    blocked = run("log", "status", "--slug", "demo-log", "--id", "D001", "--status", "applied", expect=1)
    assert "approved by the user" in blocked["err"]
    run("log", "status", "--slug", "demo-log", "--id", "D001", "--status", "approved")
    run("log", "status", "--slug", "demo-log", "--id", "D001", "--status", "applied")
    r = run("log", "review", "--slug", "demo-log", "--id", "D001", "--actual", 112, "--json")
    assert r["decision"]["verdict"] == "met" and r["decision"]["share_of_expected_change"] == 0.91
    assert "D001" not in r["due"]


@test
def clients_are_kept_apart_and_hold_no_secrets():
    a = json.loads((Path(HOME) / "clients" / "demo-shop" / "connections.json").read_text())
    b = json.loads((Path(HOME) / "clients" / "demo-log" / "connections.json").read_text())
    assert "meta" in a and b == {}
    blob = json.dumps(a).lower()
    for word in ("token", "secret", "password", "refresh"):
        assert word not in blob


if __name__ == "__main__":
    for name, ok, msg in results:
        print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "\n      " + msg.replace("\n", "\n      ")))
    failed = sum(1 for _, ok, _ in results if not ok)
    print("\n%d passed, %d failed (ADS_HOME=%s, DEMO DATA only)" % (len(results) - failed, failed, HOME))
    sys.exit(1 if failed else 0)
