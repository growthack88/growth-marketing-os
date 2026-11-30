# Offer Lab formulas — every unit, every step

The same maths runs in [`scripts/offer_calc.py`](../scripts/offer_calc.py) and in the web tool [`tools/offer-compare/offer.js`](../../../tools/offer-compare/offer.js). A parity test (`tests/test_offer_parity.py`) checks they agree within 1e-9.

## 1 · Units

| Symbol | Input (JSON key / CLI flag) | Unit |
|---|---|---|
| P | `price` / `--price` | money per unit the customer pays |
| C | `product_cost` / `--product-cost` | money per unit, landed |
| q | `units_per_order` / `--units` | units per order (average) |
| S | `shipping_cost` / `--shipping-cost` | money per **placed** order the store pays the courier (delivered or returned) |
| F | `shipping_fee` / `--shipping-fee` | money per order the customer pays for shipping (0 if already free) |
| f | `payment_fee` / `--payment-fee` | share of the money collected (card fee, COD collection fee) |
| r | `return_rate` / `--return-rate` | share of placed orders that never become kept revenue (COD refusals, RTO, returns) |
| R | `return_cost` / `--return-cost` | money per returned order on top of S (return leg, handling, write-off) |
| c | `cvr` / `--cvr` | orders ÷ visits |
| a | `ad_cost_per_visit` / `--ad-cost-per-visit` | money per visit (CPC ÷ share of clicks that land); optional |

Rates accept `0.07`, `7%` or `7`. A bare number above 1 is read as a percent, so write 1% as `0.01` or `1%`. Money fields are in one currency (`currency`).

**Assumption built in:** returned goods go back to stock at full value. If a returned unit is damaged or lost, add its cost to R.

## 2 · Core formulas

An order "segment" has units u, merchandise value V (what the customer pays for the products) and shipping fee charged F.

```
collected if delivered           G = V + F
margin per placed order          m = (1 − r) × (G × (1 − f) − u × C) − S − r × R
offer made of several segments   m = Σ share × m_segment            (shares add to 1)
orders per 100 visits            O = 100 × c
ad cost per 100 visits           A = 100 × a
contribution per 100 visits      K = O × m − A
difference vs today              K_offer − K_today
CVR that just pays for the ads   a ÷ m                               (only if a > 0 and m > 0)
```

Why "per 100 visits": a discount can raise orders and still lower the money left. Comparing per visit puts conversion and margin in one number.

## 3 · Offers

| Offer | Segments |
|---|---|
| `discount` `percent` d | one segment: u = q, V = q × P × (1 − d), F unchanged |
| `discount` `amount` A | one segment: u = q, V = q × (P − A) |
| `free_shipping` (no threshold) | one segment: u = q, V = q × P, F = 0 (the store still pays S) |
| `free_shipping` `threshold` T, `qualify_share` s | s of orders: u = max(q, ceil(T ÷ P)) (or `units_qualifying`), V = u × P, F = 0 · the other 1 − s: today's order |
| `bundle` `bundle_units` n, `bundle_price` B, `attach_rate` t | t of orders: u = n, V = B, F unchanged · the other 1 − t: today's order |

Each offer can override `cvr`, `return_rate` and `payment_fee` (for example a prepaid-only discount that lowers RTO and changes the fee). If `cvr` is not given, the offer is shown at today's CVR and flagged: "if conversion does not move".

## 4 · Break-even lines

**Break-even CVR** — the conversion rate at which the offer earns the same per 100 visits as today. Ad cost is the same on both sides, so it cancels:

```
c* = c_today × m_today ÷ m_offer
required lift = c* ÷ c_today − 1
```

| Case | What the tool says |
|---|---|
| m_offer ≤ 0 | **No break-even.** Every order loses money; more orders lose more. Never divides by zero. |
| c_today × m_today ≤ 0 < m_offer | **Beats today at any CVR** (today loses money per order). |
| c* > 1 | **Impossible**: it needs more than 100% conversion. |

**Break-even AOV** (threshold free shipping and bundle offers) — the average merchandise value per order V̄* at which the offer, at its own CVR, earns the same per 100 visits as today, keeping the offer's mix of segments (its product-cost share and average shipping fee) fixed:

```
product-cost share   k_c = Σ share × u × C ÷ Σ share × V
average fee charged  F̄   = Σ share × F
target margin        m*  = c_today × m_today ÷ c_offer
V̄* = ((m* + S + r × R) ÷ (1 − r) − F̄ × (1 − f)) ÷ (1 − f − k_c)
```

