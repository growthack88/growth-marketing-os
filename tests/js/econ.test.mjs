// Tests for tools/shared/econ.js — COD unit economics shared by order-profit and the challenge.
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const require = createRequire(import.meta.url);
const E = require("../../tools/shared/econ.js");
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const close = (a, b, tol = 0.01) => assert.ok(Math.abs(a - b) <= tol, `${a} != ${b}`);

test("hand-checked case (SKILL.md numbers, 3% fee)", () => {
  // 400 registered × 85% = 340 confirmed × 78% = 265.2 delivered, 74.8 returned
  // revenue 265.2 × 499 = 132,334.8
  // product 265.2 × 150 = 39,780 · shipping 340 × 45 = 15,300 · returns 74.8 × 30 = 2,244
  // fee 265.2 × 14.97 = 3,970.044 · before ads = 71,040.756 · after 20,000 ads = 51,040.756
  // per delivered after ads = 51,040.756 / 265.2 = 192.46 · max ad / registered = 71,040.756 / 400 = 177.60
  // real ROAS = 132,334.8 / 20,000 = 6.617 · real CPA = 20,000 / 265.2 = 75.41
  const r = E.compute(E.DEMO);
  assert.equal(r.ok, true);
  close(r.units.delivered, 265.2);
  close(r.units.returned, 74.8);
  close(r.revenue, 132334.8);
  close(r.costs.shipping, 15300);
  close(r.costs.codFee, 3970.04);
  close(r.contributionBeforeAds, 71040.76);
  close(r.contributionAfterAds, 51040.76);
  close(r.perDelivered.afterAds, 192.46);
  close(r.maxAdCostPerRegistered, 177.60);
  close(r.maxAdCostPerDelivered, 267.88);
  close(r.realRoas, 6.617);
  close(r.realCpa, 75.41);
  // break-even delivery = (45 + 30 + 20000/340) / (289.03 + 45 + 30) = 133.82 / 364.03 = 36.76%
  close(r.breakEvenDeliveryPct, 36.76);
  const bases = Object.fromEntries(r.allocation.map((a) => [a.key, a.basis]));
  assert.deepEqual(bases, { product: "delivered", shipping: "confirmed", returns: "returned", codFee: "delivered", ads: "registered" });
});

test("same numbers as ads_calc.py cod / breakeven (the written mapping)", (t) => {
  const py = spawnSync("python3", ["--version"]);
  if (py.status !== 0) { t.skip("python3 not available"); return; }
  const inputs = [E.DEMO, { price: 380, cogs: 110, orders: 96, confirmPct: 92, deliverPct: 93, shipping: 25,
    returnCost: 30, codFeePct: 2.5, codFeeFixed: 4, adSpend: 12000 }];
  for (const inp of inputs) {
    const m = E.toAdsCalc(inp);
    const r = E.compute(inp);
    const run = (args) => JSON.parse(spawnSync("python3", ["skills/mena-ads/scripts/ads_calc.py", ...args, "--json"],
      { cwd: ROOT, encoding: "utf8" }).stdout);
    const cod = run(m.cod);
    close(cod.real_roas, r.realRoas);
    close(cod.real_cpa, r.realCpa);
    close(cod.net_profit, r.contributionAfterAds);
    close(cod.breakeven_delivery_rate, r.breakEvenDeliveryPct / 100, 0.0001);
    const be = run(m.breakeven);
    close(be.breakeven_cpa_per_placed_order, r.maxAdCostPerRegistered);
    close(be.breakeven_cpa_per_delivered_order, r.maxAdCostPerDelivered);
  }
});

test("zero orders: no NaN/Infinity, clear warning", () => {
  const r = E.compute({ ...E.DEMO, orders: 0 });
  assert.equal(r.ok, true);
  assert.equal(r.perDelivered, null);
  assert.equal(r.maxAdCostPerRegistered, null);
  assert.equal(r.realCpa, null);
  assert.equal(r.realRoas, 0);
  assert.equal(r.breakEvenDeliveryPct, null);
  assert.equal(r.contributionAfterAds, -20000);
  assert.ok(r.warnings.some((w) => w.code === "zero_orders"));
  assert.ok(!JSON.stringify(r).includes("NaN") && !JSON.stringify(r).includes("Infinity"));
  const s = E.sensitivity({ ...E.DEMO, orders: 0 });
  assert.ok(s.rows.every((row) => row.perDelivered === null));
});

test("zero delivery: losses only, clear warning", () => {
  const r = E.compute({ ...E.DEMO, deliverPct: 0 });
  assert.equal(r.ok, true);
  assert.equal(r.units.delivered, 0);
  assert.equal(r.revenue, 0);
  assert.equal(r.perDelivered, null);
  assert.equal(r.realCpa, null);
  // before ads = −(340 × 45) − (340 × 30) = −25,500 ; after = −45,500
  close(r.contributionAfterAds, -45500);
  assert.ok(r.warnings.some((w) => w.code === "zero_delivered"));
  assert.ok(r.warnings.some((w) => w.code === "loses_before_ads"));
  const c0 = E.compute({ ...E.DEMO, confirmPct: 0 });
  assert.equal(c0.breakEvenDeliveryPct, null);
  assert.ok(c0.warnings.some((w) => w.code === "zero_delivered"));
});

test("invalid inputs return an error object", () => {
  const cases = [
    [{ ...E.DEMO, price: 0 }, "price", "zero"],
    [{ ...E.DEMO, cogs: -1 }, "cogs", "negative"],
    [{ ...E.DEMO, confirmPct: 120 }, "confirmPct", "over_100"],
    [{ ...E.DEMO, adSpend: "" }, "adSpend", "required"],
    [{ ...E.DEMO, orders: "abc" }, "orders", "not_a_number"],
    [{ ...E.DEMO, shipping: Infinity }, "shipping", "not_a_number"],
  ];
  for (const [inp, field, code] of cases) {
    const r = E.compute(inp);
    assert.equal(r.ok, false);
    const e = r.errors.find((x) => x.field === field);
    assert.ok(e, `no error for ${field}`);
    assert.equal(e.code, code);
    assert.ok(e.ar && e.en);
  }
  assert.equal(E.compute(null).ok, false);
  // optional fields: blank means 0
  const r = E.compute({ ...E.DEMO, codFeePct: "", codFeeFixed: "", returnCost: "", shipping: "" });
  assert.equal(r.ok, true);
  assert.equal(r.input.shipping, 0);
});

test("sensitivity includes the current rate and grows with delivery", () => {
  const s = E.sensitivity(E.DEMO);
  assert.ok(s.rows.some((r) => r.isCurrent && r.deliverPct === 78));
  for (let i = 1; i < s.rows.length; i++) assert.ok(s.rows[i].contributionAfterAds > s.rows[i - 1].contributionAfterAds);
});

test("share state round trip keeps only form fields", () => {
  const share = require("../../tools/shared/share.js");
  const st = E.toState({ ...E.DEMO, secret: "x" }, "EGP");
  const back = E.fromState(share.decodeState(share.encodeState(st)));
  assert.equal(back.secret, undefined);
  assert.equal(back.cur, "EGP");
  for (const f of E.FIELDS) assert.equal(back[f.key], E.DEMO[f.key]);
  assert.equal(E.fromState(null), null);
});
