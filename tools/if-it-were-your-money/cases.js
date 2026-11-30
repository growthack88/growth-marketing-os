/* «لو دي فلوسك؟» — cases + pure game logic (no DOM).
 * DEMO DATA — fictional, for learning. Every store, product and number below is invented; none is a benchmark.
 * Node: module.exports. Browser: window.GMOSChallenge (needs ../shared/econ.js and ../shared/share.js loaded first).
 */
(function (root) {
  const Econ = typeof module !== "undefined" && module.exports ? require("../shared/econ.js") : root.GMOSEcon;
  const Share = typeof module !== "undefined" && module.exports ? require("../shared/share.js") : root.GMOS;

  const DECISIONS = {
    scale: { ar: "كبّر الميزانية", en: "Scale" },
    stop: { ar: "وقّف الحملة", en: "Stop" },
    more: { ar: "اطلب بيانات أكتر قبل ما تقرر", en: "Ask for more data" },
  };
  const MAX_REVEALS = 3;

  /* Extra data points the player may reveal (max 3). `pair` = same fact seen from the other side:
   * revealing one shows the other for free. `value(c)` returns the Arabic text shown on reveal. */
  const pctTxt = (n) => (Math.round(n * 10) / 10) + "%";
  const DATA_POINTS = [
    { key: "storeOrders", ar: "الأوردرات المسجّلة في المتجر", value: (c) => c.econ.orders + " أوردر في المتجر مقابل " + c.dashboard.purchases + " Purchase في المنصة" },
    { key: "confirmPct", ar: "Confirmation Rate", value: (c) => pctTxt(c.econ.confirmPct) + " من الأوردرات المسجّلة اتأكدت" },
    { key: "deliverPct", ar: "Delivery Rate", pair: "returnRate", value: (c) => pctTxt(c.econ.deliverPct) + " من المؤكد اتسلّم واتدفع" },
    { key: "returnRate", ar: "Return Rate (RTO)", pair: "deliverPct", value: (c) => pctTxt(100 - c.econ.deliverPct) + " من المؤكد رجع (ده نفس رقم الـ Delivery Rate من الناحية التانية)" },
    { key: "cogs", ar: "تكلفة المنتج", value: (c) => c.econ.cogs + " " + c.currency + " للقطعة (السعر " + c.econ.price + ")" },
    { key: "shipping", ar: "الشحن وتكلفة المرتجع", value: (c) => "شحن " + c.econ.shipping + " " + c.currency + " لكل أوردر اتشحن · مرتجع " + c.econ.returnCost + " " + c.currency },
    { key: "codFee", ar: "COD Fee", value: (c) => pctTxt(c.econ.codFeePct) + " من السعر" + (c.econ.codFeeFixed ? " + " + c.econ.codFeeFixed + " " + c.currency : "") + " على كل أوردر اتحصّل" },
    { key: "cpmTrend", ar: "اتجاه الـ CPM", value: (c) => c.extras.cpmTrend },
    { key: "frequencyTrend", ar: "اتجاه الـ Frequency", value: (c) => c.extras.frequencyTrend },
    { key: "ctrTrend", ar: "اتجاه الـ CTR", value: (c) => c.extras.ctrTrend },
    { key: "creativeAge", ar: "عمر الـ Creative", value: (c) => c.extras.creativeAge },
  ];

  // Case ids are neutral (k1…k5) so a link never hints at the answer.
  const CASES = [
    {
      id: "k1", title: "سيروم بيبيع زي الرز", market: "مصر", currency: "EGP", days: 14,
      story: "متجر سيروم للبشرة، Meta، آخر 14 يوم. صاحب المتجر مبسوط من الـ ROAS وعايز يضاعف الميزانية.",
      dashboard: { spend: 30000, purchases: 210, price: 420, ctr: 1.8, frequency: 1.7, cpm: 52 },
      econ: { price: 420, cogs: 120, orders: 205, confirmPct: 70, deliverPct: 50, shipping: 50, returnCost: 35, codFeePct: 2, codFeeFixed: 0, adSpend: 30000 },
      extras: { cpmTrend: "ثابت تقريبًا (52 مقابل 50 في الفترة اللي قبلها)", frequencyTrend: "1.5 ← 1.7", ctrTrend: "1.7% ← 1.8%", creativeAge: "18 يوم" },
      answer: { best: "stop", ok: ["more"], keyData: ["deliverPct", "confirmPct"],
        why: "المنصة شايفة 210 Purchase، بس نص المؤكد بس اللي اتسلّم. الـ Revenue من المتسلّم يادوب بيساوي الـ Ad Spend (Real ROAS حوالي 1) قبل ما تحسب تكلفة المنتج، وكل أوردر راجع بيدفع شحن رايح وجاي. الإعلان شغال كإعلان، المشكلة إنه بيجيب ناس مش ناوية تستلم: وقّف التكبير وصلّح الوعد في الإعلان والتأكيد قبل أي Ad Spend زيادة." },
    },
    {
      id: "k2", title: "روآس ضعيف… ولا؟", market: "السعودية", currency: "SAR", days: 21,
      story: "متجر عطور، Click-to-WhatsApp + موقع، آخر 21 يوم. الـ ROAS في المنصة تحت 2 والمدير عايز يقفل الحملة.",
      dashboard: { spend: 12000, purchases: 60, price: 380, ctr: 1.2, frequency: 1.6, cpm: 38 },
      econ: { price: 380, cogs: 110, orders: 96, confirmPct: 92, deliverPct: 93, shipping: 25, returnCost: 30, codFeePct: 2.5, codFeeFixed: 0, adSpend: 12000 },
      extras: { cpmTrend: "نازل شوية (38 مقابل 41)", frequencyTrend: "1.5 ← 1.6", ctrTrend: "1.2% ← 1.2%", creativeAge: "10 أيام" },
      answer: { best: "scale", ok: ["more"], keyData: ["storeOrders", "deliverPct"],
        why: "المنصة مش شايفة الأوردرات اللي بتقفل على الواتساب: المتجر سجّل 96 أوردر مقابل 60 في المنصة، والـ Delivery Rate عالي. الحملة كسبانة بعد الإعلانات والـ Frequency لسه واطية. القفل هنا كان هيقتل أحسن حملة بسبب تتبع ناقص، والصح تكبير 15-20% وإصلاح التتبع (CAPI للرسائل)." },
    },
    {
      id: "k3", title: "البطل التعبان", market: "مصر", currency: "EGP", days: 45,
      story: "متجر أدوات مطبخ، Meta retargeting + broad، شغال من 45 يوم. الأرقام حلوة والكل عايز يكبّر.",
      dashboard: { spend: 16000, purchases: 160, price: 350, ctr: 0.8, frequency: 4.3, cpm: 61 },
      econ: { price: 350, cogs: 90, orders: 155, confirmPct: 82, deliverPct: 80, shipping: 40, returnCost: 25, codFeePct: 3, codFeeFixed: 0, adSpend: 16000 },
      extras: { cpmTrend: "ثابت (61 مقابل 59)", frequencyTrend: "2.4 ← 4.3 في أسبوعين", ctrTrend: "1.4% ← 0.8% (نزل حوالي 43%)", creativeAge: "45 يوم، نفس الفيديو" },
      answer: { best: "more", ok: [], keyData: ["frequencyTrend", "ctrTrend"],
        why: "الحملة لسه كسبانة، فالوقف غلط. بس الـ Frequency عدّت 4 والـ CTR نزل حوالي 43% على نفس الفيديو من 45 يوم: ده تعب Creative. التكبير دلوقتي بيصرف أكتر على ناس شافت الإعلان. الصح: ثبّت الميزانية، نزّل زاوية جديدة، وكبّر لما الـ Creative الجديد يمسك نفس التكلفة." },
    },
    {
      id: "k4", title: "تالت يوم", market: "مصر", currency: "EGP", days: 3,
      story: "حملة جديدة لشنطة ظهر، TikTok، بقالها 3 أيام. الـ CPA عالي شوية وصاحب المتجر متوتر.",
      dashboard: { spend: 1800, purchases: 9, price: 299, ctr: 1.1, frequency: 1.2, cpm: 30 },
      econ: { price: 299, cogs: 80, orders: 9, confirmPct: 80, deliverPct: 75, shipping: 40, returnCost: 25, codFeePct: 0, codFeeFixed: 5, adSpend: 1800 },
      extras: { cpmTrend: "مفيش فترة قبلها للمقارنة", frequencyTrend: "1.2", ctrTrend: "مفيش فترة قبلها للمقارنة", creativeAge: "3 أيام" },
      answer: { best: "more", ok: [], keyData: ["creativeAge"],
        why: "9 أوردرات في 3 أيام مش دليل على حاجة، والخسارة اللي في الحساب محسوبة على 9 أوردرات بس. لسه في الـ learning والتوصيل مخلصش. أي تعديل دلوقتي بيرجّع الـ learning من الأول. الصح: سيبها لحد يوم 7 أو 3 أضعاف الـ CPA المستهدف في الـ Ad Spend، وقيّمها على الأوردرات المتسلّمة." },
    },
    {
      id: "k5", title: "روآس 4 وبرضه خسران", market: "مصر", currency: "EGP", days: 30,
      story: "متجر سماعات، Meta + TikTok، آخر 30 يوم. الـ ROAS في المنصة فوق 4 والـ Delivery Rate كويس.",
      dashboard: { spend: 25000, purchases: 170, price: 600, ctr: 1.5, frequency: 2.1, cpm: 44 },
      econ: { price: 600, cogs: 380, orders: 165, confirmPct: 88, deliverPct: 85, shipping: 45, returnCost: 30, codFeePct: 3, codFeeFixed: 0, adSpend: 25000 },
      extras: { cpmTrend: "ثابت (44 مقابل 43)", frequencyTrend: "1.9 ← 2.1", ctrTrend: "1.5% ← 1.5%", creativeAge: "20 يوم" },
      answer: { best: "stop", ok: ["more"], keyData: ["cogs"],
        why: "الـ Confirmation Rate والـ Delivery Rate كويسين، بس تكلفة المنتج 380 من 600: الـ Margin بعد الشحن والرسوم صغير جدًا على CPA زي ده. الـ ROAS العالي مايعنيش ربح لما الـ Margin ضيق. الصح: وقّف التكبير وارفع السعر أو اعمل Bundle أو قلّل التكلفة قبل ما تصرف تاني." },
    },
  ];

  function getCase(id) { return CASES.find((c) => c.id === id) || null; }

  /** What the platform dashboard shows (no store data). */
  function dashboardView(c) {
    const d = c.dashboard;
    return { spend: d.spend, purchases: d.purchases, roas: d.purchases * d.price / d.spend,
      cpa: d.spend / d.purchases, ctr: d.ctr, frequency: d.frequency, cpm: d.cpm };
  }

  /** Reveal rules: max 3 picks; a paired point comes free with its partner. Returns the new list or null. */
  function reveal(revealed, key) {
    const point = DATA_POINTS.find((p) => p.key === key);
    if (!point) return null;
    const list = (revealed || []).slice();
    if (list.indexOf(key) !== -1) return list;
    if (picksUsed(list) >= MAX_REVEALS) return null;
    list.push(key);
    if (point.pair && list.indexOf(point.pair) === -1) list.push(point.pair);
    return list;
  }
  /** Picks used = revealed keys, counting a pair once. */
  function picksUsed(revealed) {
    let n = 0;
    const seen = {};
    (revealed || []).forEach((k) => {
      const p = DATA_POINTS.find((x) => x.key === k);
      if (!p || seen[k]) return;
      seen[k] = true;
      if (p.pair && seen[p.pair]) return;
      n += 1;
    });
    return n;
  }

  /** The truth behind the dashboard, from econ.js. */
  function truth(c) { return Econ.compute(c.econ); }

  /** Did the decision hold up? */
  function judge(c, decision, revealed) {
    if (!DECISIONS[decision]) return null;
    const a = c.answer;
    const level = decision === a.best ? "held" : (a.ok.indexOf(decision) !== -1 ? "partly" : "not");
    const seenKey = a.keyData.filter((k) => (revealed || []).indexOf(k) !== -1);
    return { level, best: a.best, why: a.why, keyData: a.keyData, keyDataSeen: seenKey };
  }

  /* Share links. The blind link carries only the case id. The compare link adds YOUR decision and
   * the data you chose (a=…), never the answer or the hidden numbers. */
  function blindParams(caseId) { return { c: caseId }; }
  function compareParams(caseId, decision, revealed) {
    return { c: caseId, a: Share.encodeState({ d: decision, r: (revealed || []).filter((k) => DATA_POINTS.some((p) => p.key === k)) }) };
  }
  function parseHash(hash) {
    const id = Share.readHash(hash, "c");
    const c = id ? getCase(id) : null;
    if (!c) return { caseId: null, friend: null };
    let friend = null;
    const raw = Share.readHash(hash, "a");
    if (raw) {
      const s = Share.decodeState(raw);
      if (s && DECISIONS[s.d]) {
        friend = { d: s.d, r: Array.isArray(s.r) ? s.r.filter((k) => DATA_POINTS.some((p) => p.key === k)).slice(0, 6) : [] };
      }
    }
    return { caseId: c.id, friend };
  }
  /** "Open in the profit calculator" — the case's numbers as an order-profit scenario (#s=). Show after deciding. */
  function profitParams(c) { return { s: Share.encodeState(Econ.toState(c.econ, c.currency)) }; }

  const api = { CASES, DATA_POINTS, DECISIONS, MAX_REVEALS, getCase, dashboardView, reveal, picksUsed, truth, judge,
    blindParams, compareParams, parseHash, profitParams };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GMOSChallenge = api;
})(typeof window !== "undefined" ? window : globalThis);
