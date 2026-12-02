# Google Merchandise Store: capstone data pack

**Source:** Google Analytics 4 sample dataset for the Google Merchandise Store (Google, BigQuery public datasets: `bigquery-public-data.ga4_obfuscated_sample_ecommerce`), extracted and summarised for this course.
**Use:** for teaching only. Do not share these files outside this course. Cite the source in your report.

**Period:** 1 Nov 2020 to 31 Jan 2021 (3 months, including Black Friday and Christmas).
**Currency:** US dollars.
Google has obfuscated (scrambled) the data, so some values are placeholders. Do not compare these numbers with the GA4 demo account: Google says they differ.

## sessions.csv: one row per visit (the main table) · 360,129 rows
| Column | Meaning |
| --- | --- |
| session_key | Unique ID of the visit |
| user_id | Anonymous ID of the visitor (same person across visits on the same browser). **Load it as text**, not as a number |
| date, weekday | Date and day of the week of the visit |
| session_number, visitor_type | 1st, 2nd, 3rd... visit of this user; "new" if session_number = 1, else "returning" |
| device, operating_system, country | Device category (desktop, mobile, tablet), operating system, country |
| first_touch_medium, first_touch_source | The channel that FIRST brought this user to the store, not the channel of this visit. Medium values: organic, (none) = direct, referral, cpc = paid search, plus placeholders |
| landing_page | First page of the visit (path only, e.g. /store.html) |
| page_views | Pages viewed in the visit |
| engaged | 1 if Google counted the visit as engaged (longer than 10 seconds, 2+ pages, or a conversion) |
| engagement_seconds | Time the page was in focus, in seconds |
| viewed_product, added_to_cart, began_checkout, added_shipping, added_payment, purchased | 1 if the visit included that step |
| orders, revenue_usd | Orders and revenue (USD) in this visit |

## customers.csv: one row per buyer (ready for RFM and segments) · 4,419 rows
| Column | Meaning |
| --- | --- |
| user_id | Same ID as in sessions.csv (load as text) |
| first_order, last_order | Dates of the first and last purchase |
| recency_days | Days from the last purchase to 31 Jan 2021 (0 = bought on 31 Jan) |
| orders | Number of orders |
| purchase_visits | Number of visits with a purchase |
| revenue_usd | Total revenue (USD) |
| device, country | Most frequent device and country in this buyer's purchase visits |
| first_touch_medium | As in sessions.csv |

Built from sessions.csv, so totals match it exactly: 5,279 orders, $362,165.

## products.csv: one row per product · 430 rows
item_name, item_category (the category with the most views; categories are scrambled, so treat them as rough), views, add_to_carts, units_sold, revenue_usd.

## pages.csv: one row per page with at least 50 page views · 458 rows
page_path, page_views, sessions_with_page, landing_sessions (visits that started on this page), sessions_with_purchase (visits that included this page and a purchase), purchase_rate_pct.

## Known data issues (decide how to handle them, and say so in your report)
| Issue | How much | Suggestion |
| --- | --- | --- |
| Channel (first_touch_medium) is `<Other>` or `(data deleted)` | about 20% of visits | Group as "unknown"; don't drop them silently |
| first_touch_source is `<Other>` | about 27% of visits | Use first_touch_medium instead |
| operating_system is `<Other>` | about 3% of visits | Usually fine to ignore |
| No page view recorded (landing_page empty, page_views = 0) | 26,446 visits (7%) | Exclude from landing-page analysis |
| Purchase with $0 revenue | 402 of 4,848 purchase visits | Tracking gap: count the order, but note it |
| Purchase without "add to cart" in the same visit | about 41% of purchases | The cart was often filled in an earlier visit. The funnel is not strictly step by step inside one visit |
| engagement_seconds = 0 | about 23% of visits | Prefer the `engaged` flag |
| item_category missing, item_name `(not set)` | 1 product each | Ignore |

## What is NOT in the data
- No advertising costs and no margins: state your assumptions (e.g. "50% margin, cost per click of $X").
- No channel per visit: only the channel that first acquired each user.
- No campaign names: almost all were placeholders, so the column was removed.
- Only 3 months, including the holiday season.
