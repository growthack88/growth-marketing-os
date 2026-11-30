/* Growth Marketing OS — COD unit economics (pure logic, no DOM).
 * Used by tools/order-profit and tools/if-it-were-your-money. Node: module.exports. Browser: window.GMOSEcon.
 *
 * Model (one month, cash on delivery):
 *   registered R ─ confirm c ─▶ confirmed C = R·c ─ deliver d ─▶ delivered D = C·d,  returned F = C − D
 *   revenue            = D × price
 *   product cost       = D × cogs                     (per DELIVERED — returned items go back to stock)
 *   outbound shipping  = C × shipping                 (per CONFIRMED — every shipped order pays it)
 *   return / RTO cost  = F × returnCost               (per RETURNED)
 *   collection fee     = D × (price × fee% + fixed)   (per DELIVERED — only collected orders pay it)
 *   ad spend           = monthly total                (spread per REGISTERED order)
 *   contribution before ads = revenue − product − shipping − returns − fees
 *   contribution after ads  = contribution before ads − ad spend
 *   max ad cost per registered order (break-even) = contribution before ads ÷ R
 *   real ROAS = revenue ÷ ad spend · real CPA = ad spend ÷ D
 *   break-even delivery rate d* = (shipping + returnCost + adSpend ÷ C) ÷ (unit margin + shipping + returnCost)
 *     where unit margin = price − cogs − shipping − price × fee% − fixed fee
 *
 * Same maths as skills/mena-ads/scripts/ads_calc.py — the mapping (see toAdsCalc):
 *   cod:       --spend adSpend --orders R --aov price --confirm c --deliver d --cogs cogs --ship-out shipping
 *              --return-cost returnCost --fees fee%/100 --other fixedFee
 *              real_roas = realRoas · real_cpa = realCpa · net_profit = contributionAfterAds
 *              breakeven_delivery_rate = breakEvenDeliveryPct / 100
 *   breakeven: --price price --cogs cogs --shipping shipping --fees fee%/100 --other fixedFee --confirm c
 *              --deliver d --return-cost returnCost
 *              breakeven_cpa_per_placed_order = maxAdCostPerRegistered
 *              breakeven_cpa_per_delivered_order = maxAdCostPerDelivered
 *   (Rates are passed as fractions: ads_calc reads a fee of "0.5" as 0.5 = 50%, so never pass percents there.)
 */
