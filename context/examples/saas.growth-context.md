# Growth context — Daftar

<!-- growth-context v1 · Growth Marketing OS -->

> **DEMO DATA — fictional, for learning.** Daftar is an invented Arabic/English B2B SaaS. Every name, number and date below is made up to show a fully filled file. Do not use these numbers as benchmarks.

## Business

- business_name: Daftar (DEMO)
- product: Leave, attendance and payroll-prep software for small companies, Arabic and English interface, web + mobile app
- business_type: saas
- market: Small and mid-size companies in Saudi Arabia and the UAE
- country: Saudi Arabia (main), United Arab Emirates
- language: Arabic and English
- dialect: White Arabic for marketing, English for UAE campaigns; Saudi terms in sales calls
- icp: Owner or HR/office manager at a 15–150 employee company in Saudi Arabia that still tracks leave and attendance in Excel
  and WhatsApp; triggered by a labour-office audit, a payroll mistake, or passing 20 employees.
- revenue_model: Subscription per employee per month, billed monthly or annually (annual = 2 months free)
- offer: 14-day free trial without a card, then 12 SAR per employee per month, minimum 15 employees; free data import from Excel
- growth_stage: early
- current_goal: New paying companies from 18 to 30 per month by 31 March 2027 at a payback under 9 months [DEMO]

## Channels

- acquisition_channels: Google Search ads (Arabic + English), LinkedIn content by the founder, partner accountants, organic search for "نظام حضور وانصراف" [DEMO]
- owned_channels: Email list of about 2,400 trial sign-ups and newsletter readers; in-app messages; WhatsApp for sales follow-up [DEMO]
- sales_channel: Self-serve trial → in-app upgrade; companies above 60 employees get a demo call with sales

## Resources

- team: 2 founders (product + sales), 4 engineers, 1 marketer, 1 customer success [DEMO]
- monthly_budget: 35,000 SAR per month for ads and content [DEMO]
- tools: HubSpot (free CRM), Stripe and a local card gateway, Mixpanel, Google Ads, Webflow site

## Constraints

- constraints: Payroll export works with 3 local banks only; no ZATCA e-invoicing integration yet; Arabic help center is half translated
- compliance: Saudi PDPL for employee data; no claims of official government integration we don't have
- seasonality: Slow during Ramadan and the summer; budget decisions cluster in December–January

## Brand voice

- voice: Calm, clear, respectful of HR people's time; White Arabic, short sentences, no hype
- words_to_use: بدون Excel, في دقيقة, بياناتك محفوظة
- words_to_avoid: ثورة, الأول في الشرق الأوسط, "AI-powered" without saying what it does
- example_copy: «اعرف مين حاضر ومين في إجازة من غير ما تفتح Excel» (Google Search ad headline, Oct 2026) [DEMO]

## Data sources

- ads_data: Google Ads export (campaign / keyword), LinkedIn page analytics
- store_or_product_data: Stripe + gateway exports (subscriptions, refunds), admin DB report of active companies
- analytics: Mixpanel (sign-up, activation events), Webflow site sessions
- crm_or_email: HubSpot (deals for demo calls), email tool lists
- customer_voice: Support tickets in HubSpot, 11 recorded onboarding calls, cancellation survey answers [DEMO]
- reporting_cadence: Weekly growth meeting on Monday; MRR closes on the 1st of each month

## Metric definitions

- conversion: Trial started (company account created and first employee added)
- revenue_basis: Net MRR excluding VAT, after discounts
- revenue_returns: after-returns (refunds within 14 days removed from the month)
- revenue_counts_at: paid
- currency: SAR
- fx_rule: AED invoices converted at 1 AED = 1.02 SAR fixed for reporting [DEMO]
- timezone: Asia/Riyadh
- active_customer: Paying company where at least one manager approved a leave or attendance record in the last 28 days
- order_placed: n/a
- order_confirmed: n/a
- order_delivered: n/a
- ads_report_uses: trial (Google Ads conversion = trial started, imported from Mixpanel)
- store_report_uses: paid
- finance_report_uses: paid
- attribution_window: Google Ads 30-day click; Mixpanel first-touch UTM

## Known gaps / conflicts

- gap: Mixpanel misses about a fifth of sign-ups that come through the mobile app (tracking fix planned) [DEMO]
- gap: No reason codes for trials that never add a second employee
- conflict: none known
