"""
Google Merchandise Store - Repeat Buyer Retention Analytics
Marketing Analytics Capstone - Session 5
Author: Analytics Team
"""

import os
import pandas as pd  # type: ignore

# Set writable cache dir for matplotlib if needed
os.environ.setdefault('MPLCONFIGDIR', os.path.join(os.path.expanduser('~'), 'AppData', 'Local', 'Temp'))
import matplotlib.pyplot as plt  # type: ignore

print("=" * 70)
print("GOOGLE MERCHANDISE STORE: REPEAT BUYER RETENTION ENGINE")
print("=" * 70)

# 1. LOAD DATA
print("\n[1] Loading datasets...")
customers = pd.read_csv('customers.csv', dtype={'user_id': str})
sessions = pd.read_csv('sessions.csv', dtype={'user_id': str})
products = pd.read_csv('products.csv')

print(f" - Loaded {len(customers):,} customers from customers.csv")
print(f" - Loaded {len(sessions):,} sessions from sessions.csv")
print(f" - Loaded {len(products):,} products from products.csv")

# 2. PROPOSAL EVIDENCE VERIFICATION
print("\n[2] Verifying Proposal Evidence & Baseline Metrics...")

# Purchase visits split
single_visit_buyers = customers[customers['purchase_visits'] == 1]
repeat_visit_buyers = customers[customers['purchase_visits'] >= 2]

n_total_buyers = len(customers)
n_single = len(single_visit_buyers)
n_repeat = len(repeat_visit_buyers)
pct_single = 100 * n_single / n_total_buyers
pct_repeat = 100 * n_repeat / n_total_buyers

ltv_single = single_visit_buyers['revenue_usd'].mean()
ltv_repeat = repeat_visit_buyers['revenue_usd'].mean()

print(f" • Single-visit buyers: {n_single:,} ({pct_single:.1f}%) | Avg Spend: ${ltv_single:.2f}")
print(f" • Repeat-visit buyers: {n_repeat:,} ({pct_repeat:.1f}%) | Avg Spend: ${ltv_repeat:.2f} ({ltv_repeat/ltv_single:.1f}x higher)")

# Revenue breakdown from sessions (sorted by user, date, and session_key for exact attribution)
purchase_sessions = sessions[sessions['purchased'] == 1].sort_values(['user_id', 'date', 'session_key']).copy()
purchase_sessions['purchase_visit_seq'] = purchase_sessions.groupby('user_id').cumcount() + 1

total_revenue = purchase_sessions['revenue_usd'].sum()
first_visit_rev = purchase_sessions[purchase_sessions['purchase_visit_seq'] == 1]['revenue_usd'].sum()
repeat_visit_rev = purchase_sessions[purchase_sessions['purchase_visit_seq'] > 1]['revenue_usd'].sum()
repeat_rev_pct = 100 * repeat_visit_rev / total_revenue

print(f" • Total revenue in data: ${total_revenue:,.2f}")
print(f" • 1st purchase visits revenue: ${first_visit_rev:,.2f} ({100*first_visit_rev/total_revenue:.1f}%)")
print(f" • 2nd+ purchase visits revenue: ${repeat_visit_rev:,.2f} ({repeat_rev_pct:.1f}%)")
print(f" • Revenue Goal: Lift repeat revenue share from {repeat_rev_pct:.1f}% to 15.0%")

# 3. INTER-PURCHASE TIMING & THE 8-DAY CLIFF
print("\n[3] Computing Inter-Purchase Timing (1st -> 2nd Buy Gap)...")
first_two_orders = purchase_sessions[purchase_sessions['purchase_visit_seq'].isin([1, 2])]
piv = first_two_orders.pivot(index='user_id', columns='purchase_visit_seq', values='date').dropna()
piv[1] = pd.to_datetime(piv[1])
piv[2] = pd.to_datetime(piv[2])
piv['gap_days'] = (piv[2] - piv[1]).dt.days

median_gap = piv['gap_days'].median()
mean_gap = piv['gap_days'].mean()
p25_gap = piv['gap_days'].quantile(0.25)
p75_gap = piv['gap_days'].quantile(0.75)

print(f" • Median gap: {median_gap:.1f} days")
print(f" • 25th - 75th percentile range: {p25_gap:.0f} to {p75_gap:.0f} days")
print(f" • Mean gap: {mean_gap:.1f} days")
print(f" • Actionable window: Trigger engagement between Day 3 and Day 7!")

