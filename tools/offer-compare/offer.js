/* Offer Compare — pure logic. Mirrors skills/offer-lab/scripts/offer_calc.py line by line
   (same formulas, same order of operations, same statuses). Formulas and units:
   skills/offer-lab/references/formulas.md. All rates here are shares (0–1); money is one currency.

   margin per placed order  m = (1 − r) × ((V + F) × (1 − f) − u × C) − S − r × R
   contribution per 100     K = 100 × c × m − 100 × a
   break-even CVR           c* = c_base × m_base ÷ m_offer   (none when m_offer ≤ 0)
   break-even AOV           V̄* = ((m* + S + r×R) ÷ (1 − r) − F̄ × (1 − f)) ÷ (1 − f − k_c),  m* = c_base × m_base ÷ c_offer
*/
(function (root) {
  "use strict";
  var VISITS = 100;
  var RATE_KEYS_BASE = ["payment_fee", "return_rate", "cvr"];
  var RATE_KEYS_OFFER = ["percent", "qualify_share", "attach_rate", "cvr", "return_rate", "payment_fee"];

  function isNum(v) { return typeof v === "number" && isFinite(v); }
  function has(o, k) { return o[k] !== undefined && o[k] !== null; }

  /** 0.07, 7, "7%" → 0.07. Strings ending in % are percents; bare numbers above 1 are percents. */
  function toRate(x) {
    if (x === undefined || x === null) return null;
    if (typeof x === "string") {
      var s = x.trim();
      if (s.slice(-1) === "%") return Number(s.slice(0, -1)) / 100;
      x = Number(s);
    }
    x = Number(x);
    return x > 1 ? x / 100 : x;
  }

  function normalise(scenario) {
    var base = Object.assign({}, (scenario && scenario.baseline) || {});
    RATE_KEYS_BASE.forEach(function (k) { if (has(base, k)) base[k] = toRate(base[k]); });
    var offers = ((scenario && scenario.offers) || []).map(function (o) {
      o = Object.assign({}, o);
      RATE_KEYS_OFFER.forEach(function (k) { if (has(o, k)) o[k] = toRate(o[k]); });
      return o;
    });
    return { currency: (scenario && scenario.currency) || "", baseline: base, offers: offers };
  }

  function segmentMargin(units, value, feeCharged, b, f, r) {
    var collected = value + feeCharged;
    var delivered = collected * (1 - f) - units * b.product_cost;
    return (1 - r) * delivered - b.shipping_cost - r * b.return_cost;
  }

  function checkRate(name, v, lowOpen) {
    if (!isNum(v)) return name + " is missing or not a number";
    if (v < 0 || v > 1 || (lowOpen && v === 0)) {
      return name + " must be " + (lowOpen ? "above 0% and at most 100%" : "between 0% and 100%");
    }
    return null;
  }

  function checkMoney(name, v, positive) {
    if (!isNum(v)) return name + " is missing or not a number";
    if (v < 0 || (positive && v === 0)) return name + " must be " + (positive ? "above 0" : "0 or more");
    return null;
  }

  function withDefaults(b) {
    b = Object.assign({}, b);
    [["shipping_fee", 0], ["return_cost", 0], ["units_per_order", 1], ["ad_cost_per_visit", 0],
     ["payment_fee", 0], ["return_rate", 0]].forEach(function (kd) { if (!has(b, kd[0])) b[kd[0]] = kd[1]; });
    return b;
  }

  function validateBaseline(b) {
    var money = [["price", true], ["product_cost", false], ["shipping_cost", false], ["shipping_fee", false],
                 ["return_cost", false], ["units_per_order", true], ["ad_cost_per_visit", false]];
    for (var i = 0; i < money.length; i++) {
      var e = checkMoney(money[i][0], b[money[i][0]], money[i][1]);
      if (e) return "baseline: " + e;
    }
    var rates = [["payment_fee", false], ["return_rate", false], ["cvr", true]];
    for (var j = 0; j < rates.length; j++) {
      var e2 = checkRate(rates[j][0], b[rates[j][0]], rates[j][1]);
      if (e2) return "baseline: " + e2;
    }
    return null;
  }

  /** [[share, units, value, fee], …] or an error string. */
  function offerSegments(o, b) {
    var P = b.price, q = b.units_per_order, F = b.shipping_fee, t = o.type, err;
    if (t === "baseline") return [[1, q, P * q, F]];
    if (t === "discount") {
      var pct = has(o, "percent") ? o.percent : null, amt = has(o, "amount") ? o.amount : null, unit;
      if (pct === null && amt === null) return "discount needs percent or amount";
      if (pct !== null && amt !== null) return "discount takes percent or amount, not both";
      if (pct !== null) {
        err = checkRate("percent", pct, false); if (err) return err;
        unit = P * (1 - pct);
      } else {
        err = checkMoney("amount", amt, false); if (err) return err;
        unit = P - amt;
      }
      if (unit <= 0) return "the discount leaves a unit price of 0 or less";
      return [[1, q, unit * q, F]];
    }
    if (t === "free_shipping") {
      var T = has(o, "threshold") ? o.threshold : null;
      if (T === null || T === 0) return [[1, q, P * q, 0]];
      err = checkMoney("threshold", T, true); if (err) return err;
      var s = has(o, "qualify_share") ? o.qualify_share : null;
      if (s === null) return "free shipping with a threshold needs qualify_share (share of orders that reach it)";
      err = checkRate("qualify_share", s, false); if (err) return err;
      var uq = has(o, "units_qualifying") ? o.units_qualifying : null;
      if (uq === null) {
        uq = Math.max(q, Math.ceil(T / P - 1e-12));
      } else {
        err = checkMoney("units_qualifying", uq, true); if (err) return err;
        if (uq * P < T - 1e-9) return "units_qualifying × price is below the threshold";
      }
      return [[s, uq, uq * P, 0], [1 - s, q, P * q, F]];
    }
    if (t === "bundle") {
      var n = o.bundle_units, B = o.bundle_price, at = o.attach_rate;
      err = checkMoney("bundle_units", n, true) || checkMoney("bundle_price", B, true) || checkRate("attach_rate", at, false);
      if (err) return err;
      return [[at, n, B, F], [1 - at, q, P * q, F]];
    }
    return "unknown offer type: '" + t + "' (use discount, free_shipping or bundle)";
  }

  function sum(segs, fn) { var s = 0; segs.forEach(function (g) { s += fn(g); }); return s; }

  function evaluate(o, b, baseRow) {
    var name = o.name || o.type;
    var segs = offerSegments(o, b);
    if (typeof segs === "string") return { name: name, type: o.type, error: segs };
    var cvrGiven = has(o, "cvr");
    var c = cvrGiven ? o.cvr : b.cvr;
    var f = has(o, "payment_fee") ? o.payment_fee : b.payment_fee;
    var r = has(o, "return_rate") ? o.return_rate : b.return_rate;
    var checks = [["cvr", c, true], ["payment_fee", f, false], ["return_rate", r, false]];
    for (var i = 0; i < checks.length; i++) {
      var e = checkRate(checks[i][0], checks[i][1], checks[i][2]);
      if (e) return { name: name, type: o.type, error: e };
    }
    var m = sum(segs, function (g) { return g[0] * segmentMargin(g[1], g[2], g[3], b, f, r); });
    var units = sum(segs, function (g) { return g[0] * g[1]; });
    var aov = sum(segs, function (g) { return g[0] * g[2]; });
    var feeAvg = sum(segs, function (g) { return g[0] * g[3]; });
    var costAvg = sum(segs, function (g) { return g[0] * g[1] * b.product_cost; });
    var orders = VISITS * c;
    var ads = VISITS * b.ad_cost_per_visit;
    var contrib = orders * m - ads;
    var row = {
      name: name, type: o.type, cvr: c, cvr_is_assumption: (o.type !== "baseline" && !cvrGiven),
      payment_fee: f, return_rate: r, units_per_order: units, aov: aov, order_value: aov + feeAvg,
      margin_per_order: m, orders_per_100: orders, contribution_before_ads_per_100: orders * m,
      ad_cost_per_100: ads, contribution_per_100: contrib,
      ads_breakeven_cvr: (b.ad_cost_per_visit > 0 && m > 0) ? b.ad_cost_per_visit / m : null
    };
    if (!baseRow) {
      row.delta_vs_baseline_per_100 = 0; row.breakeven_cvr = c; row.breakeven_status = "baseline";
      row.required_lift = 0; row.breakeven_aov = null; row.breakeven_aov_status = "n/a";
      return row;
    }
    var cb = baseRow.cvr, mb = baseRow.margin_per_order, be, status;
    row.delta_vs_baseline_per_100 = contrib - baseRow.contribution_per_100;
    if (m <= 0) { be = null; status = "no_breakeven"; }
    else if (cb * mb <= 0) { be = 0; status = "any_cvr"; }
    else { be = cb * mb / m; status = be > 1 ? "above_100" : "ok"; }
    row.breakeven_cvr = be;
    row.breakeven_status = status;
    row.required_lift = (status === "ok" || status === "above_100") ? (be / cb - 1) : null;

    var hasAov = o.type === "bundle" || (o.type === "free_shipping" && !!o.threshold);
    if (!hasAov) { row.breakeven_aov = null; row.breakeven_aov_status = "n/a"; }
    else {
      var k = 1 - f - (costAvg / aov);
      if (r >= 1 || k <= 0) { row.breakeven_aov = null; row.breakeven_aov_status = "no_breakeven"; }
      else {
        var target = cb * mb / c;
        var v = ((target + b.shipping_cost + r * b.return_cost) / (1 - r) - feeAvg * (1 - f)) / k;
        if (v <= 0) { row.breakeven_aov = 0; row.breakeven_aov_status = "any_aov"; }
        else { row.breakeven_aov = v; row.breakeven_aov_status = "ok"; }
      }
    }
    return row;
  }

  /** Full comparison on shares (run normalise() first on user input). Returns {error} on bad input. */
  function compare(scenario) {
    if (!scenario || typeof scenario !== "object" || !scenario.baseline || typeof scenario.baseline !== "object") {
      return { error: "scenario needs a baseline object" };
    }
    var b = withDefaults(scenario.baseline);
    var err = validateBaseline(b);
    if (err) return { error: err };
    var offers = scenario.offers || [];
    if (!offers.length) return { error: "add at least one offer (discount, free_shipping or bundle)" };
    var base = evaluate({ type: "baseline", name: "baseline" }, b, null);
    var rows = offers.map(function (o) { return evaluate(o, b, base); });
    var bestI = -1, bestV = base.contribution_per_100;
    rows.forEach(function (r, i) {
      if (!r.error && r.contribution_per_100 > bestV + 1e-12) { bestI = i; bestV = r.contribution_per_100; }
    });
    return {
      currency: scenario.currency || "", visits: VISITS, baseline: base, offers: rows,
      winner_index: bestI, winner: bestI < 0 ? base.name : rows[bestI].name,
      winner_uses_assumed_cvr: bestI >= 0 && rows[bestI].cvr_is_assumption
    };
  }

  function pickOfferForTest(result, index) {
    if (index !== undefined && index !== null) {
      return (index >= 0 && index < result.offers.length) ? index : null;
    }
    var best = null, bestLift = null;
    result.offers.forEach(function (r, i) {
      if (r.error || (r.breakeven_status !== "ok" && r.breakeven_status !== "any_cvr")) return;
      var lift = r.required_lift !== null ? r.required_lift : -1;
      if (best === null || lift < bestLift) { best = i; bestLift = lift; }
    });
    return best;
  }

  function fmt6(x) { return String(Number(x.toPrecision(6))); }

  /** Numbers for an Experiment Coach card, same as offer_calc.py experiment --json. */
  function experimentPlan(result, index, dailyVisitors) {
    if (result.error) return { error: result.error };
    var i = pickOfferForTest(result, index);
    if (i === null) return { error: "no offer can break even; fix the offer's economics before testing it" };
    var o = result.offers[i], b = result.baseline;
    if (o.error) return { error: o.error };
    if (o.breakeven_status === "no_breakeven") return { error: "'" + o.name + "' loses money on every order; no conversion rate makes it pay. Don't test it." };
    if (o.breakeven_status === "above_100") return { error: "'" + o.name + "' needs more than 100% conversion to match today. Don't test it." };
    var cb = b.cvr, be = o.breakeven_cvr, mde = Math.abs(be - cb);
    var cmd = null;
    if (mde > 0 && cb + mde < 1) {
      cmd = "python3 skills/experiment-coach/scripts/exp_calc.py ab --baseline " + fmt6(cb) + " --mde " + fmt6(mde);
      if (dailyVisitors) cmd += " --daily-visitors " + String(dailyVisitors);
    }
    return {
      offer_index: i, offer: o.name, baseline_cvr: cb, breakeven_cvr: be, mde_absolute: mde,
      direction: be > cb ? "rise" : "not_fall_below", exp_calc_command: cmd,
      baseline_contribution_per_100: b.contribution_per_100,
      offer_margin_per_order: o.margin_per_order, baseline_margin_per_order: b.margin_per_order,
      return_rate: o.return_rate, aov: o.aov, baseline_aov: b.aov
    };
  }

  var api = { VISITS: VISITS, toRate: toRate, normalise: normalise, segmentMargin: segmentMargin,
              offerSegments: offerSegments, evaluate: evaluate, compare: compare,
              pickOfferForTest: pickOfferForTest, experimentPlan: experimentPlan };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.OfferCalc = api;
})(typeof window !== "undefined" ? window : globalThis);
