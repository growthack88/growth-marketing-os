#!/usr/bin/env python3
"""Growth context checker — reads a growth-context.md and says what is ready, missing or conflicting.

Standard library only. It never invents a value: it only reports what the file says.

  check FILE    report filled / missing required fields per task, conflicts and the
                minimum questions to ask (max 5 now, the rest later)
  fields        list every field the checker knows, with the tasks that need it
  selftest      run the built-in checks

Tasks: ads · cro · content · analytics · retention · strategy · all

Examples:
  python3 context_check.py check growth-context.md
  python3 context_check.py check growth-context.md --task ads,analytics
  python3 context_check.py check growth-context.md --task all --json
  python3 context_check.py check growth-context.md --lang ar
  python3 context_check.py selftest

Exit codes: 0 = checked, 1 = --strict and a blocking issue was found, 2 = file problem.
"""
import argparse
import json
import os
import re
import sys

# ── the schema ──────────────────────────────────────────────────────────────

SECTIONS = {
    "business": ["business_name", "product", "business_type", "market", "country", "language",
                 "dialect", "icp", "revenue_model", "offer", "growth_stage", "current_goal"],
    "channels": ["acquisition_channels", "owned_channels", "sales_channel"],
    "resources": ["team", "monthly_budget", "tools"],
    "constraints": ["constraints", "compliance", "seasonality"],
    "brand_voice": ["voice", "words_to_use", "words_to_avoid", "example_copy"],
    "data_sources": ["ads_data", "store_or_product_data", "analytics", "crm_or_email",
                     "customer_voice", "reporting_cadence"],
    "metric_definitions": ["conversion", "revenue_basis", "revenue_returns", "revenue_counts_at",
                           "currency", "fx_rule", "timezone", "active_customer", "order_placed",
                           "order_confirmed", "order_delivered", "ads_report_uses",
                           "store_report_uses", "finance_report_uses", "attribution_window"],
    "known_gaps_conflicts": ["gap", "conflict"],
}
LIST_KEYS = {"gap", "conflict"}
FIELD_SECTION = {k: s for s, keys in SECTIONS.items() for k in keys}

TASKS = ["ads", "cro", "content", "analytics", "retention", "strategy"]

COMMON = ["product", "business_type", "country", "language", "icp", "growth_stage", "current_goal"]
REQUIRED = {
    "ads": COMMON + ["offer", "dialect", "acquisition_channels", "monthly_budget", "voice",
                     "ads_data", "conversion", "currency", "timezone", "ads_report_uses"],
    "cro": COMMON + ["offer", "dialect", "revenue_model", "sales_channel", "voice",
                     "analytics", "store_or_product_data", "conversion", "currency"],
    "content": COMMON + ["offer", "dialect", "voice", "words_to_avoid", "owned_channels",
                         "acquisition_channels", "customer_voice", "team"],
    "analytics": COMMON + ["ads_data", "store_or_product_data", "analytics", "conversion",
                           "revenue_basis", "revenue_returns", "revenue_counts_at", "currency",
                           "timezone", "active_customer", "ads_report_uses", "store_report_uses",
                           "finance_report_uses", "attribution_window"],
    "retention": COMMON + ["offer", "revenue_model", "owned_channels", "crm_or_email",
                           "customer_voice", "store_or_product_data", "active_customer",
                           "revenue_counts_at", "currency"],
    "strategy": COMMON + ["market", "offer", "revenue_model", "acquisition_channels", "team",
                          "monthly_budget", "constraints", "conversion", "revenue_counts_at",
                          "currency", "timezone"],
}
COD_STAGE_FIELDS = ["order_placed", "order_confirmed", "order_delivered"]
COD_TASKS = {"ads", "analytics", "strategy", "retention"}