(function (root) {
  const FIELDS = [
    { key: "price", ar: "سعر البيع", en: "Selling price", unit: "money", basis: "delivered", required: true, positive: true },
    { key: "cogs", ar: "تكلفة المنتج", en: "Product cost", unit: "money", basis: "delivered", required: true },
    { key: "orders", ar: "الأوردرات المسجّلة في الشهر", en: "Registered orders per month", unit: "orders", basis: "registered", required: true },
    { key: "confirmPct", ar: "Confirmation Rate", en: "Confirmation rate", unit: "% of registered", basis: "registered", required: true, pct: true },
    { key: "deliverPct", ar: "Delivery Rate", en: "Delivery rate", unit: "% of confirmed", basis: "confirmed", required: true, pct: true },
    { key: "shipping", ar: "شحن الذهاب", en: "Outbound shipping", unit: "money", basis: "confirmed" },
    { key: "returnCost", ar: "تكلفة المرتجع", en: "Return / RTO cost", unit: "money", basis: "returned" },
    { key: "codFeePct", ar: "COD Fee %", en: "Collection / COD fee %", unit: "% of price", basis: "delivered", pct: true },
    { key: "codFeeFixed", ar: "الـ COD Fee الثابتة", en: "Collection / COD fee (fixed)", unit: "money", basis: "delivered" },
    { key: "adSpend", ar: "الـ Ad Spend في الشهر", en: "Ad spend per month", unit: "money", basis: "registered", required: true },
  ];

  /** Demo defaults = the `cod` example in skills/mena-ads/SKILL.md plus the 3% fee from its `breakeven` example.
   *  Educational, fictional. */
  const DEMO = { price: 499, cogs: 150, orders: 400, confirmPct: 85, deliverPct: 78, shipping: 45,
    returnCost: 30, codFeePct: 3, codFeeFixed: 0, adSpend: 20000 };

  const BASIS = {
    registered: { ar: "لكل أوردر مسجّل", en: "per registered order" },
    confirmed: { ar: "لكل أوردر مؤكد (اتشحن)", en: "per confirmed (shipped) order" },
    delivered: { ar: "لكل أوردر متسلّم", en: "per delivered order" },
    returned: { ar: "لكل أوردر مرتجع", en: "per returned order" },
  };

  function toNumber(v) {
    if (v === null || v === undefined) return null;
    if (typeof v === "string") {
      const t = v.trim().replace(/,/g, "");
      if (t === "") return null;
      v = Number(t);
    }
    return typeof v === "number" ? v : NaN;
  }

  /** Validate and normalise. Returns {ok:true, input} or {ok:false, errors:[{field, code, ar, en}]}. */
  function validate(raw) {
    const errors = [];
    const input = {};
    const src = raw && typeof raw === "object" ? raw : {};
    FIELDS.forEach((f) => {
      const n = toNumber(src[f.key]);
      const err = (code, ar, en) => errors.push({ field: f.key, code, ar: f.ar + ": " + ar, en: f.en + ": " + en });
      if (n === null) {
        if (f.required) err("required", "مطلوب", "required");
        else input[f.key] = 0;
        return;
      }
      if (!Number.isFinite(n)) return err("not_a_number", "لازم يكون رقم", "must be a number");
      if (n < 0) return err("negative", "مينفعش يكون بالسالب", "cannot be negative");
      if (f.positive && n === 0) return err("zero", "لازم يكون أكبر من صفر", "must be greater than zero");
      if (f.pct && n > 100) return err("over_100", "نسبة من 0 لـ 100", "a percentage from 0 to 100");
      input[f.key] = n;
    });
    return errors.length ? { ok: false, errors } : { ok: true, input };
  }

  function div(a, b) { return b > 0 ? a / b : null; }

  /** Full monthly economics. Never returns NaN/Infinity: undefined ratios are null with a warning. */
  function compute(raw) {
    const v = validate(raw);
    if (!v.ok) return v;
    const x = v.input;
    const c = x.confirmPct / 100, d = x.deliverPct / 100, fee = x.codFeePct / 100;
    const R = x.orders, C = R * c, D = C * d, F = C - D;
    const revenue = D * x.price;
    const feePerDelivered = x.price * fee + x.codFeeFixed;
    const costs = {
      product: D * x.cogs,
      shipping: C * x.shipping,
      returns: F * x.returnCost,
      codFee: D * feePerDelivered,
      ads: x.adSpend,
    };
    const beforeAds = revenue - costs.product - costs.shipping - costs.returns - costs.codFee;
    const afterAds = beforeAds - x.adSpend;
    const unitMargin = x.price - x.cogs - x.shipping - feePerDelivered;
    const denom = unitMargin + x.shipping + x.returnCost;
    let beDelivery = null;
    if (C > 0 && denom > 0) beDelivery = ((x.shipping + x.returnCost + x.adSpend / C) / denom) * 100;

    const allocation = [
      { key: "product", ar: "تكلفة المنتج", en: "Product cost", basis: "delivered", perUnit: x.cogs, units: D, total: costs.product },
      { key: "shipping", ar: "شحن الذهاب", en: "Outbound shipping", basis: "confirmed", perUnit: x.shipping, units: C, total: costs.shipping },
      { key: "returns", ar: "تكلفة المرتجع", en: "Return / RTO cost", basis: "returned", perUnit: x.returnCost, units: F, total: costs.returns },
      { key: "codFee", ar: "COD Fee", en: "Collection / COD fee", basis: "delivered", perUnit: feePerDelivered, units: D, total: costs.codFee },
      { key: "ads", ar: "الإعلانات", en: "Ad spend", basis: "registered", perUnit: div(x.adSpend, R), units: R, total: costs.ads },
    ];

    const warnings = [];
    const warn = (code, ar, en) => warnings.push({ code, ar, en });
    if (R === 0) warn("zero_orders", "مفيش أوردرات مسجّلة: الأرقام لكل أوردر مش محسوبة، والـ Ad Spend كله خسارة.",
      "No registered orders: per-order numbers are undefined and all ad spend is a loss.");
    else if (D === 0) warn("zero_delivered", "مفيش أوردرات متسلّمة (الـ Confirmation Rate أو الـ Delivery Rate = 0): مفيش Revenue، والشحن والمرتجع والإعلانات خسارة.",
      "No delivered orders (confirmation or delivery is 0): no revenue; shipping, returns and ads are all loss.");
    if (unitMargin <= 0) warn("negative_unit_margin", "الأوردر المتسلّم نفسه خسران قبل الإعلانات: صلّح السعر أو التكاليف الأول.",
      "Each delivered order loses money before ads: fix price or costs first.");
    if (R > 0 && beforeAds <= 0) warn("loses_before_ads", "الأوردر المسجّل خسران حتى من غير إعلانات: مفيش CPA ينفع.",
      "Each registered order loses money even before ads: no CPA can work.");
    else if (afterAds < 0) warn("loss_after_ads", "خسارة بعد الإعلانات.", "Loss after ads.");
    if (beDelivery !== null && beDelivery > 100) warn("be_delivery_unreachable", "حتى لو كل الأوردرات المؤكدة اتسلّمت، مش هتغطي الـ Ad Spend ده.",
      "Even 100% delivery would not cover this ad spend.");

    return {
      ok: true,
      input: x,
      units: { registered: R, confirmed: C, delivered: D, returned: F },
      revenue,
      costs,
      allocation,
      unitMarginPerDelivered: unitMargin,
      contributionBeforeAds: beforeAds,
      contributionAfterAds: afterAds,
      perDelivered: D > 0 ? { revenue: x.price, beforeAds: beforeAds / D, afterAds: afterAds / D } : null,
      maxAdCostPerRegistered: R > 0 ? beforeAds / R : null,
      maxAdCostPerDelivered: D > 0 ? beforeAds / D : null,
      currentAdCostPerRegistered: div(x.adSpend, R),
      realCpa: div(x.adSpend, D),
      realRoas: div(revenue, x.adSpend),
      breakEvenDeliveryPct: beDelivery,
      warnings,
    };
  }

  /** Delivery-rate sensitivity: same inputs, delivery rate replaced. Includes the current rate (isCurrent). */
  function sensitivity(raw, pcts) {
    const v = validate(raw);
    if (!v.ok) return v;
    const list = (pcts || [40, 50, 60, 70, 80, 90, 100]).slice();
    if (list.indexOf(v.input.deliverPct) === -1) list.push(v.input.deliverPct);
    list.sort((a, b) => a - b);
    const rows = list.filter((p) => p >= 0 && p <= 100).map((p) => {
      const r = compute(Object.assign({}, v.input, { deliverPct: p }));
      return { deliverPct: p, isCurrent: p === v.input.deliverPct, delivered: r.units.delivered,
        contributionAfterAds: r.contributionAfterAds, perDelivered: r.perDelivered ? r.perDelivered.afterAds : null,
        realRoas: r.realRoas, maxAdCostPerRegistered: r.maxAdCostPerRegistered };
    });
    return { ok: true, rows };
  }

  /** Shareable scenario (#s=): only the form fields + currency label. */
  function toState(raw, currency) {
    const s = { v: 1 };
    FIELDS.forEach((f) => { const n = toNumber(raw && raw[f.key]); if (n !== null && Number.isFinite(n)) s[f.key] = n; });
    if (currency) s.cur = String(currency).slice(0, 8);
    return s;
  }
  function fromState(s) {
    if (!s || typeof s !== "object") return null;
    const out = {};
    FIELDS.forEach((f) => { if (typeof s[f.key] === "number" && Number.isFinite(s[f.key])) out[f.key] = s[f.key]; });
    if (typeof s.cur === "string") out.cur = s.cur.slice(0, 8);
    return out;
  }

  /** The written-down mapping to ads_calc.py, as runnable commands. */
  function toAdsCalc(raw) {
    const v = validate(raw);
    if (!v.ok) return v;
    const x = v.input;
    const f = (n) => String(Math.round(n * 1e6) / 1e6);
    const fees = f(x.codFeePct / 100), c = f(x.confirmPct / 100), d = f(x.deliverPct / 100);
    return {
      ok: true,
      cod: ["cod", "--spend", f(x.adSpend), "--orders", f(x.orders), "--aov", f(x.price), "--confirm", c, "--deliver", d,
        "--cogs", f(x.cogs), "--ship-out", f(x.shipping), "--return-cost", f(x.returnCost), "--fees", fees, "--other", f(x.codFeeFixed)],
      breakeven: ["breakeven", "--price", f(x.price), "--cogs", f(x.cogs), "--shipping", f(x.shipping), "--fees", fees,
        "--other", f(x.codFeeFixed), "--confirm", c, "--deliver", d, "--return-cost", f(x.returnCost)],
      fields: { real_roas: "realRoas", real_cpa: "realCpa", net_profit: "contributionAfterAds",
        breakeven_delivery_rate: "breakEvenDeliveryPct / 100", breakeven_cpa_per_placed_order: "maxAdCostPerRegistered",
        breakeven_cpa_per_delivered_order: "maxAdCostPerDelivered" },
      note: "ads_calc rejects a confirmation or delivery rate of 0; the tools handle 0 with a warning instead.",
    };
  }

  const api = { FIELDS, DEMO, BASIS, validate, compute, sensitivity, toState, fromState, toAdsCalc };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GMOSEcon = api;
})(typeof window !== "undefined" ? window : globalThis);
