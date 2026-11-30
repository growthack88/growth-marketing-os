/* «فاضل كام من الأوردر؟» — DOM only. All maths lives in ../shared/econ.js (GMOSEcon). */
(function () {
  "use strict";
  const E = window.GMOSEcon;
  const S = window.GMOS;
  const $ = (id) => document.getElementById(id);
  const fieldsEl = $("fields");
  const curEl = $("cur");

  const HINTS = {
    price: "اللي العميل بيدفعه عند الاستلام",
    cogs: "تكلفة القطعة عليك",
    orders: "كل الأوردرات اللي اتسجلت في المتجر",
    confirmPct: "من الأوردرات المسجّلة، كام % أكّد على التليفون",
    deliverPct: "من الأوردرات المؤكدة، كام % اتسلّم واتدفع",
    shipping: "على كل أوردر اتشحن (اتسلّم أو رجع)",
    returnCost: "رجوع الشحنة + إعادة التغليف",
    codFeePct: "% من السعر على كل أوردر اتحصّل",
    codFeeFixed: "مبلغ ثابت على كل أوردر اتحصّل",
    adSpend: "كل الـ Ad Spend في الشهر",
  };

  function fmt(n, digits) {
    if (n === null || n === undefined || !Number.isFinite(n)) return "—";
    return n.toLocaleString("en-US", { maximumFractionDigits: digits === undefined ? 2 : digits,
      minimumFractionDigits: 0 });
  }
  function cur() { return (curEl.value || "").trim() || "EGP"; }
  function unitLabel(f) {
    if (f.unit === "money") return cur();
    if (f.unit === "orders") return "أوردر / شهر";
    return f.unit.replace("% of registered", "% من المسجّل").replace("% of confirmed", "% من المؤكد")
      .replace("% of price", "% من السعر");
  }

  // Build the form from GMOSEcon.FIELDS so labels, units and basis never drift from the maths.
  E.FIELDS.forEach((f) => {
    const wrap = document.createElement("div");
    const label = document.createElement("label");
    label.htmlFor = "f-" + f.key;
    label.textContent = f.ar;
    if (f.unit === "money") { // money fields show their allocation basis; rates and counts don't need one
      const badge = document.createElement("span");
      badge.className = "badge basis";
      badge.textContent = E.BASIS[f.basis].ar;
      label.appendChild(badge);
    }
    const hint = document.createElement("span");
    hint.className = "hint";
    hint.dataset.unitFor = f.key;
    label.appendChild(hint);
    const input = document.createElement("input");
    input.type = "number";
    input.inputMode = "decimal";
    input.id = "f-" + f.key;
    input.name = f.key;
    input.min = "0";
    if (f.pct) input.max = "100";
    input.step = "any";
    wrap.appendChild(label);
    wrap.appendChild(input);
    fieldsEl.appendChild(wrap);
  });

  function refreshHints() {
    E.FIELDS.forEach((f) => {
      const h = fieldsEl.querySelector('[data-unit-for="' + f.key + '"]');
      h.textContent = HINTS[f.key] + " (" + unitLabel(f) + ")" + (f.required ? "" : " · اختياري، الفاضي = 0");
    });
  }

  function readForm() {
    const o = {};
    E.FIELDS.forEach((f) => { o[f.key] = $("f-" + f.key).value; });
    return o;
  }
  function fill(values) {
    E.FIELDS.forEach((f) => { $("f-" + f.key).value = values[f.key] === undefined ? "" : values[f.key]; });
    if (values.cur) curEl.value = values.cur;
  }
  function isDemo(values) {
    return E.FIELDS.every((f) => Number(values[f.key]) === E.DEMO[f.key]);
  }

  function setList(box, items) {
    const ul = box.querySelector("ul");
    ul.textContent = "";
    items.forEach((t) => { const li = document.createElement("li"); li.textContent = t; ul.appendChild(li); });
    box.classList.toggle("hidden", items.length === 0);
  }
  function setKpi(id, value, unitId, unitText, tone) {
    const el = $(id);
    el.textContent = value;
    el.className = "kpi" + (tone ? " " + tone : "");
    if (unitId) $(unitId).textContent = unitText;
  }
  function cellRow(tbody, cells, cls) {
    const tr = document.createElement("tr");
    if (cls) tr.className = cls;
    cells.forEach((c) => {
      const td = document.createElement("td");
      td.textContent = typeof c === "object" && c !== null ? c.t : c;
      if (typeof c === "object" && c !== null && c.cls) td.className = c.cls;
      if (typeof c === "object" && c !== null && c.num) td.classList.add("num");
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  }
  const tone = (n) => (n === null || !Number.isFinite(n) ? "" : n < 0 ? "bad" : "good");

  function clearResults() {
    ["k-after", "k-per", "k-max", "k-roas", "k-cpa", "k-be"].forEach((id) => setKpi(id, "—"));
    $("k-be-now").textContent = "";
    $("alloc").textContent = "";
    $("sens").textContent = "";
    $("funnel").textContent = "";
    $("cli").textContent = "";
    setList($("warnings"), []);
  }

  function render() {
    refreshHints();
    const values = readForm();
    $("demo-note").classList.toggle("hidden", !isDemo(values));
    const r = E.compute(values);
    if (!r.ok) {
      setList($("errors"), r.errors.map((e) => e.ar));
      clearResults();
      return;
    }
    setList($("errors"), []);
    const c = cur();
    setKpi("k-after", fmt(r.contributionAfterAds, 0), "u-after", c + " في الشهر", tone(r.contributionAfterAds));
    setKpi("k-per", r.perDelivered ? fmt(r.perDelivered.afterAds) : "—", "u-per",
      r.perDelivered ? c + " لكل أوردر متسلّم" : "مفيش أوردرات متسلّمة", r.perDelivered ? tone(r.perDelivered.afterAds) : "");
    const maxTone = r.maxAdCostPerRegistered === null ? "" :
      (r.currentAdCostPerRegistered !== null && r.currentAdCostPerRegistered > r.maxAdCostPerRegistered ? "bad" : "good");
    setKpi("k-max", fmt(r.maxAdCostPerRegistered), "u-max", r.maxAdCostPerRegistered === null ? "مفيش أوردرات مسجّلة" :
      c + " لكل أوردر مسجّل · بتصرف دلوقتي " + fmt(r.currentAdCostPerRegistered) + " " + c, maxTone);
    setKpi("k-roas", fmt(r.realRoas), null, null, r.realRoas === null ? "" : "");
    setKpi("k-cpa", fmt(r.realCpa), "u-cpa", r.realCpa === null ? "مفيش متسلّم أو مفيش Ad Spend" : c + " لكل أوردر متسلّم");
    setKpi("k-be", r.breakEvenDeliveryPct === null ? "—" : fmt(r.breakEvenDeliveryPct, 1) + "%", null, null,
      r.breakEvenDeliveryPct === null ? "" : (r.breakEvenDeliveryPct > r.input.deliverPct ? "bad" : "good"));
    $("k-be-now").textContent = fmt(r.input.deliverPct, 1);
    setList($("warnings"), r.warnings.map((w) => w.ar));

    const u = r.units;
    $("funnel").textContent = fmt(u.registered, 1) + " مسجّل ← " + fmt(u.confirmed, 1) + " مؤكد ← " +
      fmt(u.delivered, 1) + " متسلّم + " + fmt(u.returned, 1) + " مرتجع · الـ Revenue " + fmt(r.revenue, 0) + " " + c +
      " · الـ Profit before Ads " + fmt(r.contributionBeforeAds, 0) + " " + c;

    const alloc = $("alloc");
    alloc.textContent = "";
    r.allocation.forEach((a) => {
      cellRow(alloc, [a.ar, E.BASIS[a.basis].ar, { t: fmt(a.perUnit) + " " + c, num: true },
        { t: fmt(a.units, 1), num: true }, { t: fmt(a.total, 0) + " " + c, num: true }]);
    });

    const s = E.sensitivity(values);
    const sens = $("sens");
    sens.textContent = "";
    s.rows.forEach((row) => {
      cellRow(sens, [{ t: fmt(row.deliverPct, 1) + "%", num: true }, { t: fmt(row.delivered, 1), num: true },
        { t: fmt(row.contributionAfterAds, 0) + " " + c, num: true, cls: row.contributionAfterAds < 0 ? "neg" : "pos" },
        { t: row.perDelivered === null ? "—" : fmt(row.perDelivered) + " " + c, num: true },
        { t: fmt(row.realRoas), num: true }], row.isCurrent ? "current" : "");
    });

    const m = E.toAdsCalc(values);
    $("cli").textContent = "cd skills/mena-ads\npython3 scripts/ads_calc.py " + m.cod.join(" ") +
      "\npython3 scripts/ads_calc.py " + m.breakeven.join(" ") +
      (r.input.confirmPct === 0 || r.input.deliverPct === 0 ? "\n# " + m.note : "");
  }

  // Initial state: a shared scenario (#s=) or the demo.
  const shared = E.fromState(S.decodeState(S.readHash(location.hash, "s")));
  fill(shared && Object.keys(shared).length ? Object.assign({}, shared) : Object.assign({ cur: "EGP" }, E.DEMO));
  render();

  $("form").addEventListener("input", render);
  $("form").addEventListener("submit", (e) => e.preventDefault());
  $("demo").addEventListener("click", () => { fill(Object.assign({ cur: "EGP" }, E.DEMO)); render(); });
  $("clear").addEventListener("click", () => { fill({}); render(); });
  $("share").addEventListener("click", async () => {
    const url = S.buildUrl(location.href, { s: S.encodeState(E.toState(readForm(), cur())) });
    history.replaceState(null, "", url);
    const ok = await S.copy(url);
    $("share-msg").textContent = ok ? "اتنسخ. اللينك فيه الأرقام اللي في الخانات بس." : "انسخ اللينك من شريط العنوان.";
  });
  window.addEventListener("hashchange", () => {
    const st = E.fromState(S.decodeState(S.readHash(location.hash, "s")));
    if (st && Object.keys(st).length) { fill(st); render(); }
  });
})();
