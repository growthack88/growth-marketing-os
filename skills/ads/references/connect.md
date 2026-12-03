# /ads connect — find the data, prove the access, label the gaps

Goal: one connection table per client that says, for every source, which account is selected, whether a real read worked, what can be changed, and how fresh the data is. Platform facts below were checked on 2026-12-03; re-check them with `sources.md` before telling the user to install anything.

## 1 · Discover sources (do this before asking the user anything)

1. **Session tools.** List the MCP tools already available in this session. Group them by platform (ads, analytics, store, payments, CRM, browser). A tool that is listed but needs sign-in counts as "not connected yet".
2. **Client file.** Run `client show` for the client. Read business model, currency, timezone and unit costs from `client.json`, and the last saved state from `connections.json`. If the client does not exist, run `client init` first.
3. **Project repo (if the work is inside one).** Read `.env.example` (or the equivalent sample file) for key NAMES only, to learn which platforms the project already talks to. Never open `.env`, never print or copy a value.
4. **Ask only for what is still unknown:** which ad platforms carry spend, where real orders / payments / leads are recorded, and who owns each account.

## 2 · One row per source

Fill every column. Save with `connection set`, print with `connection table`.

| Column | Rule |
|---|---|
| Source | Platform or system name |
| Selected account | Account name as shown by the platform. Keep ids in `$ADS_HOME` only, never in the repo or in a report that leaves the client |
| Currency | Read from the account, not assumed. Flag a mismatch with `client.json` |
| Timezone | Read from the account. Flag a mismatch: day boundaries will not line up with the store |
| Read access | "proven" only after one successful read query that returns rows from the correct account. A listed account is not proof |
| Mutations available | List the change types the tool really exposes in this session (none / drafts only / assets and labels / full). Do not infer from the platform's general capability |
| Last data date | Latest date with data in the read query. Note the platform's reporting delay if the last day looks partial |
| Status | connected / export / missing |

Proof query: ask for spend and the primary conversion by day for the last 7 complete days. Check that the account name, currency and totals look like the account the user means. If several accounts are accessible, show the list and let the user choose; never pick one silently.

## 3 · Secrets

- The user signs in themself: OAuth through `/mcp`, or their own terminal for Google ADC. Claude cannot start or finish a sign-in.
- Never ask for a token, password, API key, verification code or callback URL in chat. If the user pastes one, do not use or repeat it; tell them to rotate it.
- Never write a secret to the repo or to `$ADS_HOME`. `connections.json` holds names, status and dates only.
- Environment variable names may be written down. Values may not.

## 4 · Platform matrix (checked 2026-12-03)

| Platform | Integration | How it connects | Read | Write | Notes |
|---|---|---|---|---|---|
| Google Ads + YouTube | `google-ads-mcp` 0.0.6 (PyPI, Apache-2.0). Run: `pipx run --spec "google-ads-mcp==0.0.6" google-ads-mcp` | Google ADC with scope `adwords`. Env names: `GOOGLE_APPLICATION_CREDENTIALS`, `GOOGLE_CLOUD_PROJECT`, optional `GOOGLE_ADS_LOGIN_CUSTOMER_ID` | search (GAQL), resource metadata, list accessible customers | Assets and labels only, two-step with `validate_only` | No budget, bid or status mutations. Those are done by the user in the Google Ads UI |
| GA4 | `analytics-mcp` 1.1.0 (Apache-2.0). Run: `pipx run --spec "analytics-mcp==1.1.0" analytics-mcp` | Google ADC with scope `analytics.readonly` | Reports, funnels, key events, property details | None by default | Read-only by default |
| Meta | Official hosted MCP `https://mcp.facebook.com/ads` | Facebook sign-in | Yes | Yes | Open beta, not available to all accounts. New campaigns are created as drafts |
| TikTok | Official MCP `https://business-api.tiktok.com/open_mcp/tt-ads-mcp-layer` | TikTok for Business sign-in | Yes | Yes | About 40 core tools. A `-flat` variant exposes about 400; use the core one unless a tool is missing |
| Snapchat | Official MCP `https://mcp.snapchat.com/ads` | Snapchat sign-in | Yes | No | Read-only. An organisation admin must approve the agent first |
| X | Official MCP `https://ads-api.x.com/mcp` | OAuth scope `ads.read`; add `ads.write` only when changes are wanted | Yes | With `ads.write` | Created entities arrive paused |
| Microsoft Advertising | Official MCP announced | Endpoint not verified | Export | No | Treat as export until the endpoint is verified |
| Amazon Ads | Official MCP, open beta | Partners with API credentials only | Export otherwise | No | Use it only if the client already has partner API credentials |
| Pinterest | Partners only | — | Export | No | |
| LinkedIn, Apple Search Ads, Reddit | Official API only, no official MCP | — | Authorised UI in the browser, or export | No | |

