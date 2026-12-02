# System & Analytics Architecture: Repeat Buyer Retention Engine
**Google Merchandise Store — Marketing Analytics Capstone**
*Author: Analytics Team · Dataset: GA4 Obfuscated Sample (Nov 1, 2020 – Jan 31, 2021)*

---

## 1. Executive Summary & Core Targets

* **Repeat Revenue Share**: **8.88% ($32,154) &rarr; 15.00% ($58,237 / qtr)** (+81% repeat revenue, first-purchase revenue held constant).
* **North Star Metric**: **Repeat Buyers / Month** (buyers making a purchase visit for 2nd or later).
  * **Baseline**: 121 repeat buyers / month (362 buyers across Nov 2020 – Jan 2021, ÷ 3). Distinct monthly repeat buyers are seasonal: Nov 74, Dec 211, Jan 97.
  * **12-Month Target**: **219 repeat buyers / month** (+98 buyers/mo, +81%), at constant revenue per repeat buyer.
* **Guardrail 1**: Average Order Value (AOV) must remain **$\ge \$68.60$**.
* **Guardrail 2**: New customers acquired must remain **$\ge 1,470 / \text{month}$**.
* **One-Time Buyer Drop-Off Rate**: **91.8% (4,057 of 4,419 buyers) &rarr; $\le 85.0\%$**.
* **Repeat Customer Average Spend**: **$187.83 &rarr; $\ge \$190.00$** (2.6x higher than one-time buyer spend of $72.51).
* **Key Behavioral Anchor**: Median inter-purchase interval between 1st and 2nd purchase is **8.0 days**. 64.9% (235 of 362) of repeaters return within 14 days, but the curve is front-loaded (14% on day 0), not a cliff at day 8.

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
        M1 --> M2["Baseline Revenue Allocation<br/>• Total Revenue: $362,165<br/>• 2nd+ Visit Revenue: $32,154 (8.88%)<br/>• Target 12-mo Revenue Share: 15.00% ($58,237)"]
    end

    subgraph S3["3. Analytics & Behavioral Engine"]
        M1 --> A1["Timing Engine (8-Day Cadence)<br/>• Median gap 1st &rarr; 2nd buy = 8.0 days<br/>• 14-Day Cumulative: 64.9% (235/362 repeaters)"]
        M1 --> A2["Conversion Engine<br/>• New Visit Conv: 0.68% ($121,668 rev | $0.47/visit)<br/>• Returning Visit Conv: 3.10% ($240,497 rev | $2.43/visit | 4.55x lift)"]
        F3 --> A3["Merchandise Affinity Matrix<br/>• Top 5 Revenue SKUs: Google Apparel (Hoodies, Fleece)<br/>• Gateway items vs. Re-order accessories"]
    end

    subgraph S4["4. Targeted Intervention & Activation Engine"]
        A1 & A3 --> T1["Pillar 1: Automated 14-Day Post-Purchase Flow<br/>Day 0 (Immediate) &rarr; Day 5-7 (Peak Window) &rarr; Day 12-14 (Last Chance)"]
        A3 --> T2["Pillar 2: Gateway Bundling & Merchandising<br/>Add-on bundles on /basket.html (+ $15) to protect $68.60 AOV"]
        A2 --> T3["Pillar 3: Mobile 1-Tap & Digital Wallets<br/>Close 31.3% mobile repeat gap via Google Pay / Apple Pay"]
        A1 & A2 --> T4["Pillar 4: Rebalance Paid Search CPC<br/>Validate CPC repeat value with ad cost + keyword data (6.1% repeat, n=147, not significant) before pruning"]
    end

    subgraph S5["5. Dashboard & Guardrail Monitoring"]
        T1 & T2 & T3 & T4 -.-> K1["North Star Metric Tile<br/><b>Repeat Buyers: 121/mo &rarr; 219/mo (+81%)</b><br/>(Lift repeat revenue 8.88% &rarr; 15.00%)"]
        T1 & T2 & T3 & T4 -.-> G1["Guardrail 1 Gauge<br/><b>AOV &ge; $68.60</b><br/>(Cap discounts at 10% or $65 threshold)"]
        T1 & T2 & T3 & T4 -.-> G2["Guardrail 2 Gauge<br/><b>New Buyers &ge; 1,470/mo</b><br/>(Protect acquisition pipeline)"]
    end
