// Tests for tools/if-it-were-your-money/cases.js — case data, share links, answer never in the blind link.
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const G = require("../../tools/if-it-were-your-money/cases.js");
const E = require("../../tools/shared/econ.js");
const S = require("../../tools/shared/share.js");
const hashOf = (params) => S.buildUrl("https://x.test/t/index.html", params).split("#")[1];

test("3-5 cases, each valid and computable", () => {
  assert.ok(G.CASES.length >= 3 && G.CASES.length <= 5);
  const ids = new Set();
  for (const c of G.CASES) {
    assert.ok(!ids.has(c.id), "duplicate id " + c.id);
    ids.add(c.id);
    assert.match(c.id, /^k\d+$/, "ids stay neutral");
    assert.ok(c.title && c.story && c.currency && c.days > 0);
    for (const k of ["spend", "purchases", "price", "ctr", "frequency", "cpm"]) assert.ok(c.dashboard[k] > 0, c.id + " " + k);
    assert.equal(c.econ.adSpend, c.dashboard.spend, c.id + ": ad spend matches the dashboard");
    assert.equal(c.econ.price, c.dashboard.price);
    const t = G.truth(c);
    assert.equal(t.ok, true, c.id + " " + JSON.stringify(t.errors));
    assert.ok(Number.isFinite(t.contributionAfterAds));
    assert.ok(G.DECISIONS[c.answer.best]);
    c.answer.ok.forEach((d) => assert.ok(G.DECISIONS[d]));
    assert.ok(!c.answer.ok.includes(c.answer.best));
    c.answer.keyData.forEach((k) => assert.ok(G.DATA_POINTS.some((p) => p.key === k), c.id + " keyData " + k));
    assert.ok(c.answer.why.length > 40);
    for (const p of G.DATA_POINTS) assert.ok(String(p.value(c)).length > 0, c.id + " " + p.key);
  }
});

test("answers agree with the economics", () => {
  for (const c of G.CASES) {
    const t = G.truth(c);
    if (c.answer.best === "scale") assert.ok(t.contributionAfterAds > 0, c.id);
    if (c.answer.best === "stop") assert.ok(t.contributionAfterAds < 0, c.id);
  }
  // the k1 lesson: platform ROAS looks fine, real profit is negative
  const k1 = G.getCase("k1");
  assert.ok(G.dashboardView(k1).roas > 2.5);
  assert.ok(G.truth(k1).contributionAfterAds < 0);
});

test("reveal: max 3 picks, a paired point is free", () => {
  let r = G.reveal([], "deliverPct");
  assert.deepEqual(r.sort(), ["deliverPct", "returnRate"]);
  assert.equal(G.picksUsed(r), 1);
  r = G.reveal(r, "cogs");
  r = G.reveal(r, "cpmTrend");
  assert.equal(G.picksUsed(r), 3);
  assert.equal(G.reveal(r, "ctrTrend"), null);
  assert.deepEqual(G.reveal(r, "cogs"), r);
  assert.equal(G.reveal([], "nope"), null);
});

test("judge levels", () => {
  const k1 = G.getCase("k1");
  assert.equal(G.judge(k1, "stop", []).level, "held");
  assert.equal(G.judge(k1, "more", []).level, "partly");
  assert.equal(G.judge(k1, "scale", []).level, "not");
  assert.deepEqual(G.judge(k1, "stop", ["deliverPct"]).keyDataSeen, ["deliverPct"]);
  assert.equal(G.judge(k1, "bogus", []), null);
});

test("blind link carries only the case id; no answer", () => {
  for (const c of G.CASES) {
    const h = hashOf(G.blindParams(c.id));
    assert.equal(h, "c=" + c.id);
    const decoded = decodeURIComponent(h);
    for (const word of ["scale", "stop", "more", c.answer.why.slice(0, 20), String(c.econ.deliverPct), String(c.econ.cogs)]) {
      assert.ok(!decoded.includes("=" + word) && !decoded.includes(word + "&"), c.id + " leaks " + word);
    }
    const p = G.parseHash("#" + h);
    assert.equal(p.caseId, c.id);
    assert.equal(p.friend, null);
  }
});

test("compare link round trip carries the friend's decision only", () => {
  const h = hashOf(G.compareParams("k3", "more", ["frequencyTrend", "ctrTrend", "evil"]));
  const p = G.parseHash("#" + h);
  assert.equal(p.caseId, "k3");
  assert.deepEqual(p.friend, { d: "more", r: ["frequencyTrend", "ctrTrend"] });
  const payload = S.decodeState(S.readHash("#" + h, "a"));
  assert.deepEqual(Object.keys(payload).sort(), ["d", "r"]);
  assert.ok(!JSON.stringify(payload).includes(G.getCase("k3").answer.why.slice(0, 15)));
});

test("bad hashes are ignored safely", () => {
  assert.deepEqual(G.parseHash(""), { caseId: null, friend: null });
  assert.deepEqual(G.parseHash("#c=zzz"), { caseId: null, friend: null });
  assert.equal(G.parseHash("#c=k2&a=%%%").friend, null);
  assert.equal(G.parseHash("#c=k2&a=" + S.encodeState({ d: "yolo" })).friend, null);
});

test("profit-calculator link pre-fills the case numbers", () => {
  const c = G.getCase("k2");
  const s = E.fromState(S.decodeState(G.profitParams(c).s));
  assert.equal(s.cur, "SAR");
  for (const f of E.FIELDS) assert.equal(s[f.key], c.econ[f.key]);
});