Business outcome sources (the numbers that decide, not the platform's own):

| Source | How to read it |
|---|---|
| Shopify | Connector if present, else admin export of orders |
| Stripe | Connector if present, else export of payments / subscriptions |
| PostHog or another product analytics tool | Its connector or an export of the funnel events |
| CRM | Connector or export of leads with stage and timestamps |
| Shipping / COD courier sheet | Export with order id and final delivery status |
| App attribution (AppsFlyer, Adjust) | Export of installs and in-app events by media source |

Start from what the client already has. Propose a new subscription only when a named decision cannot be made without it, and say which decision.

Page inspection: use the browser tools already in the session, mobile viewport first. Fallback: `@playwright/mcp@0.0.86` (Apache-2.0) with `--device "iPhone 15" --isolated`.

For platform-specific hygiene when reading through an API (micros, date ranges, default attribution settings) load `mena-ads/references/data-connections.md` if installed. For the live-account safety gate, the same file, section 3.

## 5 · Fallback ladder when there is no direct connection

1. **Official integration** (matrix above).
2. **Authorised platform UI in the user's own browser session.** Read only. The user is already signed in; never type credentials, never accept a permission prompt for them, never click a control that changes the account.
3. **Export.** Run `exports <platform>` to print the exact spec, and give it to the user as is. Minimum spec per platform:

| Platform | Report | Columns | Breakdown |
|---|---|---|---|
| Google Ads | Campaign report + Search terms report + Asset group / ad report | Campaign, type, status, cost, impressions, clicks, conversions, conversion value, conversion action name | Day; device and network as second files if needed |
| Meta | Ads Manager export at ad level | Campaign, ad set, ad name, amount spent, impressions, reach, frequency, link clicks, outbound clicks, landing page views, adds to cart, checkouts initiated, purchases, purchase value, attribution setting | Day; placement and age/gender as separate files |
| TikTok | Ad-level report | Campaign, ad group, ad, cost, impressions, clicks, video views (2s, 6s, 100%), conversions, conversion value, optimisation event | Day |
| Snapchat | Ad-level report | Campaign, ad squad, ad, spend, impressions, swipe-ups, video views, purchases, purchase value, attribution window | Day |
| Microsoft | Campaign + Search term reports | Campaign, cost, impressions, clicks, conversions, revenue, goal name | Day |
| LinkedIn | Campaign performance export | Campaign group, campaign, creative, spend, impressions, clicks, leads, lead form opens, conversions | Day |
| Apple Search Ads | Campaign + Keyword + Search terms reports | Campaign, ad group, keyword, search term, spend, impressions, taps, installs (tap-through), new downloads, redownloads | Day; country |
| Amazon | Sponsored Products / Brands / Display campaign reports + Search term report | Campaign, spend, impressions, clicks, orders, sales, attribution window | Day; ASIN / SKU |
| Pinterest | Ad-level report | Campaign, ad group, pin, spend, impressions, outbound clicks, checkouts, order value, attribution window | Day |
| Reddit | Ad-level report | Campaign, ad group, ad, spend, impressions, clicks, conversions, conversion value | Day |
| X | Ad-level report | Campaign, ad group, ad, spend, impressions, link clicks, conversions, conversion value | Day |
| Store orders | All orders, not only paid | Order id, created at, status, payment method (COD / prepaid), subtotal, discount, shipping charged, refund amount, cancel reason, UTM source / medium / campaign, landing page, SKU and quantity, final delivery status if stored | One row per order |
| Subscriptions | Customers / subscriptions export | Customer id, signup date, trial start, first payment date, plan, amount, currency, renewal dates, cancel date, refund, acquisition source | One row per customer or per invoice |

Rules for every export: same date range across all files (default: last 30 complete days plus the 30 before; `ads.py exports <source>` prints the exact spec and wins if this table differs, long enough to cover the conversion lag), account timezone and currency stated, raw CSV not a screenshot, ad names untouched. Save files under the client's `exports/` and note the file name and date in the connection table.

## 6 · Continue with what exists

- Never block the whole report on one missing source. Analyse what is connected and exported.
- Label every section of every later report: **connected** (read through a proven integration), **export** (file, with its date) or **missing** (with the one export or sign-in that would fill it).
- A "missing" business-outcome source lowers confidence in every decision that depends on it; say so in that decision, do not hide it in a footnote.
- Run `check` after connecting to list mismatches (currency, timezone, stale dates) before any analysis.

## 7 · Output of /ads connect

1. The connection table (section 2 columns).
2. Mismatches found (currency, timezone, wrong account, stale data).
3. What the user must do themself, in order, each as one line (sign in through `/mcp`, approve the agent, run one export).
4. What can already be analysed now, and what is waiting.