# 4. NEW VS RETURNING CONVERSION & GUARDRAILS
print("\n[4] Conversion Rates & Guardrail Metrics...")
conv_table = sessions.groupby('visitor_type').agg(
    total_visits=('session_key', 'count'),
    purchase_visits=('purchased', 'sum'),
    revenue=('revenue_usd', 'sum')
)
conv_table['conversion_rate_pct'] = (100 * conv_table['purchase_visits'] / conv_table['total_visits']).round(2)
conv_table['revenue_share_pct'] = (100 * conv_table['revenue'] / total_revenue).round(2)
print(conv_table)

total_orders = sessions['orders'].sum()
overall_aov = total_revenue / total_orders
print(f"\n • Overall AOV Guardrail: ${overall_aov:.2f} (Floor: $68.60)")

customers['first_order_dt'] = pd.to_datetime(customers['first_order'])
monthly_new_buyers = customers.groupby(customers['first_order_dt'].dt.to_period('M')).size()
avg_new_buyers_month = monthly_new_buyers.mean()
print(f" • New Buyers/Month Guardrail: {avg_new_buyers_month:.0f} / month (Floor: 1,470/mo)")

# 5. RFM SEGMENTATION FOR REPEAT PURCHASE VISITS
print("\n[5] Building Targeted RFM Segments...")
rfm = customers.copy()
rfm['R_score'] = pd.qcut(rfm['recency_days'].rank(method='first'), q=3, labels=[3, 2, 1]).astype(int)

# Frequency Score based on purchase_visits
def score_pv(pv):
    if pv >= 2:
        return 3 # Repeat visit buyer
    elif pv == 1:
        return 1 # Single visit buyer
    return 1

rfm['F_score'] = rfm['purchase_visits'].apply(score_pv)
rfm['M_score'] = pd.qcut(rfm['revenue_usd'].rank(method='first'), q=3, labels=[1, 2, 3]).astype(int)

def assign_segment(row):
    if row['purchase_visits'] >= 2:
        return "Loyal Repeat Buyer (2+ Visits)"
    elif row['R_score'] == 3 and row['M_score'] == 3:
        return "High-Value Recent 1st Buyer (Prime Target for Day 5-7 Nudge)"
    elif row['R_score'] == 3:
        return "Recent 1st Buyer (Active Window)"
    elif row['R_score'] == 1:
        return "Lapsed 1st Buyer (Hibernating)"
    else:
        return "Mid-Recency 1st Buyer"

rfm['segment'] = rfm.apply(assign_segment, axis=1)

summary_rfm = rfm.groupby('segment').agg(
    buyers=('user_id', 'count'),
    avg_recency=('recency_days', 'mean'),
    avg_purchase_visits=('purchase_visits', 'mean'),
    avg_spend=('revenue_usd', 'mean'),
    total_spend=('revenue_usd', 'sum')
).round(2).reset_index()

summary_rfm['pct_buyers'] = (100 * summary_rfm['buyers'] / len(rfm)).round(2)
summary_rfm['pct_revenue'] = (100 * summary_rfm['total_spend'] / rfm['revenue_usd'].sum()).round(2)
print(summary_rfm.sort_values(by='total_spend', ascending=False).to_string(index=False))

# 6. GENERATE VISUAL DASHBOARD
print("\n[6] Generating Executive Dashboard Charts (dashboard_visuals.png)...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Google Merchandise Store: Retention & Repeat-Buyer Dashboard", fontsize=16, fontweight='bold', y=0.98)

# Chart 1: Inter-Purchase Gap Distribution
ax1 = axes[0, 0]
gap_data = piv['gap_days'][piv['gap_days'] <= 40]
ax1.hist(gap_data, bins=20, color='#1a73e8', edgecolor='black', alpha=0.7)
ax1.axvline(median_gap, color='red', linestyle='--', linewidth=2, label=f'Median: {median_gap:.0f} Days')
ax1.axvspan(3, 7, color='orange', alpha=0.25, label='Target Nudge Window (Days 3-7)')
ax1.set_title("1. Gap Between 1st and 2nd Purchase Visit (Days)", fontweight='bold')
ax1.set_xlabel("Days Between 1st and 2nd Order")
ax1.set_ylabel("Repeat Buyers")
ax1.legend(loc='upper right')
ax1.grid(axis='y', linestyle=':', alpha=0.7)

# Chart 2: Conversion Rate: New vs Returning
ax2 = axes[0, 1]
categories = ['New Visits', 'Returning Visits']
conv_rates = [conv_table.loc['new', 'conversion_rate_pct'], conv_table.loc['returning', 'conversion_rate_pct']]
colors = ['#8ab4f8', '#188038']
bars = ax2.bar(categories, conv_rates, color=colors, width=0.5, edgecolor='black')
ax2.set_title("2. Conversion Rate: New vs Returning Visits", fontweight='bold')
ax2.set_ylabel("Conversion Rate (%)")
ax2.set_ylim(0, 4.0)
for bar in bars:
    yval = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2.0, yval + 0.1, f"{yval:.2f}%\n(4.6x Lift)", ha='center', va='bottom', fontweight='bold')
ax2.grid(axis='y', linestyle=':', alpha=0.7)

# Chart 3: Repeat Revenue Share Progress Toward 15% Goal
ax3 = axes[1, 0]
shares = [repeat_rev_pct, 15.0]
labels = [f"Current Baseline\n({repeat_rev_pct:.1f}% / ${repeat_visit_rev:,.0f})", "12-Month Target\n(15.0% / ~$54k)"]
bar_colors = ['#f2994a', '#27ae60']
bars3 = ax3.bar(labels, shares, color=bar_colors, width=0.5, edgecolor='black')
ax3.set_title("3. Repeat-Buyer Revenue Share: Baseline vs 12-Mo Target", fontweight='bold')
ax3.set_ylabel("Share of Total Revenue (%)")
ax3.set_ylim(0, 20.0)
for bar in bars3:
    yval = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2.0, yval + 0.5, f"{yval:.1f}%", ha='center', va='bottom', fontweight='bold')
ax3.grid(axis='y', linestyle=':', alpha=0.7)

# Chart 4: Segment Revenue Contribution
ax4 = axes[1, 1]
seg_sorted = summary_rfm.sort_values(by='total_spend', ascending=True)
ax4.barh(seg_sorted['segment'], seg_sorted['total_spend'], color='#4285f4', edgecolor='black')
ax4.set_title("4. Total Revenue Contribution by Customer Segment", fontweight='bold')
ax4.set_xlabel("Total Revenue (USD)")
for idx, val in enumerate(seg_sorted['total_spend']):
    ax4.text(val + 1000, idx, f"${val:,.0f} ({seg_sorted.iloc[idx]['pct_revenue']:.1f}%)", va='center', fontweight='bold', fontsize=9)
ax4.grid(axis='x', linestyle=':', alpha=0.7)

plt.tight_layout()
output_chart = "retention_dashboard_visuals.png"
plt.savefig(output_chart, dpi=200)
print(f" • Dashboard charts saved to: {output_chart}")

# 7. GA4 TWO BOUNCE RATES & BREAK-EVEN CALCULATIONS (SESSIONS 1-7 HANDBOOK)
print("\n" + "=" * 70)
print("[7] MARKETING ANALYTICS HANDBOOK: SESSIONS 1-7 FRAMEWORKS")
print("=" * 70)

# Session 6 vs 7 Bounce Rates
classic_bounce_all = (sessions['page_views'] <= 1).mean() * 100
ga4_bounce_all = (1 - sessions['engaged']).mean() * 100
classic_bounce_new = (sessions[sessions['visitor_type'] == 'new']['page_views'] <= 1).mean() * 100
ga4_bounce_new = (1 - sessions[sessions['visitor_type'] == 'new']['engaged']).mean() * 100
classic_bounce_ret = (sessions[sessions['visitor_type'] == 'returning']['page_views'] <= 1).mean() * 100
ga4_bounce_ret = (1 - sessions[sessions['visitor_type'] == 'returning']['engaged']).mean() * 100

print(f" • Session 6 Classic UA Bounce Rate (Page Views <= 1): {classic_bounce_all:.2f}% (New: {classic_bounce_new:.2f}%, Ret: {classic_bounce_ret:.2f}%)")
print(f" • Session 7 GA4 Bounce Rate (100% - Engagement Rate): {ga4_bounce_all:.2f}% (New: {ga4_bounce_new:.2f}%, Ret: {ga4_bounce_ret:.2f}%)")
print(f" • Measurement Gap: {classic_bounce_all - ga4_bounce_all:+.2f}% pts (UA penalized single-page engaged visits; GA4 measures true >10s engagement)")

# Session 3 Break-Even Targeting
be_touch_cost = 0.25 # Automated email/push
be_gross_margin_pct = 0.50
be_margin_val = overall_aov * be_gross_margin_pct
be_response_rate = (be_touch_cost / be_margin_val) * 100
print(f"\n • Session 3 Break-Even Response Rate Formula: Cost (C) / Margin Value (V)")
print(f"   - Touch Cost (C): ${be_touch_cost:.2f}")
print(f"   - Order Margin Value (V = ${overall_aov:.2f} * {be_gross_margin_pct:.0%}): ${be_margin_val:.2f}")
print(f"   - Break-Even Response Rate: {be_response_rate:.2f}% (Any audience segment with p >= {be_response_rate:.2f}% is ROI-positive)")

print("=" * 70)
print("EXECUTION COMPLETE.")
print("=" * 70)
