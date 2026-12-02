# 12-Month Phased Implementation Roadmap
**Google Merchandise Store — Repeat Buyer Retention Strategy**
*Author: Analytics Team · Dataset: GA4 Obfuscated Sample (Nov 2020 – Jan 2021)*

---

## 🎯 Executive Targets

| Metric Dimension | Baseline (Observed 3-Mo) | 12-Month Target | Strategic Role |
| :--- | :---: | :---: | :--- |
| **Share of Repeat Revenue** | **8.88% ($32,154 / qtr)** | **15.00% ($58,237 / qtr)** | Core project goal; unlocks sustainable margin expansion |
| **North Star: Repeat Buyers/Mo** | **121 buyers / mo** (362 / 3) | **219 buyers / mo** | Volume needed for 15% share (+98 buyers/mo, +81%), assuming constant revenue per repeat buyer |
| **Guardrail 1: Average Order Value** | **$68.60** | **$\ge \$68.60$** | Protects against margin-diluting discount reliance |
| **Guardrail 2: New Customers Acquired** | **1,470 buyers / mo** | **$\ge 1,470$ buyers / mo** | Ensures retention focus does not cannibalize acquisition |
| **One-Time Buyer Drop-off Rate** | **91.8% (4,057 buyers)** | **$\le 85.0\%$** | Primary retention bottleneck to eliminate |
| **Repeat Customer Lifetime Spend** | **$187.83** | **$\ge \$190.00$** | 2.6x higher than one-time buyer average ($72.51) |

---

## 📅 12-Month Phased Roadmap Schedule

### Q1: Months 1–3 — Foundations & Automation
* **Primary Focus**: Technical integration and high-yield automated nurture sequences.
* **Key Milestones & Deliverables**:
  1. Connect CRM platform (Klaviyo / Braze) to GA4 BigQuery pipeline and storefront backend.
  2. Deploy automated **Day 0–14 Post-Purchase Lifecycle flow**:
     * *Day 0 (Immediate)*: Order confirmation + 1-click password creation (50 loyalty points).
     * *Day 3*: delivery check-in (no discount). *Day 5–7*: "How does it fit?" + cross-sell with 10% coupon valid 7 days — only for buyers who have not repurchased (41% of repeaters return by Day 5 without any incentive).
     * *Day 12–14 (Last Chance)*: Expiration countdown before buyer exits the 14-day window.
  3. Re-baseline on 12 months of GA4 data and run the flow against a randomised holdout (the Nov–Jan baseline is peak-season and right-censored).
  4. Target **181 in-window high-value one-timers** ($123.90 avg spend) with an automated premium cross-sell flow.
* **Primary KPI**: Repeat email open rate > 38%, click-to-order rate > 4.5%.
* **Ownership**: CRM Specialist / Marketing Analyst.

---

### Q2: Months 4–6 — Mobile & Gateway Merchandising
* **Primary Focus**: Friction removal and checkout attachment.
* **Key Milestones & Deliverables**:
  1. **Integrate Google Pay & Apple Pay 1-tap checkout** on mobile to eliminate the 31.3% repeat gap between mobile (6.94%) and desktop (9.11%).
  2. Launch post-checkout cross-sell on `/ordercompleted.html` promoting high-converting Google Apparel (Zip Hoodie, Crewneck Navy).
  3. Deploy **"Add-on Bundles"** on `/basket.html` (e.g. add branded drinkware or tech stickers for +$15). **Mandatory**: repeat orders currently average $63.05, so without bundles the plan lowers blended AOV to $68.20, below the $68.60 guardrail.
  4. Conduct A/B test on lifecycle incentive timing (Day 5 send vs. Day 7 send).
* **Primary KPI**: Mobile repeat rate lifts from 6.9% &rarr; 8.2%.
* **Ownership**: UX Lead / Frontend Engineer.

---

### Q3: Months 7–9 — Channel Reallocation & Win-Back
* **Primary Focus**: Marketing efficiency and dormant buyer reactivation.
* **Key Milestones & Deliverables**:
  1. **Validate paid search before changing it**: CPC buyers repeat at 6.1% (9 of 147; 95% CI 3.3–11.2%; not significantly different from other channels, p=0.35). $64.37 is average buyer revenue, not ad spend. Pull Google Ads keyword and cost data, then prune only where repeat value is proven.
  2. Launch dedicated re-engagement flow for **2,000 Dormant One-Timers** ($71.32 avg spend, $142,636 historical revenue) featuring a minimum-spend voucher (win-back is the only approved exception to the 10% discount cap) with a 10% holdout.
  3. Introduce **VIP Champions Rewards Tier** for the 112 Champions (repeat buyers with $200+ spend, $377.50 avg) with early access to seasonal apparel drops.
