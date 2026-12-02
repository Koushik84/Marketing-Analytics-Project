# System & Analytics Architecture: Repeat Buyer Retention Engine
**Google Merchandise Store — Marketing Analytics Capstone**
*Author: Analytics Team · Dataset: GA4 Obfuscated Sample (Nov 1, 2020 – Jan 31, 2021)*

---

## 1. Executive Summary & Core Targets

* **Repeat Revenue Share**: **8.88% ($32,154) &rarr; 15.00% ($54,325)** (+69% relative lift).
* **North Star Metric**: **Repeat Buyers / Month** (buyers making a purchase visit for 2nd or later).
  * **Baseline**: 120 repeat buyers / month (362 buyers across Nov 2020 – Jan 2021).
  * **12-Month Target**: **212 repeat buyers / month** (+92 buyers/mo, +77% lift).
* **Guardrail 1**: Average Order Value (AOV) must remain **$\ge \$68.60$**.
* **Guardrail 2**: New customers acquired must remain **$\ge 1,470 / \text{month}$**.
* **One-Time Buyer Drop-Off Rate**: **91.8% (4,057 of 4,419 buyers) &rarr; $\le 85.0\%$**.
* **Repeat Customer Average Spend**: **$187.83 &rarr; $\ge \$190.00$** (2.6x higher than one-time buyer spend of $72.51).
* **Key Behavioral Anchor**: Median inter-purchase interval between 1st and 2nd purchase is **8.0 days**. Over 59.4% (215 of 362) of repeat orders occur within 14 days.

---

## 2. End-to-End Pipeline Architecture

```mermaid
flowchart TD
    subgraph S1["1. Data Ingestion & Sanitization Layer"]
        F1["sessions.csv (360,129 visits)"] --> C1["Clean & Standardize<br/>• Map &lt;Other&gt;/(data deleted) &rarr; 'unknown'<br/>• Exclude 26k visits with 0 page views<br/>• Enforce user_id as string"]
        F2["customers.csv (4,419 buyers)"] --> C1
        F3["products.csv & pages.csv"] --> C1
    end

    subgraph S2["2. Entity Resolution & Metric Segmentation"]
        C1 --> M1["Buyer Separation (Purchase-Visit Definition)<br/>• 1-Visit Buyers: 4,057 (91.8% | $72.51 avg spend)<br/>• Repeat-Visit Buyers: 362 (8.2% | $187.83 avg spend)"]
        M1 --> M2["Baseline Revenue Allocation<br/>• Total Revenue: $362,165<br/>• 2nd+ Visit Revenue: $32,154 (8.88%)<br/>• Target 12-mo Revenue Share: 15.00% ($54,325)"]
    end

    subgraph S3["3. Analytics & Behavioral Engine"]
        M1 --> A1["Timing Engine (8-Day Cadence)<br/>• Median gap 1st &rarr; 2nd buy = 8.0 days<br/>• 14-Day Cumulative: 59.4% (215/362 repeaters)"]
        M1 --> A2["Conversion Engine<br/>• New Visit Conv: 0.68% ($123,078 rev | $0.47/visit)<br/>• Returning Visit Conv: 3.10% ($239,087 rev | $2.43/visit | 4.55x lift)"]
        F3 --> A3["Merchandise Affinity Matrix<br/>• Top 5 Revenue SKUs: Google Apparel (Hoodies, Fleece)<br/>• Gateway items vs. Re-order accessories"]
    end

    subgraph S4["4. Targeted Intervention & Activation Engine"]
        A1 & A3 --> T1["Pillar 1: Automated 14-Day Post-Purchase Flow<br/>Day 0 (Immediate) &rarr; Day 5-7 (Peak Window) &rarr; Day 12-14 (Last Chance)"]
        A3 --> T2["Pillar 2: Gateway Bundling & Merchandising<br/>Add-on bundles on /basket.html (+ $15) to protect $68.60 AOV"]
        A2 --> T3["Pillar 3: Mobile 1-Tap & Digital Wallets<br/>Close 31.3% mobile repeat gap via Google Pay / Apple Pay"]
        A1 & A2 --> T4["Pillar 4: Rebalance Paid Search CPC<br/>Prune low-retention keywords (6.12% repeat rate); shift to brand/apparel"]
    end

    subgraph S5["5. Dashboard & Guardrail Monitoring"]
        T1 & T2 & T3 & T4 -.-> K1["North Star Metric Tile<br/><b>Repeat Buyers: 120/mo &rarr; 212/mo (+77%)</b><br/>(Lift repeat revenue 8.88% &rarr; 15.00%)"]
        T1 & T2 & T3 & T4 -.-> G1["Guardrail 1 Gauge<br/><b>AOV &ge; $68.60</b><br/>(Cap discounts at 10% or $65 threshold)"]
        T1 & T2 & T3 & T4 -.-> G2["Guardrail 2 Gauge<br/><b>New Buyers &ge; 1,470/mo</b><br/>(Protect acquisition pipeline)"]
    end
```

---

## 3. Financial Projections & ROI Model

| Financial Dimension | Quarterly Figure | Annualized Figure | Methodology / Underlying Math |
| :--- | :---: | :---: | :--- |
| **Baseline Repeat Revenue (8.88%)** | **$32,154** | **$128,616** | Current observed 3-month baseline |
| **Target Repeat Revenue (15.00%)** | **$54,325** | **$217,300** | 15.0% of $362,165 quarterly revenue base |
| **Incremental Revenue Required** | **+$22,171** | **+$88,684** | $54,325 − $32,154 |
| **Required Incremental Repeat Orders** | **+277 orders** | **+1,108 orders** | At average repeat order value of ~$80.00 |
| **Incremental Gross Profit (50% Margin)**| **+$11,085** | **+$44,342** | Assuming 50% gross e-commerce product margin |
| **Estimated Tooling & Creative Costs** | **-$775** | **-$3,100** | CRM platform tier ($175/mo) + creative setup ($1,000) |
| **Net Incremental Profit (EBITDA)** | **+$10,310** | **+$41,242** | Net profit gain after all operating expenses |
| **Projected Campaign ROI** | **1,330%** | **1,330%** | ($41,242 net profit / $3,100 total cost) × 100 |