# One question per group of fields, so the user answers several fields at once.
# Ordered by how much they unblock: definitions first, then business basics.
QUESTION_GROUPS = [
    ("type", ["business_type"],
     "What kind of business is it: COD store, prepaid store, SaaS, agency, marketplace, services or app?",
     "نوع البيزنس إيه: متجر دفع عند الاستلام، متجر دفع مقدم، SaaS، وكالة، Marketplace، خدمات ولا App؟"),
    ("money", ["currency", "fx_rule", "timezone"],
     "Which currency and timezone do your reports use (and the exchange rule if there is more than one currency)?",
     "التقارير بتتحسب بأنهي عملة وأنهي توقيت (ولو أكتر من عملة: بتحوّلوا بأنهي سعر)؟"),
    ("revenue", ["revenue_counts_at", "revenue_basis", "revenue_returns"],
     "When does an order count as revenue (placed, confirmed, delivered or paid), gross or net, before or after returns?",
     "الطلب بيتحسب إيراد إمتى (مسجّل، متأكد، متسلّم ولا مدفوع)؟ وإجمالي ولا صافي، قبل المرتجعات ولا بعدها؟"),
    ("cod", COD_STAGE_FIELDS,
     "For COD: what exactly is a placed, a confirmed and a delivered order in your system?",
     "في الدفع عند الاستلام: إيه بالظبط الطلب المسجّل، والمتأكد، والمتسلّم عندكم؟"),
    ("reports", ["ads_report_uses", "store_report_uses", "finance_report_uses", "attribution_window"],
     "Which order stage does each report count — ad platform, store dashboard, finance — and with which attribution window?",
     "كل تقرير بيعدّ أنهي مرحلة — منصة الإعلانات، لوحة المتجر، الحسابات — وبأنهي Attribution window؟"),
    ("conversion", ["conversion", "active_customer"],
     "What counts as a conversion, and who counts as an active customer?",
     "إيه اللي بيتحسب Conversion؟ ومين يتحسب عميل نشط؟"),
    ("goal", ["current_goal", "growth_stage"],
     "What is the one goal right now, with a number and a date, and what stage is the business at?",
     "إيه الهدف الواحد دلوقتي، برقم وتاريخ؟ والبيزنس في أنهي مرحلة؟"),
    ("what", ["product", "offer", "revenue_model", "business_name"],
     "What do you sell, at what price and terms, and how do you make money (one-off, subscription, retainer)?",
     "بتبيع إيه، بكام وبأنهي شروط، وبتكسب إزاي (طلب واحد، اشتراك، Retainer)؟"),
    ("who", ["icp", "market", "country", "language", "dialect"],
     "Who is the buyer (role, situation, trigger), in which country, and in which language and dialect?",
     "مين المشتري (دوره، وضعه، إيه اللي بيخليه يشتري)، في أنهي بلد، وبأنهي لغة ولهجة؟"),
    ("channels", ["acquisition_channels", "owned_channels", "sales_channel"],
     "Where do new customers come from today, which channels do you own, and where does the sale close?",
     "العملاء الجداد جايين منين دلوقتي، إيه القنوات اللي تملكها، والبيعة بتقفل فين؟"),
    ("data", ["ads_data", "store_or_product_data", "analytics", "crm_or_email", "customer_voice",
              "reporting_cadence"],
     "Which exports can you share: ad platform, store/orders, analytics, CRM/email, and customer reviews or chats?",
     "تقدر تبعت أنهي Exports: الإعلانات، الطلبات، الـAnalytics، الـCRM/الإيميل، وآراء أو شاتات العملاء؟"),
    ("resources", ["team", "monthly_budget", "tools", "constraints", "compliance", "seasonality"],
     "Who is on the team, what is the monthly marketing budget, and what can't change right now?",
     "مين في الفريق، ميزانية التسويق الشهرية كام، وإيه اللي مش هينفع يتغيّر دلوقتي؟"),
    ("voice", ["voice", "words_to_use", "words_to_avoid", "example_copy"],
     "How should the brand sound, which words do you use or avoid, and one line of copy you liked?",
     "البراند بيتكلم إزاي، كلمات بتستخدمها وكلمات ممنوعة، وسطر Copy كنت مبسوط منه؟"),
]
FIELD_GROUP = {f: g[0] for g in QUESTION_GROUPS for f in g[1]}
GROUP = {g[0]: g for g in QUESTION_GROUPS}

EMPTY = {"", "-", "—", "?", "??", "tbd", "todo", "unknown", "n/k", "[fill]", "[fill in]", "xxx",
         "مش عارف", "غير معروف"}
NOT_APPLICABLE = {"n/a", "na", "not applicable", "لا ينطبق"}
NONE_VALUES = {"none", "none known", "no", "لا يوجد", "مفيش"}

