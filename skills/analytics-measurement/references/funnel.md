# `funnel` — make the funnel data trustworthy, then hand off

The step-by-step diagnosis lives in [funnel-decomposition](../../funnel-decomposition/SKILL.md). This mode makes sure its inputs are real.

## Checks before any funnel reading

1. **Same scope per step:** same date range, timezone, device/channel filter and counting unit (sessions vs users vs events) for every step. Mixed units make "rates" above 100% or impossible drops.
2. **Monotonic:** each step ≤ the step before. If add-to-cart > product views, an event fires twice or on the wrong trigger — run `audit` check 4.
3. **Purchase step = de-duplicated** (`measure.py purchases`), and say whether it is placed or delivered.
4. **No tracking-gap days:** compare daily sessions with daily store orders; drop gap days from both periods (`measure.py report` does this).
5. **Enough volume:** at least ~30 conversions per period and segment compared; otherwise report counts and call it noisy.

## Hand-off format

Pass this table to funnel-decomposition:

| Step | Period A | Period B | Unit | Source | QA notes |
|---|---|---|---|---|---|
| Sessions | | | sessions | GA4 | gap days removed |
| Product view | | | sessions with event | GA4 | |
| Add to cart | | | sessions with event | GA4 | |
| Checkout | | | sessions with event | GA4 | |
| Purchase | | | de-duplicated orders | GA4 / store | placed |
| Delivered | | | orders | store | matured period only |
