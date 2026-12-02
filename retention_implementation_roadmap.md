# 12-Month Phased Implementation Roadmap
**Google Merchandise Store — Repeat Buyer Retention Strategy**
*Author: Analytics Team · Dataset: GA4 Obfuscated Sample (Nov 2020 – Jan 2021)*

---

## 🎯 Executive Targets

| Metric Dimension | Baseline (Observed 3-Mo) | 12-Month Target | Strategic Role |
| :--- | :---: | :---: | :--- |
| **Share of Repeat Revenue** | **8.88% ($32,154)** | **15.00% ($54,325)** | Core project goal; unlocks sustainable margin expansion |
| **North Star: Repeat Buyers/Mo** | **120 buyers / mo** | **212 buyers / mo** | Volume target (+92 buyers/mo, +77%) needed for 15% share |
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
     * *Day 5–7 (Peak Window)*: Automated "How does it fit?" + AI product cross-sell with 10% coupon valid 7 days.
     * *Day 12–14 (Last Chance)*: Expiration countdown before buyer exits the 14-day window.
  3. Target **365 Recent High-Spenders** ($108.22 avg spend) with automated premium cross-sell flow.
* **Primary KPI**: Repeat email open rate > 38%, click-to-order rate > 4.5%.
* **Ownership**: CRM Specialist / Marketing Analyst.

---

### Q2: Months 4–6 — Mobile & Gateway Merchandising
* **Primary Focus**: Friction removal and checkout attachment.
* **Key Milestones & Deliverables**:
  1. **Integrate Google Pay & Apple Pay 1-tap checkout** on mobile to eliminate the 31.3% repeat gap between mobile (6.94%) and desktop (9.11%).
  2. Launch post-checkout cross-sell on `/ordercompleted.html` promoting high-converting Google Apparel (Zip Hoodie, Crewneck Navy).
  3. Deploy **"Add-on Bundles"** on `/basket.html` (e.g. add branded drinkware or tech stickers for +$15) to preserve AOV $\ge \$68.60$.
  4. Conduct A/B test on lifecycle incentive timing (Day 5 send vs. Day 7 send).
* **Primary KPI**: Mobile repeat rate lifts from 6.9% &rarr; 8.2%.
* **Ownership**: UX Lead / Frontend Engineer.

---

### Q3: Months 7–9 — Channel Reallocation & Win-Back
* **Primary Focus**: Marketing efficiency and dormant buyer reactivation.
* **Key Milestones & Deliverables**:
  1. **Audit Google Ads CPC campaigns**: Prune low-retention, generic transaction keywords (currently delivering low 6.12% repeat rate and $64.37 spend). Shift budget toward branded apparel queries.
  2. Launch dedicated re-engagement flow for **1,925 Dormant One-Timers** ($69.60 avg spend, $133,980 historical revenue) featuring a $15 off $75 threshold voucher.
  3. Introduce **VIP Champions Rewards Tier** for the 448 Champions ($203.57 avg spend) with early access to seasonal apparel drops.
* **Primary KPI**: Dormant win-back rate > 5.0%.
* **Ownership**: PPC Lead / Growth Marketer.

---

### Q4: Months 10–12 — Scaling & Target Realization
* **Primary Focus**: Full-scale optimization, guardrail audits, and target realization.
* **Key Milestones & Deliverables**:
  1. Full-scale cross-channel optimization combining Email + On-Site Dynamic Banners + Google Pay 1-tap.
  2. Comprehensive **Guardrail Compliance Review**: Audit AOV against the $68.60 threshold and check new acquisition run-rates.
  3. Final financial audit against the **15.0% Repeat Revenue Target**.
* **Primary KPI**: Repeat revenue share hits **15.0%** ($54,325 / quarter).
* **Ownership**: Head of E-Commerce / Capstone Sponsor.

---

## 💰 Financial Projections & ROI Model

| Financial Dimension | Quarterly Figure | Annualized Figure | Methodology / Underlying Math |
| :--- | :---: | :---: | :--- |
| **Baseline Repeat Revenue (8.88%)** | $32,154 | $128,616 | Current observed 3-month baseline |
| **Target Repeat Revenue (15.00%)** | $54,325 | $217,300 | 15.0% of $362,165 quarterly revenue base |
| **Incremental Revenue Required** | **+$22,171** | **+$88,684** | $54,325 − $32,154 |
| **Required Incremental Repeat Orders** | **+277 orders** | **+1,108 orders** | At average repeat order value of ~$80.00 |
| **Incremental Gross Profit (50% Margin)**| **+$11,085** | **+$44,342** | Assuming 50% gross e-commerce product margin |
| **Estimated Tooling & Creative Costs** | **-$775** | **-$3,100** | CRM platform tier ($175/mo) + creative setup ($1,000) |
| **Net Incremental Profit (EBITDA)** | **+$10,310** | **+$41,242** | Net profit gain after all operating expenses |
| **Projected Campaign ROI** | **1,330%** | **1,330%** | ($41,242 net profit / $3,100 total cost) × 100 |

---

## 🛡️ Risk Management & Guardrail Protocols

| Identified Risk | Potential Impact | Mitigation Guardrail & Protocol |
| :--- | :--- | :--- |
| **Excessive Discounting** | Erosion of gross margins and reduction in AOV | **AOV Guardrail**: Cap email incentives at 10% or free shipping over $65 threshold. Maintain AOV $\ge \$68.60$. |
| **Customer Email Fatigue** | High unsubscribe rates and spam complaints | **Frequency Capping**: Strictly limit automated touches to maximum 3 emails over 14 days; suppress instantly upon repurchase. |
| **Acquisition Cannibalization** | Over-focus on retention reduces incoming pipeline | **Acquisition Guardrail**: Monitor weekly new customer acquisition to guarantee run-rate $\ge 1,470$ new buyers/month. |
