# Google Merchandise Store — Repeat Buyer Retention Engine
**Marketing Analytics Capstone · Session 5**
*Unlocking E-Commerce Growth via Customer Retention · November 2026*

An analytical pipeline, verification suite and interactive dashboard for lifting repeat-visit buyer revenue share from **8.9% to 15.0%**. Every figure below is re-derived from the raw CSVs by `src/metrics.py` and checked by `src/verify.py` (34 claims, 0 failures).

> **Judgement in one paragraph** — The data supports the *direction* (returning visitors convert 4.55× better and drive 66.4% of revenue; mobile genuinely under-repeats desktop) but not all of the original *sizing*. The original share maths understated the revenue gap by ~18%, the assumed $80 repeat order is really $63.05 (so hitting target would breach the AOV guardrail without bundles), the "8-day cliff" is really a front-loaded decay, the CPC finding is statistically noise, and the 3-month peak-season window makes the baseline a floor. See [docs/JUDGEMENT.md](docs/JUDGEMENT.md).

---

## 📌 Executive Summary

* **Core focus**: **91.8% of paying customers (4,057 of 4,419)** purchased on only one visit (a floor: late buyers had little time to repeat — Nov-cohort repeat rate 11.2% vs Jan 3.8%). Returning visits convert at **3.10% (4.55× new visits at 0.68%)**, earn **$2.43/visit (5.22× the $0.47 of new visits)** and generate **66.4% of revenue ($240,497)**.
* **Business goal**: lift repeat-visit revenue share from **8.88% ($32,154/qtr)** to **15.00%**. Holding first-purchase revenue at $330,011, that needs **$58,237/qtr (+$26,083, +81%)**.
* **North Star**: **Repeat buyers / month** — baseline **121** (362 ÷ 3) → target **219** (+98/mo, +81%).
* **Financial return** (assumptions: 50% margin, $3,100 tooling, 10% coupon on 50% of already-repeating revenue): exit run-rate **+$104,333 revenue / +$42,636 net profit per year (ROI 447%)**; realistic **year 1 (ramped) +$22,055 net (ROI 332%)**. At only 25% of target lift year 1 is break-even.
* **Guardrail 1 — AOV ≥ $68.60**: repeat orders average **$63.05**; adding the 414 orders/qtr needed lowers blended AOV to **$68.20**. Incremental orders must average ≥ $68.60 → bundles/thresholds are mandatory.
* **Guardrail 2 — new buyers ≥ 1,470/month** (baseline 1,473).
* **Timing**: median 1st→2nd purchase gap **8.0 days** (10.5 excluding 50 same-day repeats); **49.4% return within 7 days, 64.9% (235 of 362) within 14, 14.6% after day 30**. 14% repurchase on day 0 — there is no cliff at day 8; hold coupons until Day 5.

---

## 🚀 Quick Start

```bash
python run.py                       # launch the 8-tab Streamlit dashboard (http://localhost:8501)
python src/repeat_buyer_analytics.py   # audit printout + outputs/retention_dashboard_visuals.png
python src/verify.py                # claim scorecard, findings, doc-drift check
python src/verify.py --app          # ... plus headless render test of every dashboard tab
```
Or run `./launch_dashboard.sh` (macOS/Linux) / `launch_dashboard.bat` (Windows). Install dependencies with `pip install -r requirements.txt`.

Dashboard tab 7 downloads the roadmap, schedule CSV, architecture, requirements and verification report; tab 8 shows the live claim scorecard, findings, censoring and confidence-interval charts.

---

## 📊 Core Findings

| Metric | Baseline (Nov 2020 – Jan 2021) | 12-Month Target | Note |
| :--- | :---: | :---: | :--- |
| Repeat revenue share | **8.88% ($32,154)** | **15.00% ($58,237/qtr)** | First-purchase revenue held constant |
| North Star: repeat buyers/mo | **121** | **219** | Distinct monthly: Nov 74 · Dec 211 · Jan 97 (seasonal) |
| Guardrail 1: AOV | **$68.60** | **≥ $68.60** | $74.26 excluding 402 zero-revenue purchase visits; repeat orders $63.05 |
| Guardrail 2: new buyers/mo | **1,473** | **≥ 1,470** | |
| One-time buyer share | **91.8%** | **≤ 85.0%** | Inflated by window truncation |
| Repeat buyer avg lifetime spend | **$187.83** | **≥ $190** | 2.6× one-time buyers ($72.51) |
| Mobile vs desktop repeat rate | 6.94% vs 9.11% | gap closed | Significant (p = 0.010) |
| CPC repeat rate | 6.12% (9 of 147) | — | **Not** significant (p = 0.35); no keyword/cost data |

---

## 👥 RFM Segmentation (rule-based; reconciles to 4,419 buyers and $362,165)