```

---

## 3. Financial Projections & ROI Model

See [retention_implementation_roadmap.md](retention_implementation_roadmap.md) for the full table. Key corrected figures (all produced by `metrics.financial_model`):

| Dimension | Quarterly run-rate | Annual (exit ×4) | Year 1 (ramped) |
| :--- | :---: | :---: | :---: |
| Required repeat revenue for 15% share | $58,237 | — | — |
| Incremental revenue | +$26,083 | +$104,333 | +$57,383 |
| Incremental repeat orders (at observed $63.05) | +414 | +1,655 | +910 |
| Net profit (50% assumed margin, after tooling & coupon deadweight) | — | +$42,636 | +$22,055 |
| ROI | — | 447% | 332% |

Method: R* = 0.15 / 0.85 × first-purchase revenue ($330,011). **Guardrail interaction**: repeat orders average $63.05, so adding 414 of them lowers blended AOV to $68.20 (< $68.60) unless incremental orders average ≥ $68.60.

---

## 4. 12-Month Phased Implementation Roadmap

| Quarter / Phase | Key Milestones & Deliverables | Primary KPI | Ownership |
| :--- | :--- | :--- | :--- |
| **Q1: Months 1–3**<br/>*Foundations & Automation* | • Connect CRM platform to GA4 & backend.<br/>• Deploy automated Day 0–14 email nurture flow.<br/>• Target 181 in-window high-value one-timers; re-baseline on 12 months; randomised holdout. | Repeat email open rate > 38%,<br/>click-to-order > 4.5% | CRM Specialist / Analyst |
| **Q2: Months 4–6**<br/>*Mobile & Gateway Merchandising* | • Integrate Google Pay 1-tap checkout on mobile.<br/>• Launch post-checkout cross-sell on `/ordercompleted.html`.<br/>• A/B test email incentive timing (Day 5 vs. Day 7 send). | Mobile repeat rate lifts from<br/>6.9% &rarr; 8.2% | UX Lead / Frontend Eng |
| **Q3: Months 7–9**<br/>*Channel Reallocation & Win-Back* | • Validate CPC repeat value with keyword/cost data before pruning.<br/>• Launch reactivation sequence for 2,000 Dormant One-Timers (10% holdout).<br/>• Introduce VIP rewards tier for 112 Champions. | Dormant win-back rate > 5.0% | PPC Lead / Growth Marketer |
| **Q4: Months 10–12**<br/>*Scaling & Target Realization* | • Full-scale optimization of all automated flows.<br/>• Review guardrail compliance (AOV maintained $\ge \$68.60$).<br/>• Final audit against 15.0% repeat revenue target. | Repeat revenue share hits **15.0%** | Head of E-Commerce / Sponsor |

---

## 5. Risk Management & Guardrail Protocols

* **Excessive Discounting**: Erosion of gross margins and reduction in AOV.
  * *Mitigation*: Cap lifecycle incentives at 10% or free shipping over a $65+ threshold. Maintain AOV $\ge \$68.60$ (repeat orders average $63.05, so bundles/thresholds are mandatory).
* **Customer Email Fatigue**: High unsubscribe rates and spam complaints.
  * *Mitigation*: Strictly limit automated touches to maximum 3 emails over 14 days; suppress instantly upon repurchase.
* **Acquisition Cannibalization**: Over-focus on retention reduces incoming pipeline.
  * *Mitigation*: Monitor weekly new customer acquisition to guarantee run-rate $\ge 1,470$ new buyers/month.
