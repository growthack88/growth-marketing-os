# Growth context — Nakhla Performance

<!-- growth-context v1 · Growth Marketing OS -->

> **DEMO DATA — fictional, for learning.** Nakhla Performance is an invented MENA performance agency that manages client ad accounts. Every name, number and date below is made up to show a fully filled file. Do not use these numbers as benchmarks.

## Business

- business_name: Nakhla Performance (DEMO)
- product: Paid media management (Meta, TikTok, Snapchat, Google) plus creative production and monthly reporting for e-commerce brands
- business_type: agency
- market: E-commerce brands selling in Saudi Arabia, the UAE and Egypt
- country: United Arab Emirates (HQ), clients in Saudi Arabia, UAE and Egypt
- language: Arabic and English
- dialect: Gulf (Saudi) and Egyptian for client ad copy; English for reports to UAE clients
- icp: Founder or marketing lead of an e-commerce brand spending 40,000–400,000 SAR a month on ads, unhappy with
  their current agency's reporting or results, usually after a bad quarter or before Ramadan.
- revenue_model: Monthly retainer plus a share of ad spend above a threshold; 3-month minimum
- offer: Setup audit in week 1, then retainer from 9,000 SAR per month (up to 100,000 SAR spend) + 8% of spend above it [DEMO]
- growth_stage: growing
- current_goal: From 14 to 20 active retainers by 30 June 2027 while keeping client churn under 2 per quarter [DEMO]

## Channels

- acquisition_channels: Referrals from current clients, founder LinkedIn posts, partner Shopify developers, a free ad-account audit offer [DEMO]
- owned_channels: Newsletter for e-commerce founders (about 1,100 subscribers), WhatsApp groups with clients [DEMO]
- sales_channel: Audit call → proposal → contract; founder closes all deals

## Resources

- team: 2 founders, 4 media buyers, 2 designers, 1 video editor, 1 account manager [DEMO]
- monthly_budget: 15,000 AED per month for the agency's own marketing [DEMO]
- tools: Meta / TikTok / Snapchat / Google Ads managers, Looker Studio reports, n8n for report automation, ClickUp, HubSpot

## Constraints

- constraints: Each media buyer can run at most 4 client accounts well; clients own their ad accounts and stores; client data cannot be shared across clients
- compliance: Client NDAs; Saudi PDPL and UAE PDPL for any customer lists; platform policies per client vertical
- seasonality: Ramadan, White Friday / Black Friday and back-to-school drive most client spend; onboarding before Ramadan is the busiest time

## Brand voice

- voice: Direct, numbers-first, no jargon with clients; admits bad weeks early
- words_to_use: رقم الأسبوع, اللي اشتغل واللي ما اشتغلش, القرار الجاي
- words_to_avoid: guaranteed ROAS, "we scale any brand", vanity metrics without revenue
- example_copy: «تقرير بصفحة واحدة: كم صرفنا، كم رجع فعلاً للحساب البنكي، وإيش بنغيّر الأسبوع الجاي» (proposal deck, 2026) [DEMO]

## Data sources

- ads_data: Each client's ad platform exports (account / campaign / ad level, daily) pulled by n8n
- store_or_product_data: Each client's Shopify or Salla orders export, plus the client's own delivered-orders sheet for COD clients
- analytics: Client GA4 properties where they exist
- crm_or_email: HubSpot for the agency's own pipeline; client CRMs are read-only when shared
- customer_voice: Client feedback calls, churned-client exit notes, comments on client ads
- reporting_cadence: Weekly client report on Sunday (Gulf) / Saturday (Egypt); monthly business review per client

## Metric definitions

- conversion: For the agency itself: a booked audit call. For each client: the conversion written in that client's own growth-context.md
- revenue_basis: Agency revenue: net retainer + spend share invoiced, excluding VAT. Client revenue: as defined in each client's file
- revenue_returns: after-returns for client revenue (client's own return window); n/a for agency fees
- revenue_counts_at: paid
- currency: AED for agency books; client reports in the client's currency (SAR, AED, EGP)
- fx_rule: Cross-client dashboards convert to AED at the UAE Central Bank month-average rate of the reported month
- timezone: Asia/Dubai for agency reporting; each client report uses the client's store timezone (Asia/Riyadh, Africa/Cairo)
- active_customer: A client with a signed retainer whose ads ran in the last 28 days
- order_placed: n/a for the agency; COD clients define it in their own file
- order_confirmed: n/a for the agency; COD clients define it in their own file
- order_delivered: n/a for the agency; COD clients define it in their own file
- ads_report_uses: Per client, written on page 1 of every client report (placed, confirmed, delivered or paid)
- store_report_uses: Per client, from the client's store export
- finance_report_uses: paid (agency invoices)
- attribution_window: Per client, written on page 1 of every client report; default Meta 7-day click / 1-day view

## Known gaps / conflicts

- gap: 3 COD clients don't send delivered-order sheets on time, so their weekly report shows placed orders only [DEMO]
- gap: No shared definition of "qualified lead" between the two founders for the agency's own pipeline
- conflict: none known