| Segment | Buyers | % Base | Avg Recency | Avg Spend | Revenue | Action |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Champions (repeat, $200+) | 112 | 2.5% | 48.4 d | $377.50 | $42,280 (11.7%) | VIP tier, early access |
| Loyal Repeaters (repeat, <$200) | 250 | 5.7% | 40.2 d | $102.86 | $25,716 (7.1%) | Keep warm, no discount |
| In-Window High-Value One-Timers (≤14 d, ≥$75) | 181 | 4.1% | 9.4 d | $123.90 | $22,426 (6.2%) | **Immediate**: lifecycle + premium cross-sell |
| In-Window Standard One-Timers (≤14 d) | 436 | 9.9% | 6.3 d | $16.65 | $7,258 (2.0%) | **Immediate**: lifecycle flow (many $0 tracking-gap orders) |
| Dormant One-Timers (15–60 d) | 2,000 | 45.3% | 44.1 d | $71.32 | $142,636 (39.4%) | Win-back voucher, 10% holdout |
| Lost One-Timers (>60 d) | 1,440 | 32.6% | 73.3 d | $84.62 | $121,849 (33.6%) | Seasonal win-back only |

---

## 🛠️ Strategic Pillars (evidence-graded)

1. **Day 0–14 lifecycle engine** — *supported*. Day 0 confirmation, Day 3 check-in, coupon (≤10%) only from Day 5 and only if not yet repurchased; max 3 emails in 14 days; run against a randomised holdout.
2. **Gateway bundling & AOV protection** — *required by the data* (repeat AOV $63.05 < $68.60 floor). Add-on bundles on `/basket.html`, spend thresholds ≥ $70. Top revenue SKUs are Google Apparel.
3. **Mobile checkout & digital wallets** — *supported* (p = 0.010). Google Pay / Apple Pay 1-tap; target mobile 6.9% → 8.2%.
4. **Paid-search rebalancing** — *not yet supported*. Validate with Google Ads cost and keyword data before pruning.

## 📅 12-Month Roadmap
Q1 foundations, re-baseline & holdout → Q2 mobile & bundles → Q3 channel validation & win-back → Q4 scale & target audit. Detail in [retention_implementation_roadmap.md](retention_implementation_roadmap.md) and `12_month_roadmap_schedule.csv`.

---

## 📊 Advanced Telemetry & Break-Even Targeting Intelligence

- **The Two Bounce Rates: Classic UA vs GA4**
  - **Classic UA Bounce Rate**: `page_views <= 1` → **42.34%** overall (39.37% new, 50.20% returning). Measures single-page site abandonment / exploration drop-off.
  - **GA4 Bounce Rate**: `100% - Engagement Rate` (`engaged == 1`) → **11.12%** overall. Engaged sessions require `>10s duration`, `2+ page views`, or `conversion`. Measures true visitor disengagement.
- **Targeting Economics & Break-Even Response Rate**
  - **Break-Even Formula**: $\text{Break-Even Rate } (BE) = \frac{\text{Cost per touch } (C)}{\text{Margin per conversion } (V)}$.
  - At $68.60 AOV and 50% margin ($V = \$34.30$), an automated email ($C = \$0.25$) breaks even at **0.73% response rate**.
  - **Decile Rule**: Outbound budget is concentrated on customer deciles where predicted response $p \ge BE$.
  - **Subsidy Avoidance**: Net profit equation $\text{Profit} = (\text{Incremental Buyers} \times V) - (\text{Bought Anyway} \times \text{Discount})$ proves our **$75.00+ cart threshold** prevents subsidizing organic repeat purchases.
- **GA4 Daily War Room & Partner Checks**
  - **Baseline Benchmark**: Yesterday vs 4-week weekday average.
  - **Traffic Light Rules**: 🟢 Green ($\le 30\%$), 🟡 Amber ($> 30\%$ with partner metric), 🔴 Red (shift without partner / broken tracking tag).
  - **Partner Pairs**: Revenue $\longleftrightarrow$ Purchases, Sessions $\longleftrightarrow$ Users, Conversion Rate $\longleftrightarrow$ Add-to-Cart.

---

## 📁 Repository Structure

```
MA/
├── README.md                     # This file: summary, findings, quick start
├── requirements.txt              # Python dependencies (pyarrow pinned for NumPy 1.x)
├── run.py                        # One-command launcher for the dashboard
├── launch_dashboard.sh / .bat    # macOS-Linux / Windows double-click launchers
├── Open_Dashboard.url            # Shortcut to http://localhost:8501
│
├── src/                          # All code
│   ├── app.py                    #   8-tab Streamlit executive dashboard
│   ├── metrics.py                #   Single source of truth for every number + financial model
│   ├── verify.py                 #   Claim scorecard, findings, doc-drift check, app smoke test
│   └── repeat_buyer_analytics.py #   Standalone audit printout + 4-panel PNG
│
├── data/
│   ├── raw/                      #   customers.csv · sessions.csv · products.csv · pages.csv (pipeline inputs)
│   └── starter_extracts/         #   01-05_*.csv course starter summaries (not used by the pipeline)
│
├── docs/
│   ├── REQUIREMENTS.md           #   Structured requirements & acceptance criteria
│   ├── JUDGEMENT.md              #   Verification report: what held up / what changed
│   ├── ARCHITECTURE.md           #   Pipeline architecture, Mermaid diagram, ROI model
│   ├── retention_implementation_roadmap.md   # 12-month roadmap, corrected financials, risks
│   ├── 12_month_roadmap_schedule.csv         # Spreadsheet-ready milestones
│   └── README_data_dictionary.md #   GA4 dataset column definitions
│
├── notebooks/                    #   Capstone_*.ipynb Colab starter notebooks (read from Google Drive)
├── outputs/                      #   Generated artefacts (retention_dashboard_visuals.png)
└── .streamlit/ · .vscode/ · pyrefly.toml · .venv/   # Tooling config
```
