// Tests for tools/offer-compare/offer.js — same hand-checked cases as tests/test_offer.py.
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const oc = require("../../tools/offer-compare/offer.js");

// price 300, cost 120, shipping cost 40, fee charged 30, payment fee 2%, returns 20% at 25, CVR 2%, ads 1.5/visit
//   baseline m = 0.8 × (330 × 0.98 − 120) − 45 = 117.72; contribution per 100 = 2 × 117.72 − 150 = 85.44
//   10% off  m = 0.8 × (300 × 0.98 − 120) − 45 = 94.20; break-even CVR = 0.02 × 117.72 ÷ 94.2
const BASE = { price: 300, product_cost: 120, shipping_cost: 40, shipping_fee: 30, payment_fee: 0.02,
  return_rate: 0.2, return_cost: 25, cvr: 0.02, units_per_order: 1, ad_cost_per_visit: 1.5 };
const run = (offers, over = {}) => oc.compare({ currency: "EGP", baseline: { ...BASE, ...over }, offers });
const close = (a, b, tol = 1e-9) => assert.ok(Math.abs(a - b) <= tol, `${a} vs ${b}`);

test("hand-checked baseline and 10% discount", () => {
  const r = run([{ type: "discount", percent: 0.1 }]);
  close(r.baseline.margin_per_order, 117.72);
  close(r.baseline.contribution_per_100, 85.44);
  const d = r.offers[0];
  close(d.margin_per_order, 94.2);
  close(d.contribution_per_100, 38.4);
  close(d.breakeven_cvr, 0.02 * 117.72 / 94.2);
  assert.equal(d.breakeven_status, "ok");
  assert.equal(d.cvr_is_assumption, true);
});

test("discount amount equals the same percent", () => {
  close(run([{ type: "discount", amount: 30 }]).offers[0].margin_per_order, 94.2);
});

test("bundle margin and break-even AOV", () => {
  const u = run([{ type: "bundle", bundle_units: 2, bundle_price: 500, attach_rate: 0.3 }]).offers[0];
  close(u.margin_per_order, 135.96);
  close(u.aov, 360);
  close(u.breakeven_aov, 174 / (0.98 - 156 / 360));
});

test("threshold free shipping", () => {
  const f = run([{ type: "free_shipping", threshold: 500, qualify_share: 0.4 }]).offers[0];
  close(f.margin_per_order, 163.992);
  close(f.aov, 420);
  close(f.breakeven_aov, 185.76 / 0.58);
  assert.match(run([{ type: "free_shipping", threshold: 500 }]).offers[0].error, /qualify_share/);
});

test("zero and negative margin: no break-even, never Infinity", () => {
  const neg = run([{ type: "discount", percent: 0.6 }]).offers[0];
  assert.ok(neg.margin_per_order < 0);
  assert.equal(neg.breakeven_status, "no_breakeven");
  assert.equal(neg.breakeven_cvr, null);
  const zero = run([{ type: "discount", amount: 50 }], { price: 100, product_cost: 50, shipping_cost: 0,
    shipping_fee: 0, payment_fee: 0, return_rate: 0, return_cost: 0 }).offers[0];
  assert.equal(zero.margin_per_order, 0);
  assert.equal(zero.breakeven_status, "no_breakeven");
  const allBack = run([{ type: "bundle", bundle_units: 2, bundle_price: 500, attach_rate: 0.3 }], { return_rate: 1 });
  assert.equal(allBack.offers[0].breakeven_aov_status, "no_breakeven");
  const text = JSON.stringify(allBack);
  assert.ok(!text.includes("NaN") && !text.includes("Infinity"));
});

test("bad inputs return an error object", () => {
  for (const over of [{ price: 0 }, { price: -5 }, { cvr: 0 }, { cvr: 1.5 }, { return_rate: -0.1 },
    { product_cost: null }, { price: NaN }, { price: "" }]) {
    assert.ok(run([{ type: "discount", percent: 0.1 }], over).error, JSON.stringify(over));
  }
  assert.ok(oc.compare({ baseline: BASE, offers: [] }).error);
  assert.ok(oc.compare({}).error);
  assert.ok(oc.compare(null).error);
  assert.ok(run([{ type: "coupon" }]).offers[0].error);
});

test("rates and experiment command", () => {
  close(oc.toRate("7%"), 0.07);
  close(oc.toRate(7), 0.07);
  const p = oc.experimentPlan(run([{ type: "discount", percent: 0.1 }]), 0, 800);
  assert.equal(p.direction, "rise");
  assert.ok(p.exp_calc_command.includes("exp_calc.py ab --baseline 0.02 --mde 0.00499363 --daily-visitors 800"));
  assert.ok(oc.experimentPlan(run([{ type: "discount", percent: 0.6 }])).error);
});
