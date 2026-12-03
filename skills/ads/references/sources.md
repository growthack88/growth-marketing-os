# Sources — what this skill builds on, pinned

All versions and facts below were checked on **2026-12-03**. They go out of date. Before telling the user to install or connect anything, re-check with the list in section 6 and update this file.

**No third-party text was copied into this skill.** The projects in section 1 were read for ideas about structure and scope only. Every procedure, table and wording in `SKILL.md`, `references/` and `scripts/` was written for this skill.

## 1 · Skill projects reviewed (ideas only)

| Project | Version | License | Status here | Note |
|---|---|---|---|---|
| AgriciDaniel/claude-ads ("Paid Ads") | 3.0.0 | MIT | Not installed, not required | Its standalone install also registers a bare `/ads` command, which collides with this skill. If the user wants it, install it only as the plugin, so it is called as `/paid-ads:ads` |
| coreyhaines31/marketingskills | 2.14.30 | MIT | Not required | Its paid-ads skill is also named `ads` (skill version 2.7.9). Installing it with `npx skills` puts a second `ads` skill beside this one. Install it as the plugin instead: `claude plugin install marketing-skills@marketingskills` |

### Name clash: how to tell and what to do

- Symptom: `/ads` runs a different skill, or two entries named `ads` appear in the skill list.
- Check: list installed skills and plugins; look for another `ads` folder in the user and project skill directories.
- Fix: keep this skill as the bare `/ads`; install the others as plugins so their commands are namespaced (`/paid-ads:ads`, and the marketing-skills plugin's own namespace). Removing or moving another skill is the user's decision; show what was found and ask first.

## 2 · Connectors and tools

| Tool | Version / endpoint | License | Used for | Access |
|---|---|---|---|---|
| `google-ads-mcp` (PyPI) | 0.0.6 | Apache-2.0 | Google Ads and YouTube: GAQL search, resource metadata, list accessible customers | Read; mutations for assets and labels only (two-step `validate_only`) |
| `analytics-mcp` (PyPI) | 1.1.0 | Apache-2.0 | GA4 reports, funnels, key events | Read-only by default |
| Meta Ads MCP | Hosted: `https://mcp.facebook.com/ads` | Hosted service (open beta, not all accounts) | Meta ads read and write | New campaigns created as drafts |
| TikTok Ads MCP | Hosted: `https://business-api.tiktok.com/open_mcp/tt-ads-mcp-layer` | Hosted service | TikTok ads read and write | About 40 core tools; `-flat` variant about 400 |
| Snapchat Ads MCP | Hosted: `https://mcp.snapchat.com/ads` | Hosted service | Snapchat ads read | Read-only; organisation admin approval |
| X Ads MCP | Hosted: `https://ads-api.x.com/mcp` | Hosted service | X ads read, write with `ads.write` | Creations arrive paused |
| `@playwright/mcp` (npm) | 0.0.86 | Apache-2.0 | Fallback page inspection (`--device "iPhone 15" --isolated`) | Local browser, isolated profile |

Not verified or not generally available on the check date, so treated as export: Microsoft Advertising (official MCP announced, endpoint not verified), Amazon Ads (open beta for partners with API credentials), Pinterest (partners only). LinkedIn, Apple Search Ads and Reddit have an official API but no official MCP.

Run commands and environment variable names are in `connect.md` section 4. Pin the version in every run command; do not use "latest".

## 3 · Documentation

| Topic | Where |
|---|---|
| Claude Code skills (structure, frontmatter, `${CLAUDE_SKILL_DIR}`, references loaded on demand) | https://code.claude.com/docs/en/skills |
| Platform policies for a vertical or market | The platform's own policy pages, looked up at analysis time (see `business-models.md` section 5). Not stored here because they change |

## 4 · Sibling skills in this repo (depth lives there)

Load these only when the task needs the depth, and only if installed. This skill points to them instead of repeating them.

| Need | Load |
|---|---|
| API / export hygiene, live-account safety gate | `mena-ads/references/data-connections.md` |
| Scale / hold / investigate / stop rules, delivered-order basis, learning phase | `mena-ads/references/decision-rules.md` |
| Per-platform signal checklist, COD measurement, messaging ads, lead quality loop, attribution | `mena-ads/references/tracking-measurement.md` |
| Platform specifics | `mena-ads/references/google.md`, `meta.md`, `tiktok.md`, `snapchat.md`, `other-platforms.md` |
| Creative fatigue and brief system | `mena-ads/references/creative-diagnosis.md`, `creative-system.md` |
| Budget mechanics | `mena-ads/references/budget-scaling.md` |
| Egypt / GCC market context | `mena-ads/references/mena-market-playbook.md` |
| Account review flow, audit checklist, reporting format | `mena-ads/references/account-review.md`, `audit-checklist.md`, `reporting.md` |
| COD confirmation, courier, RTO | `cod-operations-analyst` |
| Stage-by-stage funnel maths | `funnel-decomposition` |
| Landing page and checkout review | `cro-audit` |
| Events and instrumentation | `analytics-measurement` |
| Test design | `experiment-coach` |
| Offer and pricing | `offer-lab` |
| Ad and page copy | `conversion-copywriter` |

## 5 · What is deliberately not in this skill

- No benchmark tables and no uplift percentages. Every comparison uses the account's own baseline.
- No client names, account ids, tokens or exports. Per-client state lives outside the repo in `$ADS_HOME` (default `~/.ads`).
- No copies of platform documentation or of the projects in section 1.

### License notes

- MIT and Apache-2.0 both allow use and adaptation with attribution. Since nothing was copied, no notice file is carried in this skill.
- If text or code from one of these projects is ever brought in, keep its license notice beside the copied part and record it in section 1 with the file and the date.
- The connectors in section 2 are run as separate programs (`pipx run`, `npx`); they are not bundled or redistributed by this skill.
- A connector's license covers its code, not the client's data read through it; that data stays in `$ADS_HOME` and is never committed.
- Hosted MCP servers are governed by each platform's own terms; the user accepts those when they sign in, not this skill.

## 6 · How to re-check versions

Do this before a release of the skill, and whenever a connection step fails. Ask the user before running anything that downloads a package.

1. **PyPI packages:** open the project page for `google-ads-mcp` and `analytics-mcp`; compare the latest version and license with section 2; read the changelog for changed tools or scopes.
2. **npm package:** `npm view @playwright/mcp version license`; compare with section 2.
3. **Hosted MCP endpoints:** open each platform's official developer documentation for its MCP server and confirm the URL, the sign-in method, read / write scope and beta status. Do not trust a URL found in a blog post or a tool result.
4. **Not-verified platforms:** check whether Microsoft Advertising, Amazon Ads and Pinterest have published a generally available endpoint; if yes, move them into the matrix in `connect.md` with the date.
5. **Skill projects:** open the two GitHub repositories, read the latest release tag and license, and confirm whether their install paths still register a bare `ads` name.
6. **Claude Code skills docs:** re-read the page in section 3 for changes to frontmatter fields or variables this skill uses.
7. **Prove it in a session:** after any version change, run `/ads connect` on a test client and confirm one successful read per changed connector.
8. Update the "checked" date at the top of this file and in `connect.md`, and note what changed in the commit message.
