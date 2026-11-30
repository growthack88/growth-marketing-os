/* «لو دي فلوسك؟» — DOM only. Cases + rules: cases.js (GMOSChallenge). Maths: ../shared/econ.js. */
(function () {
  "use strict";
  const G = window.GMOSChallenge;
  const S = window.GMOS;
  const $ = (id) => document.getElementById(id);
  let state = { caseId: null, revealed: [], decided: null, friend: null };

  const fmt = (n, d) => (n === null || n === undefined || !Number.isFinite(n) ? "—"
    : n.toLocaleString("en-US", { maximumFractionDigits: d === undefined ? 2 : d }));
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text !== undefined) e.textContent = text; if (cls) e.className = cls; return e; };
  function kpi(box, label, value, unit, tone) {
    const card = el("div", undefined, "card");
    card.appendChild(el("div", label, "label"));
    card.appendChild(el("div", value, "kpi" + (tone ? " " + tone : "")));
    if (unit) card.appendChild(el("div", unit, "unit"));
    box.appendChild(card);
  }
  function show(id) { ["pick", "play", "result"].forEach((s) => $(s).classList.toggle("hidden", s !== id && !(id === "result" && s === "play"))); }

  function renderPicker() {
    const list = $("case-list");
    list.textContent = "";
    G.CASES.forEach((c) => {
      const b = el("button");
      b.type = "button";
      b.appendChild(el("strong", c.title));
      b.appendChild(el("span", " · " + c.market + " · آخر " + c.days + " يوم", "hint"));
      b.addEventListener("click", () => start(c.id, null, true));
      list.appendChild(b);
    });
    show("pick");
  }

  function start(caseId, friend, push) {
    state = { caseId, revealed: [], decided: null, friend: friend || null };
    if (push) history.replaceState(null, "", S.buildUrl(location.href, G.blindParams(caseId)));
    renderPlay();
    show("play");
    $("play").scrollIntoView({ block: "start" });
  }

  function renderPlay() {
    const c = G.getCase(state.caseId);
    $("case-title").textContent = c.title + " · " + c.market;
    $("case-story").textContent = c.story;
    const fb = $("friend-banner");
    fb.classList.toggle("hidden", !state.friend);
    fb.textContent = state.friend ? "صاحبك لعب الحالة دي وقرّر. قرّر إنت الأول من غير ما تشوف قراره، وبعدين تشوفوا القرارين جنب بعض." : "";

    const d = G.dashboardView(c);
    const dash = $("dash");
    dash.textContent = "";
    kpi(dash, "الـ Ad Spend", fmt(d.spend, 0), c.currency + " في " + c.days + " يوم");
    kpi(dash, "Purchases", fmt(d.purchases, 0), "حسب المنصة");
    kpi(dash, "ROAS", fmt(d.roas), "مرة · حسب المنصة");
    kpi(dash, "CPA", fmt(d.cpa), c.currency + " لكل Purchase");
    kpi(dash, "CTR", fmt(d.ctr, 2) + "%", "Link CTR");
    kpi(dash, "Frequency", fmt(d.frequency, 1), "آخر 7 أيام");
    kpi(dash, "CPM", fmt(d.cpm, 0), c.currency + " لكل 1000 ظهور");

    const used = G.picksUsed(state.revealed);
    $("picks").textContent = "استخدمت " + used + " من " + G.MAX_REVEALS;
    const chips = $("chips");
    chips.textContent = "";
    G.DATA_POINTS.forEach((p) => {
      const b = el("button", p.ar);
      b.type = "button";
      const on = state.revealed.indexOf(p.key) !== -1;
      if (on) b.classList.add("on");
      b.disabled = !!state.decided || (!on && used >= G.MAX_REVEALS);
      b.setAttribute("aria-pressed", on ? "true" : "false");
      b.addEventListener("click", () => {
        const next = G.reveal(state.revealed, p.key);
        if (next) { state.revealed = next; renderPlay(); }
      });
      chips.appendChild(b);
    });
    const ul = $("revealed");
    ul.textContent = "";
    state.revealed.forEach((k) => {
      const p = G.DATA_POINTS.find((x) => x.key === k);
      const li = el("li");
      li.appendChild(el("strong", p.ar + ": "));
      li.appendChild(document.createTextNode(p.value(c)));
      ul.appendChild(li);
    });

    const dec = $("decide");
    dec.textContent = "";
    Object.keys(G.DECISIONS).forEach((k) => {
      const b = el("button", G.DECISIONS[k].ar, state.decided && state.decided !== k ? "secondary" : "");
      b.type = "button";
      b.disabled = !!state.decided;
      b.addEventListener("click", () => decide(k));
      dec.appendChild(b);
    });
  }

  const LEVEL = { held: "قرارك صمد", partly: "قرارك نص نص", not: "قرارك ما صمدش" };
  const LEVEL_FRIEND = { held: "قراره صمد", partly: "قراره نص نص", not: "قراره ما صمدش" };

  function decide(k) {
    state.decided = k;
    renderPlay();
    const c = G.getCase(state.caseId);
    const j = G.judge(c, k, state.revealed);
    const t = G.truth(c);
    const v = $("verdict");
    v.textContent = LEVEL[j.level] + " · الأفضل هنا: " + G.DECISIONS[j.best].ar;
    v.className = "verdict " + j.level;
    $("why").textContent = j.why;
    const keyNames = j.keyData.map((key) => G.DATA_POINTS.find((p) => p.key === key).ar);
    $("keydata").textContent = "المعلومة اللي كانت بتفرق: " + keyNames.join(" + ") +
      (j.keyDataSeen.length === j.keyData.length ? " · وإنت طلبتها." :
        j.keyDataSeen.length ? " · إنت طلبت جزء منها." : " · وإنت ما طلبتهاش.");

    const box = $("truth");
    box.textContent = "";
    const cur = c.currency;
    kpi(box, "الـ Profit after Ads", fmt(t.contributionAfterAds, 0), cur + " في " + c.days + " يوم", t.contributionAfterAds < 0 ? "bad" : "good");
    kpi(box, "Real ROAS", fmt(t.realRoas), "مرة · الـ Revenue من المتسلّم ÷ الـ Ad Spend");
    kpi(box, "Real CPA", fmt(t.realCpa), cur + " لكل أوردر متسلّم");
    kpi(box, "أقصى CPA لكل أوردر مسجّل", fmt(t.maxAdCostPerRegistered), cur + " · المصروف فعلًا " + fmt(t.currentAdCostPerRegistered) + " " + cur,
      t.maxAdCostPerRegistered !== null && t.currentAdCostPerRegistered > t.maxAdCostPerRegistered ? "bad" : "good");
    const u = t.units;
    $("truth-funnel").textContent = fmt(u.registered, 1) + " مسجّل في المتجر ← " + fmt(u.confirmed, 1) + " مؤكد ← " +
      fmt(u.delivered, 1) + " متسلّم + " + fmt(u.returned, 1) + " مرتجع · الـ Revenue الحقيقي " + fmt(t.revenue, 0) + " " + cur +
      " · المنتج " + fmt(t.costs.product, 0) + " · الشحن " + fmt(t.costs.shipping, 0) + " · المرتجع " + fmt(t.costs.returns, 0) +
      " · الـ COD Fee " + fmt(t.costs.codFee, 0) + " · الإعلانات " + fmt(t.costs.ads, 0) + " (" + cur + ")";

    const cmp = $("compare");
    cmp.classList.toggle("hidden", !state.friend);
    if (state.friend) {
      const fj = G.judge(c, state.friend.d, state.friend.r);
      const body = $("compare-body");
      body.textContent = "";
      const names = (r) => r.map((key) => (G.DATA_POINTS.find((p) => p.key === key) || { ar: key }).ar).join("، ") || "ولا حاجة";
      [["القرار", G.DECISIONS[k].ar, G.DECISIONS[state.friend.d].ar],
        ["المعلومات اللي طلبها", names(state.revealed), names(state.friend.r)],
        ["النتيجة", LEVEL[j.level], LEVEL_FRIEND[fj.level]]].forEach((row) => {
        const tr = el("tr");
        row.forEach((txt, i) => tr.appendChild(el(i === 0 ? "th" : "td", txt)));
        body.appendChild(tr);
      });
    }
    $("open-calc").href = S.buildUrl("../order-profit/index.html", G.profitParams(c));
    $("share-msg").textContent = "";
    show("result");
    $("result").scrollIntoView({ block: "start" });
  }

  async function copyLink(params, msg) {
    const url = S.buildUrl(location.href, params);
    const ok = await S.copy(url);
    $("share-msg").textContent = ok ? msg : "انسخ ده: " + url;
  }
  $("share-compare").addEventListener("click", () => copyLink(G.compareParams(state.caseId, state.decided, state.revealed),
    "اتنسخ. ابعته لصاحبك: هيشوف الحالة من غير قرارك."));
  $("share-blind").addEventListener("click", () => copyLink(G.blindParams(state.caseId), "اتنسخ لينك الحالة من غير إجابة."));
  $("again").addEventListener("click", () => { history.replaceState(null, "", location.href.split("#")[0]); renderPicker(); window.scrollTo(0, 0); });

  function boot() {
    const p = G.parseHash(location.hash);
    if (p.caseId) start(p.caseId, p.friend, false);
    else renderPicker();
  }
  window.addEventListener("hashchange", boot);
  boot();
})();
