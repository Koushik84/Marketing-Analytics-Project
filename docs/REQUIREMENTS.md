# Requirements — Repeat Buyer Retention Engine
Google Merchandise Store · Marketing Analytics Capstone (Session 5)
Status legend: ✅ met & verified · ⚠️ met with caveat · 🔧 added/corrected in this review

## 1. Purpose & scope
Quantify the repeat-purchase opportunity in the GA4 sample data (1 Nov 2020 – 31 Jan 2021), set a defensible 12-month target, and deliver a plan, dashboard and verification evidence that a stakeholder can act on.
**In scope**: baseline metrics, timing analysis, segmentation, target & ROI model, 4 strategic pillars, 12-month roadmap, interactive dashboard, deliverable downloads.
**Out of scope**: building the CRM flows, ad-spend optimisation (no cost data), forecasting beyond the stated model.

## 2. Business goal & KPIs
| ID | KPI | Baseline | Target | Source |
| :-- | :-- | :-- | :-- | :-- |
| G1 | Repeat-visit revenue share | 8.88% ($32,154/qtr) | 15.00% ($58,237/qtr) | metrics.baseline / financial_model |
| G2 | **North Star** repeat buyers / month | 121 (362÷3) | 219 | financial_model |
| G3 | Guardrail 1 — AOV | $68.60 | ≥ $68.60 | baseline |
| G4 | Guardrail 2 — new buyers / month | 1,473 | ≥ 1,470 | baseline |
| G5 | One-time buyer share | 91.8% | ≤ 85.0% | baseline |
| G6 | Repeat buyer avg lifetime spend | $187.83 | ≥ $190 | baseline |
| G7 | Mobile repeat rate | 6.94% | 8.2% | repeat_rate_by |

## 3. Definitions (binding)
* **Purchase visit**: session with `purchased = 1`. **Repeat buyer**: ≥ 2 purchase visits. **Repeat revenue**: revenue from a buyer's 2nd+ purchase visit.
* **Target share maths**: R* = s / (1 − s) × first-purchase revenue (first-purchase revenue held constant).
* **AOV** = revenue ÷ orders, *including* 402 zero-revenue purchase visits (so it matches the $68.60 floor).
* **Segments**: see `metrics.assign_segment`; exhaustive and reconcile to 4,419 buyers / $362,165.
* **Assumptions (not in data)**: 50% gross margin; CRM $175/mo + $1,000 setup; 10% coupon redeemed on 50% of already-repeating revenue; year-1 ramp 10/40/70/100%.

## 4. Functional requirements
| ID | Requirement | Status | Evidence |
| :-- | :-- | :-- | :-- |
| FR1 | Load & clean all four CSVs; `user_id` as text; placeholder channels → "unknown" (not dropped) | ✅ | metrics.prepare |
| FR2 | Compute baseline KPIs G1–G7 from raw data | ✅ | verify D1–D26 |
| FR3 | Quantify 1st→2nd purchase timing and recommend a trigger window | ⚠️ 🔧 | Median 8.0 d confirmed; "cliff" claim replaced with front-loaded finding; coupon from Day 5 |
| FR4 | New vs returning conversion and revenue contribution | ✅ 🔧 | 4.55× conv., 5.22× rev/visit, 66.4% (earlier doc figures were stale) |
| FR5 | RFM segmentation with actions per segment | 🔧 | Replaced tertile scoring and unreproducible README table with rule-based, reconciling segments |
| FR6 | Target-share & ROI simulator with adjustable margin and realisation | 🔧 | Corrected share maths, observed AOV, ramp, coupon deadweight, sensitivity grid |
| FR7 | Guardrail monitoring (AOV, new buyers) | ⚠️ 🔧 | Segment-view no longer shows false alerts; AOV-dilution warning added |
| FR8 | Strategy recommendations that adapt to target & timing window | 🔧 | Discount offers capped at 10% to honour the stated risk guardrail |
| FR9 | 12-month roadmap with owners, KPIs, risks | ✅ 🔧 | Added re-baseline, holdout, AOV and seasonality risks |
| FR10 | Downloadable deliverables | ✅ 🔧 | Added requirements + verification report |
| FR11 | Dashboard filters (device, channel), target & window sliders | ✅ | verify --app smoke test |
| FR12 | Every published number reproducible and drift-checked | 🔧 | metrics.py, verify.py (34 claims + doc-drift) |

## 5. Non-functional requirements
| ID | Requirement | Status |
| :-- | :-- | :-- |
| NFR1 | One command launches dashboard; works on macOS/Windows/Linux, any cwd | ✅ 🔧 (paths via `metrics.DATA_DIR`; Windows-only matplotlib path removed) |
| NFR2 | No hard-coded headline numbers in code | 🔧 |
| NFR3 | Data caveats stated openly (no costs/margins, 3-mo peak window, channel = first touch) | ✅ 🔧 (tab 8) |
| NFR4 | Dashboard loads 360k-row sessions file with caching | ✅ |
| NFR5 | Statistical claims carry uncertainty (CIs, p-values, n) | 🔧 |

## 6. Acceptance criteria
1. `python src/verify.py --app` exits 0: all claims PASS, no stale figures in docs, every tab renders under default view, both filters and target 10–25%.
2. `python src/repeat_buyer_analytics.py` regenerates `outputs/retention_dashboard_visuals.png` with figures matching the README.
3. Segment table sums to 4,419 buyers and $362,165.
4. Recommended offers never exceed the 10% discount cap (win-back exception explicitly holdout-tested).

## 7. Open items (need business input, not more analysis)
* Real margin, ad-cost and keyword data → replace assumptions, decide Pillar 4.
* 12 months of GA4 history → re-baseline (Nov–Jan is peak and right-censored).
* Randomised holdout design for the lifecycle flow → measure true incrementality.

<!--LEGACY-->
## Appendix — originally published figures (superseded)
Required incremental revenue +$22,171/qtr; North Star 120 → 212; incremental orders 277 at ~$80; net profit +$41,242/yr; ROI 1,330%; returning revenue $239,087 (66.0%); within-14-day share 59.4% (215 of 362); RFM: 448 Champions, 365 Recent High-Spenders, 1,925 Dormant.
<!--/LEGACY-->