---

## 4. 12-Month Phased Implementation Roadmap

| Quarter / Phase | Key Milestones & Deliverables | Primary KPI | Ownership |
| :--- | :--- | :--- | :--- |
| **Q1: Months 1–3**<br/>*Foundations & Automation* | • Connect CRM platform to GA4 & backend.<br/>• Deploy automated Day 0–14 email nurture flow.<br/>• Target 365 Recent High-Spenders with dynamic cross-sell. | Repeat email open rate > 38%,<br/>click-to-order > 4.5% | CRM Specialist / Analyst |
| **Q2: Months 4–6**<br/>*Mobile & Gateway Merchandising* | • Integrate Google Pay 1-tap checkout on mobile.<br/>• Launch post-checkout cross-sell on `/ordercompleted.html`.<br/>• A/B test email incentive timing (Day 5 vs. Day 7 send). | Mobile repeat rate lifts from<br/>6.9% &rarr; 8.2% | UX Lead / Frontend Eng |
| **Q3: Months 7–9**<br/>*Channel Reallocation & Win-Back* | • Prune low-retention CPC keywords; shift to apparel/brand.<br/>• Launch reactivation sequence for 1,925 Dormant One-Timers.<br/>• Introduce VIP rewards tier for Champions ($200+ spenders). | Dormant win-back rate > 5.0% | PPC Lead / Growth Marketer |
| **Q4: Months 10–12**<br/>*Scaling & Target Realization* | • Full-scale optimization of all automated flows.<br/>• Review guardrail compliance (AOV maintained $\ge \$68.60$).<br/>• Final audit against 15.0% repeat revenue target. | Repeat revenue share hits **15.0%** | Head of E-Commerce / Sponsor |

---

## 5. Risk Management & Guardrail Protocols

* **Excessive Discounting**: Erosion of gross margins and reduction in AOV.
  * *Mitigation*: Cap email incentives at 10% or free shipping over $65 threshold. Maintain AOV $\ge \$68.60$.
* **Customer Email Fatigue**: High unsubscribe rates and spam complaints.
  * *Mitigation*: Strictly limit automated touches to maximum 3 emails over 14 days; suppress instantly upon repurchase.
* **Acquisition Cannibalization**: Over-focus on retention reduces incoming pipeline.
  * *Mitigation*: Monitor weekly new customer acquisition to guarantee run-rate $\ge 1,470$ new buyers/month.

---

## 6. Advanced Web Telemetry, Break-Even Economics & Anomaly Detection

### 6.1 The Two Bounce Rates: Classic UA vs GA4
| Metric | Classic UA Bounce Rate | GA4 Bounce Rate |
| :--- | :--- | :--- |
| **Formula** | $\text{Single-Page Sessions} \div \text{Total Sessions}$ | $100\% - \text{Engagement Rate}$ |
| **Engaged Criteria** | Ignored dwell time; required 2+ pages to avoid bounce. | Session $>10\text{s}$, $2+$ page views, or conversion event. |
| **Store Baseline** | **42.34%** across 360,129 sessions. | **11.12%** across 360,129 sessions. |
| **New vs Returning** | New: 39.37% \| Returning: 50.20% | New: 0.06% \| Returning: 40.33% |
| **Strategic Role** | Diagnostic for top-of-funnel landing page navigation friction. | Diagnostic for true visitor engagement, attention, and intent. |

### 6.2 Break-Even Targeting Economics & Subsidy Avoidance
1. **Break-Even Response Rate ($BE$):**
   $$BE = \frac{\text{Cost per touch } (C)}{\text{Margin per conversion } (V)}$$
   - With AOV Floor = $68.60 and Gross Margin = 50%, $V = \$34.30$.
   - Automated email touch ($C = \$0.25$): $BE = \frac{\$0.25}{\$34.30} = 0.73\%$.
   - Segment Targeting Rule: Outbound outreach is deployed strictly to customer deciles where predicted response $p \ge BE$.
2. **Subsidy Avoidance Equation:**
   $$\text{Net Incremental Profit} = (\text{Incremental Buyers} \times V) - (\text{Bought Anyway} \times \text{Discount})$$
   - Enforcing a **$75.00+ cart threshold** prevents subsidizing the 120 baseline repeat buyers by requiring basket expansion to unlock incentives.

### 6.3 GA4 Daily War Room & Partner Checks
- **4-Week Weekday Baseline:** Daily morning war room compares yesterday's performance against the same weekday average over the prior 4 weeks.
- **Traffic Light Rules:**
  - 🟢 **Green ($\le 30\%$):** Normal operational variance.
  - 🟡 **Amber ($> 30\%$ with Partner):** Real commercial demand surge (flash sale, re-engagement campaign).
  - 🔴 **Red (Sharp movement without Partner):** Tagging/instrumentation failure or bot anomaly. Immediate engineering triage.
- **Standard Partner Check Pairs:**
  1. `Revenue ($)` $\longleftrightarrow$ `Transactions / Purchases`
  2. `Sessions` $\longleftrightarrow$ `Users / New Visitors`
  3. `Add-to-Cart Rate` $\longleftrightarrow$ `Purchases / E-commerce Conversion Rate`
