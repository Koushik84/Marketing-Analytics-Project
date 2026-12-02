# Verification & Judgement Report
Re-derived from the raw CSVs (`python src/verify.py`). Original = what README/ARCHITECTURE/app published.

## Verdict
**Direction: sound. Sizing: was overstated. Evidence for Pillar 4: insufficient.** After corrections the project is internally consistent: 34/34 derived claims reproduce, no stale figure remains in the docs, and the dashboard renders every tab under filters and targets 10–25%.

## 1. Claims that held up ✅
Buyers 4,419 · one-time 4,057 (91.8%) · repeat 362 · revenue $362,165 · repeat revenue $32,154 (8.88%) · AOV $68.60 · new/returning conversion 0.68% / 3.10% (4.55×) · returning rev/visit $2.43 · median gap 8.0 d · repeat avg spend $187.83 vs $72.51 · new buyers 1,473/mo · mobile 6.94% vs desktop 9.11%.

## 2. Claims that were wrong ❌ (corrected everywhere)
| Original | Actual | Impact |
| :-- | :-- | :-- |
| Returning revenue $239,087 (66.0%), new $123,078 | $240,497 (66.4%), $121,668 | Cosmetic; app and README disagreed |
| 5.17× revenue/visit | 5.22× | Cosmetic |
| 59.4% (215/362) return within 14 d | 64.9% (235/362) | Understated |
| 18% of repeats after day 30 | 14.6% (53/362) | Overstated |
| RFM table: 448/365/617/1,925/992 | Not reproducible; sums to 98.4% of buyers and $375k > $362k total revenue | Replaced with exhaustive rule-based segments (112/250/181/436/2,000/1,440) |
| Need +$22,171/qtr (15% × current total) | +$26,083/qtr — extra repeat revenue also grows the denominator | Gap understated 18% |
| North Star 212/mo | 219/mo (app showed 204, docs 212 — three different numbers) | Now one formula |
| 277 extra orders at ~$80 | 414 at observed $63.05 | +49% more orders needed |
| Net profit $41,242, ROI 1,330% | Exit run-rate $42,636 / 447% **after** coupon deadweight; Year 1 $22,055 / 332% | ROI overstated ~3–4× for year 1 |
| Quarterly cost −$775 | 3,100 ÷ 4 treated a one-off $1,000 setup as recurring | Fixed |
| Offers: $12 off $75 (16%), $18 off $85 (21%), $15 off $75 (20%) | Violated the plan's own ≤10% discount cap | Offers capped at ~10%; win-back is the one holdout-tested exception |

## 3. Strategic findings ⚠️
1. **Baseline is a floor.** Repeat rate by first-order month: Nov 11.2% → Dec 8.2% → Jan 3.8%. Buyers with a full 30-day window repeat at 7.9%. Nov–Jan is also peak season, so ×4 annualisation is an upper bound → re-baseline on 12 months.
2. **Hitting the target breaches Guardrail 1.** Repeat orders average $63.05; +414 orders/qtr drops blended AOV to $68.20. Bundles/thresholds are not optional.
3. **No "8-day cliff".** Day 0: 50 repeaters (14%), Day 1: 41; smooth decay thereafter. A Day 5–7 coupon mostly hits people who would return anyway → hold coupon to Day 5, suppress on repurchase, test with a holdout.
4. **Pillar 4 (CPC) is noise.** 9 repeaters of 147 buyers, 95% CI 3.3–11.2%, p = 0.35. "$64.37 spend" is average buyer revenue; the data has no ad cost or keywords.
5. **Pillar 3 (mobile) is real.** p = 0.010.
6. **Profitability is fragile at low realisation.** Year-1 net: 25% of lift ≈ $0.5k, 50% ≈ $7.7k, 100% ≈ $22.1k. Labour and Google Pay engineering are uncosted.

## 4. Enhancements delivered 🔧
* `src/metrics.py` single source of truth; `src/verify.py` claim scorecard + doc-drift guard + headless app test.
* Corrected financial model with ramp, coupon deadweight, sensitivity grid, AOV-dilution alert.
* Dashboard: rule-based RFM, honest timing tab, segment-view guardrails, new **Validation & Caveats** tab (cohort censoring, monthly North Star, confidence intervals, scorecard), requirements/report downloads.
* Fixed cwd-dependent file paths, Windows-only matplotlib path (it created `~/AppData` on macOS), stale Windows README link, hard-coded "4.6x" chart labels.
* Roadmap: re-baseline + holdout in Q1, channel validation in Q3, two new risks.

## 5. Residual limitations
No margin, ad-cost, keyword or per-visit channel data; 3 months of peak-season data; repeat defined as 2+ purchase visits (158 single-visit buyers placed 2+ orders); 50 same-day repeats may be split sessions; year-1 ramp, coupon redemption and margin are assumptions. `Capstone_*.ipynb` and `data/starter_extracts/` files were not audited or changed.