* **Primary KPI**: Dormant win-back rate > 5.0%.
* **Ownership**: PPC Lead / Growth Marketer.

---

### Q4: Months 10–12 — Scaling & Target Realization
* **Primary Focus**: Full-scale optimization, guardrail audits, and target realization.
* **Key Milestones & Deliverables**:
  1. Full-scale cross-channel optimization combining Email + On-Site Dynamic Banners + Google Pay 1-tap.
  2. Comprehensive **Guardrail Compliance Review**: Audit AOV against the $68.60 threshold and check new acquisition run-rates.
  3. Final financial audit against the **15.0% Repeat Revenue Target**.
* **Primary KPI**: Repeat revenue share hits **15.0%** ($58,237 / quarter).
* **Ownership**: Head of E-Commerce / Capstone Sponsor.

---

## 💰 Financial Projections & ROI Model

Corrected method: required repeat revenue R* solves R* / (first-purchase revenue + R*) = 15% with first-purchase revenue held at $330,011, so R* = **$58,237 / qtr**. (The earlier "15% of the current total" shortcut ignored that extra repeat revenue also enlarges the denominator.) Order value uses the **observed $63.05** repeat AOV, not an assumed $80.

| Financial Dimension | Quarterly (run-rate) | Annual — exit run-rate (×4) | Annual — Year 1 (ramped) | Methodology |
| :--- | :---: | :---: | :---: | :--- |
| **Baseline Repeat Revenue (8.88%)** | $32,154 | $128,616 | — | Observed Nov–Jan |
| **Required Repeat Revenue (15.00%)** | $58,237 | $232,949 | — | 0.15 / 0.85 × $330,011 |
| **Incremental Revenue** | **+$26,083** (+81%) | **+$104,333** | **+$57,383** | Ramp 10/40/70/100% = 2.2 quarter-equivalents |
| **Incremental Repeat Orders** | +414 | +1,655 | +910 | At $63.05 per repeat order |
| **Gross Profit (50% assumed margin)** | +$13,042 | +$52,166 | +$28,692 | No margin data in the data pack |
| **Tooling & Creative** | — | −$3,100 | −$3,100 | CRM $175/mo × 12 + $1,000 setup (labour, Google Pay engineering not costed) |
| **Coupon Deadweight** | — | −$6,431 | −$3,537 | 10% coupon redeemed on 50% of already-repeating revenue |
| **Net Incremental Profit** | — | **+$42,636** | **+$22,055** | |
| **ROI (on tooling + deadweight)** | — | **447%** | **332%** | Upper bound: Nov–Jan is the peak quarter |

> Sensitivity (Year-1 net profit, 50% margin): 25% of target lift ≈ $0.5k (break-even) · 50% ≈ $7.7k · 75% ≈ $14.9k · 100% ≈ $22.1k. See dashboard tab 5.

---

## 🛡️ Risk Management & Guardrail Protocols

| Identified Risk | Potential Impact | Mitigation Guardrail & Protocol |
| :--- | :--- | :--- |
| **Excessive Discounting** | Erosion of gross margins and reduction in AOV | **AOV Guardrail**: Cap lifecycle incentives at 10% or free shipping over a $65+ threshold (win-back voucher is the only holdout-tested exception). Maintain AOV $\ge \$68.60$. |
| **Customer Email Fatigue** | High unsubscribe rates and spam complaints | **Frequency Capping**: Strictly limit automated touches to maximum 3 emails over 14 days; suppress instantly upon repurchase. |
| **AOV Dilution from Mix Shift** | Repeat orders average $63.05 (< $68.60); target volume at that value lowers blended AOV to $68.20 | Spend thresholds ≥ $70, add-on bundles; track repeat-order AOV separately (≥ $68.60 on incremental orders) |
| **Seasonal / Truncated Baseline** | Nov–Jan peak and unrepeated late buyers make 8.9% / 91.8% non-steady-state | Re-baseline on 12 months; randomised holdout to measure lift |
| **Acquisition Cannibalization** | Over-focus on retention reduces incoming pipeline | **Acquisition Guardrail**: Monitor weekly new customer acquisition to guarantee run-rate $\ge 1,470$ new buyers/month. |
