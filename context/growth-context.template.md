# Growth context — <business name>

<!-- growth-context v1 · Growth Marketing OS · https://github.com/growthack88/growth-marketing-os -->

Copy this file to the root of your project as `growth-context.md` and fill it once. Every Growth Marketing OS skill reads it first, so you stop repeating the same answers in every chat.

**How to fill it (the format is machine-checked):**

- Keep the `## Section` headings exactly as they are.
- One field per line: `- key: value`. Keep the key, write the value after the colon. A long value can continue on the next line if that line is indented by two spaces.
- Leave a value empty if you don't know it yet. Write `n/a` when a field does not apply to your business (for example order stages for a SaaS). Never guess a number: write `[needs data]`.
- `gap:` and `conflict:` lines in the last section can repeat.
- Check the file any time: `python3 skills/growth-context/scripts/context_check.py check growth-context.md --task all`

## Business

> What you sell, to whom, where, and what you are trying to achieve now.

- business_name:
- product:
- business_type:
  <!-- one of: cod-ecommerce · prepaid-ecommerce · saas · agency · marketplace · services · app · other -->
- market:
- country:
- language:
- dialect:
  <!-- Egyptian · Gulf (Saudi) · Levantine · White Arabic · MSA · English … -->
- icp:
  <!-- the buyer: who, size/role, the trigger that makes them buy, what they use today -->
- revenue_model:
  <!-- one-off orders · subscription (monthly/annual) · retainer · commission · mixed -->
- offer:
  <!-- the main offer with its price, guarantee, delivery/payment terms -->
- growth_stage:
  <!-- idea · pre-launch · early (first customers) · growing · scaling -->
- current_goal:
  <!-- one goal with a number and a date, e.g. "delivered orders from 700 to 900 per 28 days by 31 Jan" -->

## Channels

- acquisition_channels:
  <!-- where new customers come from today, biggest first -->
- owned_channels:
  <!-- email list, WhatsApp, SMS, community, app push … with size if known -->
- sales_channel:
  <!-- where the sale closes: website checkout, WhatsApp, call center, sales team, marketplace -->

## Resources

- team:
- monthly_budget:
  <!-- marketing budget per month, with currency -->
- tools:

## Constraints

- constraints:
  <!-- what you can't change now: stock, price floor, delivery areas, approvals, tech -->
- compliance:
  <!-- platform policies, regulated claims, data rules -->
- seasonality:

## Brand voice

- voice:
- words_to_use:
- words_to_avoid:
- example_copy:
  <!-- one line of copy you were happy with, with where it ran -->

## Data sources

> Where each number lives. Name the tool and the export, so a skill knows what to ask for.

- ads_data:
- store_or_product_data:
- analytics:
- crm_or_email:
- customer_voice:
  <!-- reviews, support tickets, WhatsApp chats, interviews, call notes -->
- reporting_cadence:

## Metric definitions

> The one source of truth. When two reports disagree, skills use the definitions below.

- conversion:
  <!-- the action that counts as a conversion, e.g. "order placed", "trial started", "qualified lead" -->
- revenue_basis:
  <!-- gross or net (say net of what: discounts, VAT, shipping, fees) -->
- revenue_returns:
  <!-- before-returns or after-returns (and after how many days) -->
- revenue_counts_at:
  <!-- ONE stage: placed · confirmed · delivered · paid -->
- currency:
- fx_rule:
  <!-- required if you report in more than one currency: which rate, which day -->
- timezone:
  <!-- IANA name, e.g. Africa/Cairo, Asia/Riyadh — ad platforms and stores often differ -->
- active_customer:
  <!-- e.g. "ordered in the last 90 days", "logged in and used X in the last 28 days" -->
- order_placed:
  <!-- COD: what a "registered/placed" order is. Others: n/a -->
- order_confirmed:
  <!-- COD: confirmed by call/WhatsApp. Others: n/a -->
- order_delivered:
  <!-- COD: handed over and cash collected. Others: n/a -->
- ads_report_uses:
  <!-- which stage the ad platform counts as a purchase/conversion -->
- store_report_uses:
  <!-- which stage the store/product dashboard counts -->
- finance_report_uses:
  <!-- which stage finance/accounting counts -->
- attribution_window:

## Known gaps / conflicts

> Write what you already know is missing or disagrees. Skills will not pretend it isn't.

- gap:
- conflict:
