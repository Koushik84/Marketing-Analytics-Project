"""
Google Merchandise Store - Repeat Buyer Retention Analytics
Marketing Analytics Capstone - Session 5

Standalone pipeline: prints the audited baseline and exports the 4-panel dashboard PNG.
All numbers come from metrics.py (same source as the Streamlit app and verify.py).

    python src/repeat_buyer_analytics.py
"""
import os
import tempfile

import pandas as pd  # type: ignore

os.environ.setdefault("MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "mpl-cache"))
import matplotlib  # type: ignore

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # type: ignore

import metrics

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

print("=" * 70)
print("GOOGLE MERCHANDISE STORE: REPEAT BUYER RETENTION ENGINE")
print("=" * 70)

# 1. LOAD ------------------------------------------------------------------------
print("\n[1] Loading datasets...")
customers, sessions, products = metrics.load_prepared()
print(f" - {len(customers):,} customers | {len(sessions):,} sessions | {len(products):,} products")

b = metrics.baseline(customers, sessions)
fm = metrics.financial_model(b)

# 2. BASELINE --------------------------------------------------------------------
print("\n[2] Baseline (Nov 2020 - Jan 2021)...")
print(f" - One-time buyers : {b['n_single']:,} ({b['pct_single']:.1f}%) | avg spend ${b['ltv_single']:.2f}")
print(f" - Repeat buyers   : {b['n_repeat']:,} ({100 - b['pct_single']:.1f}%) | avg spend ${b['ltv_repeat']:.2f} "
      f"({b['ltv_repeat'] / b['ltv_single']:.1f}x)")
print(f" - Total revenue   : ${b['total_rev']:,.0f}  | repeat-visit revenue ${b['repeat_rev']:,.0f} ({b['repeat_share_pct']:.2f}%)")
print(f" - AOV             : ${b['aov']:.2f} overall | ${b['repeat_aov']:.2f} repeat orders | "
      f"${b['aov_ex_zero_rev']:.2f} excluding {b['zero_rev_purchase_visits']} zero-revenue purchase visits")

# 3. TIMING ----------------------------------------------------------------------
print("\n[3] Re-engagement timing (1st -> 2nd purchase visit)...")
print(f" - Median gap {b['gap_median']:.1f}d (IQR {b['gap_p25']:.0f}-{b['gap_p75']:.0f}d); "
      f"{b['gap_median_excl_same_day']:.1f}d excluding {b['gap_same_day']} same-day repeats")
print(f" - Within 7d: {100 * b['gap_le7'] / b['gap_n']:.1f}% | within 14d: {100 * b['gap_le14'] / b['gap_n']:.1f}% "
      f"({b['gap_le14']} of {b['gap_n']}) | after 30d: {100 * b['gap_gt30'] / b['gap_n']:.1f}%")
for d in (14, 30):
    r, n = metrics.mature_repeat_rate(sessions, d)
    print(f" - Maturity-adjusted {d}-day repeat rate: {100 * r:.1f}% (n={n:,} buyers with a full {d}-day window)")
print(metrics.cohort_repeat_rates(customers).round(2).to_string(index=False))

# 4. CONVERSION & GUARDRAILS -----------------------------------------------------
print("\n[4] Conversion & guardrails...")
print(f" - New visits      : {b['conv_new_pct']:.2f}% conv | ${b['rpv_new']:.2f}/visit | ${b['rev_new']:,.0f}")
print(f" - Returning visits: {b['conv_ret_pct']:.2f}% conv | ${b['rpv_ret']:.2f}/visit | ${b['rev_ret']:,.0f} "
      f"({b['ret_rev_share_pct']:.1f}% of revenue)")
print(f" - Lift: {b['conv_ret_pct'] / b['conv_new_pct']:.2f}x conversion, {b['rpv_ret'] / b['rpv_new']:.2f}x revenue/visit")
print(f" - Guardrail 1 AOV >= ${metrics.AOV_FLOOR}: ${b['aov']:.2f} | Guardrail 2 new buyers/mo >= {metrics.NEW_BUYER_FLOOR:,}: {b['new_buyers_per_mo']:,.0f}")

# 5. SEGMENTS --------------------------------------------------------------------
print("\n[5] Rule-based RFM segments...")
seg = metrics.segment_summary(customers)
print(seg.drop(columns="recommended_action").round(2).to_string(index=False))

# 6. TARGET & ROI ----------------------------------------------------------------
print("\n[6] Target maths (first-purchase revenue held constant)...")
print(f" - Repeat revenue needed for {100 * metrics.TARGET_REPEAT_SHARE:.0f}% share: ${fm['required_repeat_rev_q']:,.0f}/qtr "
      f"(+${fm['lift_needed_q']:,.0f}, +{fm['lift_needed_pct']:.0f}%)")
print(f" - Incremental orders/qtr at ${fm['repeat_aov']:.2f}: {fm['inc_orders_q']:,.0f} | North Star: {b['repeat_buyers_per_mo']:.0f} -> {fm['target_repeat_buyers_per_mo']:.0f} repeat buyers/mo")
print(f" - Blended AOV after programme: ${fm['blended_aov_after']:.2f}  "
      f"{'<-- BREACHES the $68.60 floor' if fm['blended_aov_after'] < metrics.AOV_FLOOR else '(ok)'}")
for label, k in (("Exit run-rate", "exit_run_rate"), ("Year-1 ramped", "year1_ramped")):
    x = fm[k]
    print(f" - {label:<14}: revenue ${x['revenue']:,.0f} | net profit ${x['net_profit']:,.0f} | ROI {x['roi_pct']:.0f}%")

# 7. CHARTS ----------------------------------------------------------------------
print("\n[7] Generating executive dashboard charts...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Google Merchandise Store: Retention & Repeat-Buyer Dashboard", fontsize=16, fontweight="bold", y=0.98)

ax1 = axes[0, 0]
gaps = customers["gap_days"].dropna()
ax1.hist(gaps[gaps <= 40], bins=range(0, 42), color="#1a73e8", edgecolor="white", alpha=0.85)
ax1.axvline(b["gap_median"], color="red", linestyle="--", linewidth=2, label=f"Median: {b['gap_median']:.0f} days")
ax1.axvspan(5, 14, color="orange", alpha=0.2, label="Coupon window (Day 5-14)")
ax1.set_title("1. Days Between 1st and 2nd Purchase Visit (front-loaded, no cliff)", fontweight="bold")
ax1.set_xlabel("Days")
ax1.set_ylabel("Repeat buyers")
ax1.legend(loc="upper right")
ax1.grid(axis="y", linestyle=":", alpha=0.7)

ax2 = axes[0, 1]
vals = [b["conv_new_pct"], b["conv_ret_pct"]]
bars = ax2.bar(["New Visits", "Returning Visits"], vals, color=["#8ab4f8", "#188038"], width=0.5, edgecolor="black")
ax2.set_title("2. Conversion Rate: New vs Returning Visits", fontweight="bold")
ax2.set_ylabel("Conversion rate (%)")
ax2.set_ylim(0, 4.0)
for bar, v in zip(bars, vals):
    label = f"{v:.2f}%" + (f"\n({b['conv_ret_pct'] / b['conv_new_pct']:.2f}x)" if v == vals[1] else "")
    ax2.text(bar.get_x() + bar.get_width() / 2, v + 0.1, label, ha="center", va="bottom", fontweight="bold")
ax2.grid(axis="y", linestyle=":", alpha=0.7)

ax3 = axes[1, 0]
tgt = 100 * metrics.TARGET_REPEAT_SHARE
bars3 = ax3.bar([f"Baseline\n(${b['repeat_rev']:,.0f}/qtr)", f"12-mo target\n(${fm['required_repeat_rev_q']:,.0f}/qtr)"],
                [b["repeat_share_pct"], tgt], color=["#f2994a", "#27ae60"], width=0.5, edgecolor="black")
ax3.set_title("3. Repeat-Buyer Revenue Share: Baseline vs Target", fontweight="bold")
ax3.set_ylabel("Share of revenue (%)")
ax3.set_ylim(0, 20)
for bar in bars3:
    ax3.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4, f"{bar.get_height():.1f}%", ha="center", fontweight="bold")
ax3.grid(axis="y", linestyle=":", alpha=0.7)

ax4 = axes[1, 1]
seg_s = seg.sort_values("total_revenue")
ax4.barh(seg_s["segment"], seg_s["total_revenue"], color="#4285f4", edgecolor="black")
ax4.set_title("4. Revenue by Customer Segment", fontweight="bold")
ax4.set_xlabel("Total revenue (USD)")
ax4.set_xlim(0, seg_s["total_revenue"].max() * 1.35)
for i, (v, pct) in enumerate(zip(seg_s["total_revenue"], seg_s["pct_revenue"])):
    ax4.text(v + 1500, i, f"${v:,.0f} ({pct:.1f}%)", va="center", fontweight="bold", fontsize=9)
ax4.grid(axis="x", linestyle=":", alpha=0.7)

plt.tight_layout()
metrics.OUTPUT_DIR.mkdir(exist_ok=True)
out = os.path.join(metrics.OUTPUT_DIR, "retention_dashboard_visuals.png")
plt.savefig(out, dpi=200)
print(f" - Saved: {out}")
print("=" * 70)
print("EXECUTION COMPLETE.")
print("=" * 70)
