#!/usr/bin/env python3
"""Rebuild the DEMO fixtures. Every number here is invented for testing.

Deterministic (no randomness), so the committed CSVs and the assertions in
run_tests.py always agree.
"""
import csv
import datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "fixtures"


def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    (path.parent / "_DEMO_DATA").write_text(
        "DEMO DATA. Invented for testing the /ads skill. Not a real account, store or customer.\n", encoding="utf-8")


def cod():
    # 14 days, EGP. The cheap ad wins on cost per order and loses on delivered orders.
    ads = [
        # id, name, spend, platform purchases, delivered, returned, cancelled, in_transit
        ("DEMO-A", "DEMO A - 50% off fast cut", 12000, 310, 90, 170, 40, 0),
        ("DEMO-B", "DEMO B - UGC product demo", 15000, 190, 150, 30, 20, 0),
        ("DEMO-C", "DEMO C - new static", 6000, 66, 36, 14, 10, 4),
    ]
    write(ROOT / "demo-cod" / "ads.csv", ["ad_id", "ad_name", "spend", "platform_purchases", "period"],
          [(a[0], a[1], a[2], a[3], "2026-11-01..2026-11-14 DEMO") for a in ads])
    rows, n = [], 0
    for aid, _, _, _, delivered, returned, cancelled, transit in ads:
        for status, count in (("delivered", delivered), ("returned", returned),
                              ("cancelled", cancelled), ("in_transit", transit)):
            for _ in range(count):
                n += 1
                rows.append(("DEMO-%05d" % n, aid, status, 450, 0, 160, 50 if status != "cancelled" else 0,
                             35 if status == "returned" else 0))
    write(ROOT / "demo-cod" / "orders.csv",
          ["order_id", "ad_id", "status", "revenue", "discount", "cogs", "shipping_cost", "return_cost"], rows)


def saas():
    # Sign-ups double in October, the paid rate falls: the new volume is a broad lead-magnet campaign.
    plan = {
        # month: {campaign: (signups, activated, paid, spend)}
        "2026-08": {"DEMO search - high intent": (190, 105, 22, 28000), "DEMO meta - broad lead magnet": (90, 30, 5, 9000)},
        "2026-09": {"DEMO search - high intent": (200, 110, 24, 30000), "DEMO meta - broad lead magnet": (100, 32, 5, 10000)},
        "2026-10": {"DEMO search - high intent": (210, 116, 25, 31000), "DEMO meta - broad lead magnet": (400, 80, 12, 40000)},
        "2026-11": {"DEMO search - high intent": (205, 100, 9, 30500), "DEMO meta - broad lead magnet": (420, 70, 3, 42000)},
    }
    users, spend, uid = [], [], 0
    for month, camps in plan.items():
        y, m = int(month[:4]), int(month[5:])
        for camp, (signups, activated, paid, sp) in camps.items():
            spend.append((month, camp, sp))
            for i in range(signups):
                uid += 1
                signup = dt.date(y, m, 1 + (i % 28))
                act = signup + dt.timedelta(days=1 + i % 3) if i < activated else None
                pay = signup + dt.timedelta(days=5 + (i % 16)) if i < paid else None
                users.append(("DEMO-U%05d" % uid, signup.isoformat(), camp, act.isoformat() if act else "",
                              pay.isoformat() if pay else "", 299 if pay else ""))
    write(ROOT / "demo-saas" / "signups.csv",
          ["user_id", "signup_date", "campaign", "activated_at", "paid_at", "mrr"], users)
    write(ROOT / "demo-saas" / "spend.csv", ["month", "campaign", "spend"], spend)


if __name__ == "__main__":
    cod()
    saas()
    print("fixtures rebuilt in", ROOT)
