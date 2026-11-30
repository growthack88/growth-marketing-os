# Growth context — Fanous Home

<!-- growth-context v1 · Growth Marketing OS -->

> **DEMO DATA — fictional, for learning.** Fanous Home is an invented Egyptian COD store. Every name, number and date below is made up to show a fully filled file. Do not use these numbers as benchmarks.

## Business

- business_name: Fanous Home (DEMO)
- product: Kitchen and home gadgets (vegetable choppers, spice racks, storage sets), 40 active products, own website
- business_type: cod-ecommerce
- market: Egypt, online shoppers outside the big retail chains
- country: Egypt
- language: Arabic
- dialect: Egyptian
- icp: Women 25–45 running a household in Cairo, Giza and Alexandria who buy home tools from Facebook and Instagram ads,
  pay cash on delivery because they don't trust prepaying an unknown store, and compare with what they saw at the local market.
- revenue_model: One-off orders, cash on delivery; about 1 in 5 customers orders again within 90 days [DEMO]
- offer: Single product 450–890 EGP, free delivery in Cairo and Giza, 55 EGP elsewhere, open the box before paying, 14-day exchange
- growth_stage: growing
- current_goal: Delivered orders from 700 to 900 per 28 days by 31 January 2027 without raising ad spend above 130,000 EGP per 28 days [DEMO]

## Channels

- acquisition_channels: Meta ads (Facebook + Instagram) about 85% of orders, TikTok ads about 10%, organic and repeat about 5% [DEMO]
- owned_channels: WhatsApp Business (about 9,000 past customers who opted in), Facebook page, no email list [DEMO]
- sales_channel: Website checkout (Shopify, COD only) → confirmation call or WhatsApp by the store team → courier

## Resources

- team: Owner (runs ads), 1 designer part-time, 2 confirmation agents, 1 warehouse person [DEMO]
- monthly_budget: 120,000–130,000 EGP ad spend per 28 days [DEMO]
- tools: Shopify, Meta Ads Manager, TikTok Ads Manager, courier dashboard, Google Sheets for confirmation

## Constraints

- constraints: Stock arrives every 6 weeks from one importer; no prepaid payment option yet; cannot deliver to Sinai and the far south
- compliance: Meta policies on before/after claims; no fake discounts (the "was" price must be a real past price)
- seasonality: Ramadan and the weeks before Eid are the peak; summer is slow for kitchen tools

## Brand voice

- voice: Friendly Egyptian, practical, like a neighbour who tested the product first
- words_to_use: جرّبناه, هيوفر وقتك, افتح وعاين قبل ما تدفع
- words_to_avoid: الأفضل في مصر, أرخص سعر, any medical or "100%" claims
- example_copy: «قطّع البصل في ١٠ ثواني من غير دموع — افتح الكرتونة وجرّبه قبل ما تدفع» (Meta ad, Ramadan 2026) [DEMO]

## Data sources

- ads_data: Meta Ads Manager export (campaign / ad level, daily), TikTok Ads Manager export
- store_or_product_data: Shopify orders export (placed orders, with UTM and product)
- analytics: Shopify analytics (sessions), no GA4
- crm_or_email: Confirmation sheet in Google Sheets (status per order: confirmed / cancelled / no answer); courier dashboard export (delivered / refused / returned)
- customer_voice: WhatsApp chats, confirmation-agent notes on cancellations, courier refusal reasons
- reporting_cadence: Weekly on Sunday, 28-day comparison monthly

## Metric definitions

- conversion: Order placed on the website (Shopify order created)
- revenue_basis: Net of discounts, excluding delivery fees
- revenue_returns: after-returns (14-day exchange window closed)
- revenue_counts_at: delivered
- currency: EGP
- fx_rule: n/a
- timezone: Africa/Cairo
- active_customer: Has at least one delivered order in the last 90 days
- order_placed: A Shopify order created at checkout (registered order), before any call
- order_confirmed: The customer confirmed by call or WhatsApp; cancelled and no-answer after 3 tries are not confirmed
- order_delivered: The courier handed over the parcel and collected the cash
- ads_report_uses: placed (the Meta and TikTok Purchase event fires on the thank-you page)
- store_report_uses: placed
- finance_report_uses: delivered
- attribution_window: Meta 7-day click / 1-day view; TikTok 7-day click

## Known gaps / conflicts

- gap: Courier refusal reasons are free text and only about half of refused parcels have one [DEMO]
- gap: No sessions-by-product data before September 2026
- conflict: The owner's weekly sheet says "sales" for placed orders, finance says "sales" for delivered orders — always say which one