# Order / funnel stages a definition can point at.
STAGES = {
    "lead": [r"\blead\b", r"\bbooked\b", "ليد"],
    "signup": [r"\bsign[- ]?ups?\b", "تسجيل حساب"],
    "trial": [r"\btrials?\b", "تجربة مجانية"],
    "placed": [r"\bplaced\b", r"\bregistered\b", r"\bcreated\b", "مسجل", "مسجّل", "اتسجل"],
    "confirmed": [r"\bconfirmed\b", "متأكد", "مؤكد", "اتأكد"],
    "delivered": [r"\bdelivered\b", "متسلم", "متسلّم", "مستلم", "اتسلم", "تم التوصيل"],
    "paid": [r"\bpaid\b", "مدفوع", "اتدفع"],
}
CURRENCIES = ["EGP", "SAR", "AED", "USD", "EUR", "KWD", "QAR", "BHD", "OMR", "JOD", "MAD", "TND",
              "DZD", "IQD", "LBP", "GBP", "TRY"]
REPORT_FIELDS = ["ads_report_uses", "store_report_uses", "finance_report_uses"]


# ── parsing ─────────────────────────────────────────────────────────────────

def norm_key(text):
    return re.sub(r"[^a-z0-9]+", "_", text.strip().lower()).strip("_")