If r = 1 or 1 − f − k_c ≤ 0 there is no break-even AOV: each extra unit of order value loses money. Check: for today's own order this formula gives back today's AOV.

## 5 · Worked example (hand-checked)

> DEMO DATA — fictional, for learning.

Today: P = 300 EGP, C = 120, q = 1, S = 40, F = 30, f = 2%, r = 20%, R = 25, c = 2%, a = 1.5 per visit.

**Today**
- G = 300 + 30 = 330; G × (1 − f) = 330 × 0.98 = 323.40; minus u × C = 323.40 − 120 = 203.40
- m = 0.8 × 203.40 − 40 − 0.2 × 25 = 162.72 − 40 − 5 = **117.72 EGP per order**
- O = 100 × 0.02 = 2 orders; A = 150; K = 2 × 117.72 − 150 = **85.44 EGP per 100 visits**
- CVR that pays for the ads = 1.5 ÷ 117.72 = 1.27%

**10% off** (V = 270)
- G = 300; 300 × 0.98 = 294; 294 − 120 = 174; m = 0.8 × 174 − 45 = **94.20**
- K at today's CVR = 2 × 94.20 − 150 = 38.40 (−47.04 vs today)
- c* = 0.02 × 117.72 ÷ 94.20 = **2.4994%** → conversion must rise about 25% just to stand still

**Bundle: 2 for 500, 30% take it**
- bundle order: G = 530; 530 × 0.98 = 519.40; − 240 = 279.40; m = 0.8 × 279.40 − 45 = 178.52
- mix: m = 0.3 × 178.52 + 0.7 × 117.72 = 53.556 + 82.404 = **135.96**; AOV = 0.3 × 500 + 0.7 × 300 = 360
- c* = 0.02 × 117.72 ÷ 135.96 = 1.7317%
- k_c = (0.3 × 240 + 0.7 × 120) ÷ 360 = 156 ÷ 360 = 0.4333; F̄ = 30
- V̄* = ((117.72 + 40 + 5) ÷ 0.8 − 30 × 0.98) ÷ (0.98 − 0.4333) = (203.40 − 29.40) ÷ 0.54667 = **318.29 EGP**

**Free shipping over 500, 40% of orders reach it** (2 units, 600, fee 0)
- qualifying order: G = 600; 600 × 0.98 = 588; − 240 = 348; m = 0.8 × 348 − 45 = 233.40
- mix: m = 0.4 × 233.40 + 0.6 × 117.72 = **163.992**; AOV = 0.4 × 600 + 0.6 × 300 = 420
- V̄* = (203.40 − 0.6 × 30 × 0.98) ÷ (0.98 − 0.4) = 185.76 ÷ 0.58 = **320.28 EGP**

Reproduce it:

```bash
python3 skills/offer-lab/scripts/offer_calc.py compare --currency EGP --price 300 --product-cost 120 \
  --shipping-cost 40 --shipping-fee 30 --payment-fee 2% --return-rate 20% --return-cost 25 --cvr 2% \
  --ad-cost-per-visit 1.5 --offer "discount percent=10%" \
  --offer "free_shipping threshold=500 qualify_share=40%" --offer "bundle units=2 price=500 attach=30%"
```

The 40% and 30% shares are assumptions in this example. In a real decision they are the first thing to measure.

## 6 · JSON input

```json
{
  "currency": "EGP",
  "baseline": {"price": 300, "product_cost": 120, "shipping_cost": 40, "shipping_fee": 30,
               "payment_fee": "2%", "return_rate": "20%", "return_cost": 25, "cvr": "2%",
               "units_per_order": 1, "ad_cost_per_visit": 1.5},
  "offers": [
    {"name": "10% off", "type": "discount", "percent": "10%"},
    {"name": "Free shipping 500+", "type": "free_shipping", "threshold": 500, "qualify_share": "40%"},
    {"name": "2 for 500", "type": "bundle", "bundle_units": 2, "bundle_price": 500, "attach_rate": "30%"},
    {"name": "Prepaid 5% off", "type": "discount", "percent": "5%", "return_rate": "8%", "payment_fee": "2.5%"}
  ]
}
```

`compare --json` returns per offer: `margin_per_order`, `orders_per_100`, `contribution_per_100`, `delta_vs_baseline_per_100`, `breakeven_cvr` + `breakeven_status`, `required_lift`, `breakeven_aov` + `breakeven_aov_status`, `aov`, `cvr_is_assumption`. Bad input returns `{"error": "..."}`, never NaN or Infinity.
