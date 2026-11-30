/* Offer Compare — DOM wiring. All maths lives in offer.js (OfferCalc). Nothing is sent anywhere. */
(function () {
  "use strict";
  var OC = window.OfferCalc, G = window.GMOS;

  // DEMO DATA — fictional, for learning (same numbers as the hand-checked example in formulas.md)
  var DEFAULT = {
    v: 1, currency: "EGP",
    baseline: { price: 300, product_cost: 120, units_per_order: 1, shipping_cost: 40, shipping_fee: 30,
                payment_fee: 2, return_rate: 20, return_cost: 25, cvr: 2, ad_cost_per_visit: 1.5 },
    offers: [
      { type: "discount", name: "Discount 10%", mode: "percent", value: 10, cvr: "", ret: "" },
      { type: "free_shipping", name: "Free Shipping فوق 500", threshold: 500, qualify: 40, cvr: "", ret: "" },
      { type: "bundle", name: "قطعتين بـ 500", units: 2, bprice: 500, attach: 30, cvr: "", ret: "" }
    ]
  };
  var BASE_KEYS = ["price", "product_cost", "units_per_order", "shipping_cost", "shipping_fee",
                   "payment_fee", "return_rate", "return_cost", "cvr", "ad_cost_per_visit"];
  var PCT_BASE = { payment_fee: 1, return_rate: 1, cvr: 1 };
  var TYPES = [["none", "— بدون —"], ["discount", "Discount"], ["free_shipping", "Free Shipping"], ["bundle", "Bundle"]];
  var STATUS = {
    any_cvr: "يكسب النهارده عند أي CVR (لأن الطلب النهارده خسران)",
    no_breakeven: "مفيش Break-even: كل طلب خسران، وزيادة الطلبات بتزوّد الخسارة",
    above_100: "مستحيل: محتاج CVR أكبر من 100%"
  };

  var $ = function (id) { return document.getElementById(id); };
  var state = clone(DEFAULT);
  var lastResult = null;

  function clone(o) { return JSON.parse(JSON.stringify(o)); }
  function n(v) { return (v === "" || v === null || v === undefined) ? null : Number(v); }
  function fmt(x, d) {
    if (x === null || x === undefined || !isFinite(x)) return "—";
    return Number(x).toLocaleString("en-US", { minimumFractionDigits: d === undefined ? 2 : d, maximumFractionDigits: d === undefined ? 2 : d });
  }
  function pct(x) { return (x === null || x === undefined || !isFinite(x)) ? "—" : fmt(x * 100, 2) + "%"; }
  function cur() { return (state.currency || "").trim(); }
  function money(x) { return fmt(x) + (cur() ? " " + cur() : ""); }
  function iso(t) { return "\u2066" + t + "\u2069"; } // keep numbers left-to-right inside Arabic sentences

  // UI state (percent inputs) → scenario on shares for OfferCalc
  function toScenario(s) {
    var b = {};
    BASE_KEYS.forEach(function (k) {
      var v = n(s.baseline[k]);
      b[k] = (v !== null && PCT_BASE[k]) ? v / 100 : v;
    });
    if (b.units_per_order === null) delete b.units_per_order;
    ["shipping_fee", "return_cost", "ad_cost_per_visit", "payment_fee", "return_rate"].forEach(function (k) {
      if (b[k] === null) delete b[k];
    });
    var offers = [];
    s.offers.forEach(function (o, i) {
      if (!o.type || o.type === "none") return;
      var x = { type: o.type, name: (o.name || "").trim() || ("عرض " + (i + 1)) };
      if (o.type === "discount") {
        if (o.mode === "amount") x.amount = n(o.value); else x.percent = n(o.value) === null ? null : n(o.value) / 100;
        if (x.amount === null) x.amount = NaN;
        if (x.percent === null) x.percent = NaN;
      } else if (o.type === "free_shipping") {
        if (n(o.threshold)) { x.threshold = n(o.threshold); x.qualify_share = n(o.qualify) === null ? null : n(o.qualify) / 100; }
      } else if (o.type === "bundle") {
        x.bundle_units = n(o.units); x.bundle_price = n(o.bprice);
        x.attach_rate = n(o.attach) === null ? null : n(o.attach) / 100;
      }
      if (n(o.cvr) !== null) x.cvr = n(o.cvr) / 100;
      if (n(o.ret) !== null) x.return_rate = n(o.ret) / 100;
      offers.push(x);
    });
    return { currency: cur(), baseline: b, offers: offers };
  }

  // ── offers form ──
  function field(label, hint, key, o, i, extra) {
    var wrap = document.createElement("div");
    var id = "o" + i + "_" + key;
    var lab = document.createElement("label");
    lab.htmlFor = id; lab.textContent = label;
    if (hint) { var h = document.createElement("span"); h.className = "hint"; h.textContent = hint; lab.appendChild(h); }
    var inp = document.createElement("input");
    inp.id = id; inp.type = (extra && extra.text) ? "text" : "number";
    if (inp.type === "number") { inp.step = "any"; inp.min = "0"; inp.inputMode = "decimal"; }
    inp.value = o[key] === undefined || o[key] === null ? "" : o[key];
    inp.addEventListener("input", function () { o[key] = inp.value; update(); });
    wrap.appendChild(lab); wrap.appendChild(inp);
    return wrap;
  }

  function renderOffers() {
    var box = $("offers");
    box.textContent = "";
    while (state.offers.length < 3) state.offers.push({ type: "none" });
    state.offers.forEach(function (o, i) {
      var card = document.createElement("div");
      card.className = "card offer-card";
      var h = document.createElement("h3"); h.textContent = "العرض " + (i + 1); card.appendChild(h);
      var f = document.createElement("div"); f.className = "fields";
      var tw = document.createElement("div");
      var tl = document.createElement("label"); tl.htmlFor = "o" + i + "_type"; tl.textContent = "النوع";
      var sel = document.createElement("select"); sel.id = "o" + i + "_type";
      TYPES.forEach(function (t) { var op = document.createElement("option"); op.value = t[0]; op.textContent = t[1]; sel.appendChild(op); });
      sel.value = o.type || "none";
      sel.addEventListener("change", function () { o.type = sel.value; renderOffers(); update(); });
      tw.appendChild(tl); tw.appendChild(sel); f.appendChild(tw);
      if (o.type && o.type !== "none") {
        f.appendChild(field("الاسم", "", "name", o, i, { text: true }));
        if (o.type === "discount") {
          var mw = document.createElement("div");
          var ml = document.createElement("label"); ml.htmlFor = "o" + i + "_mode"; ml.textContent = "شكل الـ Discount";
          var ms = document.createElement("select"); ms.id = "o" + i + "_mode";
          [["percent", "نسبة %"], ["amount", "مبلغ من سعر القطعة"]].forEach(function (t) {
            var op = document.createElement("option"); op.value = t[0]; op.textContent = t[1]; ms.appendChild(op);
          });
          ms.value = o.mode || "percent";
          ms.addEventListener("change", function () { o.mode = ms.value; update(); });
          mw.appendChild(ml); mw.appendChild(ms); f.appendChild(mw);
          f.appendChild(field("قيمة الـ Discount", "% أو مبلغ لكل قطعة", "value", o, i));
        } else if (o.type === "free_shipping") {
          f.appendChild(field("الحد الأدنى للطلب", "اختياري؛ فاضي = Free Shipping للكل", "threshold", o, i));
          f.appendChild(field("% الطلبات اللي هتوصل للحد", "افتراض لحد ما تقيسه", "qualify", o, i));
        } else if (o.type === "bundle") {
          f.appendChild(field("عدد القطع في الـ Bundle", "", "units", o, i));
          f.appendChild(field("سعر الـ Bundle كله", "", "bprice", o, i));
          f.appendChild(field("% الطلبات اللي هتاخد الـ Bundle", "افتراض لحد ما تقيسه", "attach", o, i));
        }
        f.appendChild(field("CVR المتوقع مع العرض %", "اختياري؛ فاضي = زي النهارده", "cvr", o, i));
        f.appendChild(field("الـ Return Rate مع العرض %", "اختياري؛ فاضي = زي النهارده", "ret", o, i));
      }
      card.appendChild(f);
      box.appendChild(card);
    });
  }

  function bindBaseline() {
    $("currency").value = state.currency;
    $("currency").addEventListener("input", function () { state.currency = $("currency").value; update(); });
    BASE_KEYS.forEach(function (k) {
      var el = $(k);
      el.value = state.baseline[k] === undefined || state.baseline[k] === null ? "" : state.baseline[k];
      el.addEventListener("input", function () { state.baseline[k] = el.value; update(); });
    });
  }

  // ── results ──
  function cell(tr, text, cls) { var td = document.createElement("td"); td.textContent = text; if (cls) td.className = cls; tr.appendChild(td); return td; }

  function renderResults(res) {
    var out = $("results");
    out.textContent = "";
    var err = $("error");
    if (res.error) {
      err.textContent = "راجع المدخلات: " + res.error;
      err.classList.remove("hidden");
      lastResult = null;
      return;
    }
    err.classList.add("hidden");
    lastResult = res;

    var wrap = document.createElement("div"); wrap.className = "table-wrap";
    var t = document.createElement("table");
    var head = document.createElement("tr");
    ["العرض", "CVR", "ربح الطلب", "طلبات", "الربح لكل 100 زيارة", "الفرق عن النهارده", "Break-even CVR", "الزيادة المطلوبة"].forEach(function (h) {
      var th = document.createElement("th"); th.textContent = h; head.appendChild(th);
    });
    var thead = document.createElement("thead"); thead.appendChild(head); t.appendChild(thead);
    var tb = document.createElement("tbody");
    var rows = [res.baseline].concat(res.offers);
    rows.forEach(function (r, idx) {
      var tr = document.createElement("tr");
      var isWin = (idx === 0 && res.winner_index < 0) || (idx - 1 === res.winner_index);
      if (isWin) tr.className = "is-winner";
      cell(tr, idx === 0 ? "النهارده" : r.name);
      if (r.error) {
        var td = cell(tr, "خطأ: " + r.error, "error"); td.colSpan = 7;
      } else {
        cell(tr, pct(r.cvr) + (r.cvr_is_assumption ? " *" : ""), "num");
        cell(tr, fmt(r.margin_per_order), "num" + (r.margin_per_order < 0 ? " neg" : ""));
        cell(tr, fmt(r.orders_per_100), "num");
        cell(tr, fmt(r.contribution_per_100), "num" + (r.contribution_per_100 < 0 ? " neg" : ""));
        cell(tr, idx === 0 ? "—" : (r.delta_vs_baseline_per_100 >= 0 ? "+" : "") + fmt(r.delta_vs_baseline_per_100),
             "num" + (idx === 0 ? "" : (r.delta_vs_baseline_per_100 < 0 ? " neg" : " pos")));
        cell(tr, idx === 0 ? pct(r.cvr) : (r.breakeven_cvr === null ? "مفيش" : pct(r.breakeven_cvr)), "num");
        cell(tr, idx === 0 || r.required_lift === null ? "—" : (r.required_lift >= 0 ? "+" : "") + fmt(r.required_lift * 100, 1) + "%", "num");
      }
      tb.appendChild(tr);
    });
    t.appendChild(tb); wrap.appendChild(t); out.appendChild(wrap);

    var unit = document.createElement("p"); unit.className = "note";
    unit.textContent = "كل الفلوس بـ " + (cur() || "عملتك") + ". «ربح الطلب» = المتوقع لكل طلب مسجّل بعد المرتجع والشحن والرسوم. «الربح لكل 100 زيارة» بعد الـ Ad Spend لو كتبته."
      + (res.offers.some(function (r) { return r.cvr_is_assumption; }) ? " * = CVR مش متقاس، محسوب زي النهارده («لو الـ Conversion Rate ما اتغيرش»)؛ خط الـ Break-even هو اللي تحكم بيه." : "");
    out.appendChild(unit);

    var win = document.createElement("div"); win.className = "card winner";
    var wt = document.createElement("p");
    var bold = document.createElement("strong");
    bold.textContent = res.winner_index < 0 ? "الأحسن بالأرقام دي: تفضل على عرضك الحالي." : "الأحسن بالأرقام دي: " + res.winner;
    wt.appendChild(bold);
    if (res.winner_uses_assumed_cvr) wt.appendChild(document.createTextNode(" — بس ده على CVR مفترض؛ اختبره قبل ما تعممه."));
    win.appendChild(wt);
    var ul = document.createElement("ul"); ul.className = "lines";
    res.offers.forEach(function (r) {
      if (r.error) return;
      var li = document.createElement("li");
      var txt;
      if (r.breakeven_status === "ok") {
        txt = "«" + r.name + "» يغطي نفسه لو الـCVR وصل " + iso(pct(r.breakeven_cvr)) + " (النهارده " + iso(pct(res.baseline.cvr)) + ").";
      } else {
        txt = "«" + r.name + "»: " + STATUS[r.breakeven_status];
      }
      if (r.breakeven_aov_status === "ok" || r.breakeven_aov_status === "any_aov") {
        txt += " الـ AOV لازم يفضل ≥ " + iso(money(r.breakeven_aov)) + " (المتوقع " + iso(money(r.aov)) + ").";
      } else if (r.breakeven_aov_status === "no_breakeven") {
        txt += " ومفيش AOV يوصّله للـ Break-even.";
      }
      li.textContent = txt; ul.appendChild(li);
    });
    if (res.baseline.ads_breakeven_cvr !== null) {
      var li2 = document.createElement("li");
      li2.textContent = "علشان الإعلان يغطي نفسه النهارده محتاج CVR ≥ " + iso(pct(res.baseline.ads_breakeven_cvr)) + ".";
      ul.appendChild(li2);
    }
    win.appendChild(ul);
    out.appendChild(win);
  }

  // ── experiment hand-off ──
  function buildExperiment() {
    if (!lastResult) return null;
    var p = OC.experimentPlan(lastResult);
    if (p.error) return { error: p.error };
    var o = lastResult.offers[p.offer_index];
    var prompt = "Experiment Coach: جهّزلي تجربة A/B لعرض «" + p.offer + "».\n"
      + "- النهارده: CVR " + pct(p.baseline_cvr) + "، ربح الطلب " + money(p.baseline_margin_per_order) + "، الـ AOV " + money(p.baseline_aov) + "، الـ Return Rate " + pct(lastResult.baseline.return_rate) + ".\n"
      + "- مع العرض: ربح الطلب " + money(p.offer_margin_per_order) + "، الـ Break-even CVR " + pct(p.breakeven_cvr)
      + (p.direction === "rise" ? " (لازم يطلع)." : " (لازم ما ينزلش تحته).") + "\n"
      + (o.breakeven_aov !== null && o.breakeven_aov !== undefined ? "- الـ AOV لازم يفضل ≥ " + money(o.breakeven_aov) + ".\n" : "")
      + "- الـ Metric الأساسي: الربح لكل 100 زيارة. الـ Guardrail: الـ Return Rate/رفض الاستلام والـ AOV.\n"
      + "احسب الـ Sample Size، واكتب قاعدة القرار قبل ما نبدأ، وسجّلها في Experiment Log.";
    var cmd = p.exp_calc_command || "الـ Break-even CVR = CVR النهارده؛ استخدم calc في Experiment Coach على الربح لكل زيارة.";
    return { prompt: prompt, cmd: cmd };
  }

  // ── state, share ──
  function isDefault() { return JSON.stringify(state) === JSON.stringify(DEFAULT); }

  function update() {
    $("demo-note").classList.toggle("hidden", !isDefault());
    renderResults(OC.compare(toScenario(state)));
    $("exp-out").classList.add("hidden");
  }

  function load() {
    var raw = G.readHash(location.hash, "s");
    var s = G.decodeState(raw);
    if (s && s.baseline && Array.isArray(s.offers)) {
      state = { v: 1, currency: String(s.currency || ""), baseline: {}, offers: [] };
      BASE_KEYS.forEach(function (k) { state.baseline[k] = s.baseline[k] === undefined ? "" : s.baseline[k]; });
      state.offers = s.offers.slice(0, 3).map(function (o) { return Object.assign({}, o); });
    }
  }

  $("share").addEventListener("click", function () {
    var url = G.buildUrl(location.href, { s: G.encodeState(state) });
    history.replaceState(null, "", url);
    G.copy(url).then(function (ok) {
      var st = $("share-status");
      st.textContent = ok ? "اتنسخ اللينك. فيه الـ Scenario بس، من غير النتيجة." : "انسخ اللينك من شريط العنوان.";
      st.classList.remove("hidden");
    });
  });

  $("exp").addEventListener("click", function () {
    var e = buildExperiment();
    var box = $("exp-out");
    box.classList.remove("hidden");
    if (!e) { $("exp-prompt").textContent = "صحّح المدخلات الأول."; $("exp-cmd").textContent = ""; return; }
    if (e.error) { $("exp-prompt").textContent = "مفيش تجربة تستاهل: " + e.error; $("exp-cmd").textContent = ""; return; }
    $("exp-prompt").textContent = e.prompt;
    $("exp-cmd").textContent = e.cmd;
  });

  $("exp-copy").addEventListener("click", function () {
    G.copy($("exp-prompt").textContent + "\n\n" + $("exp-cmd").textContent).then(function (ok) {
      $("exp-copy").textContent = ok ? "اتنسخ ✓" : "انسخ يدوي من فوق";
    });
  });

  load();
  bindBaseline();
  renderOffers();
  update();
})();