def parse(text):
    """Return {"sections": [...], "fields": {key: value}, "lists": {key: [values]},
    "dupes": [(key, first, second)], "unknown": [keys]}."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    fields, lists, dupes, unknown, sections = {}, {k: [] for k in LIST_KEYS}, [], [], []
    section, last = None, None
    for raw in text.splitlines():
        line = raw.rstrip()
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            section, last = norm_key(m.group(1)), None
            sections.append(section)
            continue
        if line.startswith("#"):
            section, last = None, None
            continue
        if section is None:
            continue
        m = re.match(r"^[-*]\s+([A-Za-z_][A-Za-z0-9_ ]*?)\s*:\s?(.*)$", line)
        if m:
            key, value = norm_key(m.group(1)), m.group(2).strip()
            if key in LIST_KEYS:
                lists[key].append(value)
                last = (key, len(lists[key]) - 1)
                continue
            if key not in FIELD_SECTION:
                unknown.append(key)
            if key in fields and value and fields[key] and value != fields[key]:
                dupes.append((key, fields[key], value))
            if key not in fields or not fields[key]:
                fields[key] = value
            last = (key, None)
            continue
        if last and re.match(r"^\s{2,}\S", line) and not line.strip().startswith(">"):
            key, idx = last
            if idx is None:
                fields[key] = (fields[key] + " " + line.strip()).strip()
            else:
                lists[key][idx] = (lists[key][idx] + " " + line.strip()).strip()
        elif line.strip():
            last = None
    return {"sections": sections, "fields": fields, "lists": lists, "dupes": dupes, "unknown": unknown}


def status(value):
    """'missing', 'n/a' or 'filled'."""
    if value is None:
        return "missing"
    v = value.strip().strip("`").strip()
    low = v.lower()
    if low in EMPTY or low.startswith("[needs data") or re.fullmatch(r"<[^>]*>", v or "x"):
        return "missing"
    if low in NOT_APPLICABLE:
        return "n/a"
    return "filled"


def stages_in(value):
    """Stages named in a value, ignoring text in brackets (explanations)."""
    if not value:
        return []
    v = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", value).lower()
    found = []
    for stage, patterns in STAGES.items():
        if any(re.search(p, v) for p in patterns):
            found.append(stage)
    return found


def currencies_in(value):
    return [c for c in CURRENCIES if re.search(r"\b" + c + r"\b", value or "", re.I)]


def is_cod(fields):
    bt = (fields.get("business_type") or "").lower()
    return "cod" in bt or "cash on delivery" in bt or "الدفع عند الاستلام" in bt


# ── checks ──────────────────────────────────────────────────────────────────

def required_for(task, fields):
    req = list(REQUIRED[task])
    if is_cod(fields) and task in COD_TASKS:
        req += COD_STAGE_FIELDS
    if len(currencies_in(fields.get("currency"))) > 1 and "currency" in req:
        req.append("fx_rule")
    return req


def task_report(task, fields):
    req = required_for(task, fields)
    filled, na, missing = [], [], []
    for f in req:
        s = status(fields.get(f))
        (filled if s == "filled" else na if s == "n/a" else missing).append(f)
    total = len(req)
    return {"required": total, "filled": filled, "not_applicable": na, "missing": missing,
            "ready": not missing, "score": round((len(filled) + len(na)) / total, 2) if total else 1.0}


def issue(kind, severity, field, message, group=None):
    return {"kind": kind, "severity": severity, "field": field, "message": message,
            "group": group or FIELD_GROUP.get(field)}


def find_issues(parsed, tasks):
    f = parsed["fields"]
    out = []
    # 1. one field written twice with different values
    for key, first, second in parsed["dupes"]:
        out.append(issue("conflict", "block", key,
                         f"`{key}` is written twice with different values: \"{first}\" vs \"{second}\"."))
    # 2. revenue counted at more than one stage
    rev = stages_in(f.get("revenue_counts_at"))
    if len(rev) > 1:
        out.append(issue("conflict", "block", "revenue_counts_at",
                         f"Revenue is defined at more than one stage ({' + '.join(rev)}). Pick ONE stage."))
    if status(f.get("revenue_counts_at")) == "filled" and not rev:
        out.append(issue("unclear-definition", "warn", "revenue_counts_at",
                         "revenue_counts_at does not name a stage (placed · confirmed · delivered · paid)."))
    # 3. a report that counts more than one stage
    for rf in REPORT_FIELDS:
        st = stages_in(f.get(rf))
        if len(st) > 1:
            out.append(issue("conflict", "block", rf,
                             f"`{rf}` names more than one stage ({' + '.join(st)}). A report counts one stage."))
    # 4. gross and net at once
    basis = (f.get("revenue_basis") or "").lower()
    if re.search(r"\bgross\b", basis) and re.search(r"\bnet\b", basis) and "net of" not in basis:
        out.append(issue("conflict", "block", "revenue_basis",
                         "Revenue is described as both gross and net. Pick one and say net of what."))
    # 5. currency / timezone missing (blocks any comparison of numbers)
    for key, why in (("currency", "Totals can't be compared or added without a currency."),
                     ("timezone", "Daily numbers from the ad platform and the store won't match without one timezone.")):
        if status(f.get(key)) == "missing":
            out.append(issue("missing-definition", "block", key, f"`{key}` is missing. {why}"))
    # 6. several currencies and no exchange rule
    cur = currencies_in(f.get("currency"))
    if len(cur) > 1 and status(f.get("fx_rule")) != "filled":
        out.append(issue("conflict", "block", "fx_rule",
                         f"More than one currency ({', '.join(cur)}) and no fx_rule to convert them."))
    # 7. COD without order-stage definitions
    if is_cod(f):
        miss = [k for k in COD_STAGE_FIELDS if status(f.get(k)) != "filled"]
        if miss:
            out.append(issue("missing-definition", "block", miss[0],
                             "COD business without a definition for: " + ", ".join(miss) +
                             ". Placed, confirmed and delivered orders can't be told apart.", "cod"))
    # 8. reports that count a different stage than revenue (normal in COD, but must be converted)
    if len(rev) == 1:
        for rf in REPORT_FIELDS:
            st = stages_in(f.get(rf))
            if len(st) == 1 and st[0] != rev[0]:
                out.append(issue("mismatch", "warn", rf,
                                 f"`{rf}` counts {st[0]} but revenue counts at {rev[0]}: "
                                 f"convert with your {st[0]}→{rev[0]} rate before comparing the two."))
    # 9. conflicts the user already wrote down
    for c in parsed["lists"]["conflict"]:
        if status(c) == "filled" and c.strip().lower() not in NONE_VALUES:
            out.append(issue("declared-conflict", "warn", "conflict", f"Declared in the file: {c}", "reports"))
    # 10. fields the checker doesn't know (typos)
    for key in parsed["unknown"]:
        out.append(issue("unknown-field", "warn", key, f"Unknown field `{key}` (typo?). It is ignored."))
    return out


def questions(parsed, tasks, issues, lang="en", limit=5):
    """Smallest set of questions: blocking issues first, then missing groups by priority."""
    f = parsed["fields"]
    needed = set()
    for t in tasks:
        needed.update(task_report(t, f)["missing"])
    order = []
    for i in issues:
        if i["severity"] == "block" and i["group"] and i["group"] not in order:
            order.append(i["group"])
    for g in QUESTION_GROUPS:
        if any(x in needed for x in g[1]) and g[0] not in order:
            order.append(g[0])
    idx = 2 if lang == "en" else 3
    qs = []
    for gid in order:
        g = GROUP[gid]
        flagged = {i["field"] for i in issues if i["group"] == gid and i["severity"] == "block"}
        fields = [x for x in g[1] if x in needed or x in flagged]
        qs.append({"group": gid, "fields": fields or sorted(flagged), "question": g[idx]})
    return qs[:limit], qs[limit:]


def check_text(text, tasks=None, lang="en"):
    tasks = TASKS if not tasks or tasks == ["all"] else tasks
    parsed = parse(text)
    f = parsed["fields"]
    issues = find_issues(parsed, tasks)
    now, later = questions(parsed, tasks, issues, lang)
    missing_sections = [s for s in SECTIONS if s not in parsed["sections"]]
    return {
        "business_type": f.get("business_type") or None,
        "cod_rules": is_cod(f),
        "missing_sections": missing_sections,
        "tasks": {t: task_report(t, f) for t in tasks},
        "issues": issues,
        "blocking": sum(1 for i in issues if i["severity"] == "block"),
        "declared_gaps": [g for g in parsed["lists"]["gap"] if status(g) == "filled"
                          and g.strip().lower() not in NONE_VALUES],
        "questions": now,
        "questions_later": later,
    }


def find_context_file(start="."):
    """growth-context.md in the project root, then .claude/, then context/."""
    for p in ("growth-context.md", os.path.join(".claude", "growth-context.md"),
              os.path.join("context", "growth-context.md")):
        full = os.path.join(start, p)
        if os.path.isfile(full):
            return full
    return None


# ── output ──────────────────────────────────────────────────────────────────

def render(path, r, lang="en"):
    ar = lang == "ar"
    out = [f"{'فحص ملف السياق' if ar else 'Growth context check'} — {path}"]
    bt = r["business_type"] or ("غير محدد" if ar else "not set")
    out.append(f"{'نوع البيزنس' if ar else 'Business type'}: {bt}" +
               ("  (COD rules on)" if r["cod_rules"] else ""))
    if r["missing_sections"]:
        out.append(("أقسام ناقصة: " if ar else "Missing sections: ") + ", ".join(r["missing_sections"]))
    out.append("")
    out.append("الجاهزية لكل مهمة:" if ar else "Readiness per task:")
    for t, rep in r["tasks"].items():
        mark = "READY" if rep["ready"] else "     "
        got = len(rep["filled"]) + len(rep["not_applicable"])
        line = f"  {t:<10} {got:>2}/{rep['required']:<2} {mark}"
        if rep["missing"]:
            line += ("  ناقص: " if ar else "  missing: ") + ", ".join(rep["missing"])
        out.append(line)
    out.append("")
    if r["issues"]:
        out.append((f"تعارضات ومشاكل في التعريفات ({len(r['issues'])}، منها {r['blocking']} بتوقف الشغل):" if ar else
                    f"Conflicts and definition problems ({len(r['issues'])}, {r['blocking']} blocking):"))
        for i in r["issues"]:
            out.append(f"  [{i['severity']}] {i['kind']} · {i['field']}: {i['message']}")
    else:
        out.append("لا توجد تعارضات." if ar else "No conflicts found.")
    if r["declared_gaps"]:
        out.append("")
        out.append("فجوات مكتوبة في الملف:" if ar else "Gaps declared in the file:")
        out += [f"  - {g}" for g in r["declared_gaps"]]
    out.append("")
    if r["questions"]:
        out.append(f"أقل أسئلة لازم تتسأل ({len(r['questions'])}):" if ar else
                   f"Minimum questions to ask ({len(r['questions'])}):")
        for n, q in enumerate(r["questions"], 1):
            out.append(f"  {n}. {q['question']}  [{', '.join(q['fields'])}]")
        if r["questions_later"]:
            out.append(("  بعدين: " if ar else "  later: ") + " · ".join(q["group"] for q in r["questions_later"]))
    else:
        out.append("مفيش أسئلة: الملف كفاية للمهام دي." if ar else "No questions needed for these tasks.")
    return "\n".join(out)


def cmd_check(a):
    path = a.file or find_context_file()
    if not path:
        sys.stderr.write("error: no file given and no growth-context.md found in ./, .claude/ or context/\n")
        sys.exit(2)
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as e:
        sys.stderr.write(f"error: can't read {path}: {e}\n")
        sys.exit(2)
    tasks = [t.strip() for t in a.task.split(",") if t.strip()]
    bad = [t for t in tasks if t not in TASKS + ["all"]]
    if bad:
        sys.stderr.write(f"error: unknown task {', '.join(bad)} (use {', '.join(TASKS)} or all)\n")
        sys.exit(2)
    r = check_text(text, tasks, a.lang)
    if a.json:
        print(json.dumps(dict(file=path, **r), ensure_ascii=False, indent=2))
    else:
        print(render(path, r, a.lang))
    if a.strict and r["blocking"]:
        sys.exit(1)


def cmd_fields(_):
    for section, keys in SECTIONS.items():
        print(f"## {section}")
        for k in keys:
            used = [t for t in TASKS if k in REQUIRED[t]]
            print(f"  {k:<22} {', '.join(used) if used else '(optional)'}")


SELFTEST_BROKEN = """# Growth context — broken
## Business
- product: Phone cases
- business_type: cod-ecommerce
- country: Egypt
- language: Arabic
## Metric definitions
- conversion: order placed
- revenue_counts_at: placed and delivered
- currency:
- order_placed: Shopify order created
- ads_report_uses: placed
## Known gaps / conflicts
- conflict: ads say 300 sales, courier says 190
"""


def cmd_selftest(_):
    r = check_text(SELFTEST_BROKEN, ["analytics"])
    kinds = {(i["kind"], i["field"]) for i in r["issues"]}
    assert ("conflict", "revenue_counts_at") in kinds, kinds
    assert ("missing-definition", "currency") in kinds, kinds
    assert ("missing-definition", "timezone") in kinds, kinds
    assert ("missing-definition", "order_confirmed") in kinds, kinds
    assert ("declared-conflict", "conflict") in kinds, kinds
    assert r["blocking"] == 4, r["blocking"]
    # analytics needs 7 common + 14 own + 3 COD = 24 fields; 8 filled
    # (product, business_type, country, language, conversion, revenue_counts_at, order_placed, ads_report_uses)
    rep = r["tasks"]["analytics"]
    assert rep["required"] == 24 and len(rep["filled"]) == 8, rep
    assert len(r["questions"]) == 5 and r["questions"][0]["group"] == "revenue", r["questions"]
    # one stage only, n/a counts as answered, two currencies need an fx rule
    assert stages_in("delivered (cash collected, not placed)") == ["delivered"]
    assert status("n/a") == "n/a" and status("[needs data]") == "missing" and status("") == "missing"
    two = check_text("## Metric definitions\n- currency: SAR and AED\n- timezone: Asia/Riyadh\n", ["analytics"])
    assert any(i["field"] == "fx_rule" for i in two["issues"])
    # the shipped examples must have no blocking issue
    here = os.path.dirname(os.path.abspath(__file__))
    ex = os.path.normpath(os.path.join(here, "..", "..", "..", "context", "examples"))
    checked = 0
    if os.path.isdir(ex):
        for fn in sorted(os.listdir(ex)):
            if fn.endswith(".growth-context.md"):
                with open(os.path.join(ex, fn), encoding="utf-8") as fh:
                    er = check_text(fh.read())
                assert er["blocking"] == 0, (fn, er["issues"])
                assert all(t["ready"] for t in er["tasks"].values()), (fn, er["tasks"])
                checked += 1
    print(f"selftest: broken fixture flagged correctly; {checked} example file(s) clean")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] not in ("check", "fields", "selftest", "-h", "--help") and not argv[0].startswith("-"):
        argv.insert(0, "check")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("check", help="check a growth-context.md")
    s.add_argument("file", nargs="?", help="path (default: growth-context.md, .claude/, context/)")
    s.add_argument("--task", default="all", help="comma list: " + ", ".join(TASKS) + " or all")
    s.add_argument("--lang", choices=["en", "ar"], default="en", help="language of the report and questions")
    s.add_argument("--json", action="store_true", help="machine-readable output")
    s.add_argument("--strict", action="store_true", help="exit 1 when a blocking issue is found")
    s.set_defaults(fn=cmd_check)
    s = sub.add_parser("fields", help="list known fields and which tasks need them")
    s.set_defaults(fn=cmd_fields)
    s = sub.add_parser("selftest", help="run built-in checks")
    s.set_defaults(fn=cmd_selftest)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
