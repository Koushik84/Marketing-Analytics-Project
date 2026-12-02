"""
Verification suite: re-derives every published number from the raw CSVs and judges it.

    python src/verify.py        # claim scorecard + findings + doc-drift check
    python src/verify.py --app  # additionally boots the Streamlit app headlessly and checks every tab renders

Exit code is non-zero if any published claim fails or a stale number is found in the docs.
Statuses:  PASS  = published value matches the data
           FAIL  = published value does not match the data
           FLAG  = value is correct but the data says the plan/claim needs a caveat or action
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import metrics as m

ROOT = m.ROOT_DIR
DOCS = ["README.md", "docs/ARCHITECTURE.md", "docs/retention_implementation_roadmap.md",
        "docs/12_month_roadmap_schedule.csv", "docs/REQUIREMENTS.md"]


def _near(a, b, tol):
    return abs(a - b) <= tol


def claim_checks(b: dict, c, s, fm: dict) -> list[dict]:
    """Each row: id, claim, expected (as published), actual (from data), status."""
    rows: list[dict] = []

    def add(cid, claim, expected, actual, tol):
        rows.append({"id": cid, "claim": claim, "expected": expected, "actual": actual,
                     "status": "PASS" if _near(actual, expected, tol) else "FAIL"})

    add("D1", "Paying customers", 4419, b["n_buyers"], 0)
    add("D2", "One-time buyers (purchase visits = 1)", 4057, b["n_single"], 0)
    add("D3", "Repeat buyers (purchase visits >= 2)", 362, b["n_repeat"], 0)
    add("D4", "One-time buyer share %", 91.8, b["pct_single"], 0.05)
    add("D5", "Total revenue ($)", 362165, b["total_rev"], 0.5)
    add("D6", "Repeat-visit revenue ($)", 32154, b["repeat_rev"], 0.5)
    add("D7", "Repeat revenue share %", 8.88, b["repeat_share_pct"], 0.005)
    add("D8", "Overall AOV ($)", 68.60, b["aov"], 0.005)
    add("D9", "Repeat-order AOV ($)", 63.05, b["repeat_aov"], 0.005)
    add("D10", "New-visit conversion %", 0.68, b["conv_new_pct"], 0.005)
    add("D11", "Returning-visit conversion %", 3.10, b["conv_ret_pct"], 0.005)
    add("D12", "Returning vs new conversion multiple (x)", 4.55, b["conv_ret_pct"] / b["conv_new_pct"], 0.005)
    add("D13", "Returning revenue per visit ($)", 2.43, b["rpv_ret"], 0.005)
    add("D14", "Revenue-per-visit multiple (x)", 5.22, b["rpv_ret"] / b["rpv_new"], 0.005)
    add("D15", "Returning visits' revenue ($)", 240497, b["rev_ret"], 0.5)
    add("D16", "Returning visits' revenue share %", 66.4, b["ret_rev_share_pct"], 0.05)
    add("D17", "Median 1st->2nd purchase gap (days)", 8.0, b["gap_median"], 0.01)
    add("D18", "Repeaters returning within 14 days (count)", 235, b["gap_le14"], 0)
    add("D19", "Repeaters returning within 14 days %", 64.9, 100 * b["gap_le14"] / b["gap_n"], 0.05)
    add("D20", "Repeaters returning after day 30 %", 14.6, 100 * b["gap_gt30"] / b["gap_n"], 0.05)
    add("D21", "Repeat avg lifetime spend ($)", 187.83, b["ltv_repeat"], 0.005)
    add("D22", "One-time avg lifetime spend ($)", 72.51, b["ltv_single"], 0.005)
    add("D23", "New buyers / month (3-mo average)", 1473, b["new_buyers_per_mo"], 0.5)
    add("D24", "Baseline repeat buyers / month (362 / 3)", 120.7, b["repeat_buyers_per_mo"], 0.05)

    dev = m.repeat_rate_by(c, "device").set_index("device")
    add("D25", "Mobile repeat rate %", 6.94, float(dev.loc["mobile", "repeat_rate_pct"]), 0.005)
    add("D26", "Desktop repeat rate %", 9.11, float(dev.loc["desktop", "repeat_rate_pct"]), 0.005)

    # model outputs (corrected share maths)
    add("M1", "Repeat revenue needed for 15% share ($/qtr)", 58237, fm["required_repeat_rev_q"], 0.5)
    add("M2", "Incremental repeat revenue needed ($/qtr)", 26083, fm["lift_needed_q"], 0.5)
    add("M3", "Incremental repeat orders needed (/qtr, at $63.05)", 414, fm["inc_orders_q"], 0.5)
    add("M4", "North Star target: repeat buyers / month", 218.6, fm["target_repeat_buyers_per_mo"], 0.05)
    add("M5", "Exit run-rate annual net profit ($)", 42636, fm["exit_run_rate"]["net_profit"], 0.5)
    add("M6", "Year-1 (ramped) net profit ($)", 22055, fm["year1_ramped"]["net_profit"], 0.5)

    seg = m.segment_summary(c)
    add("S1", "RFM segments cover all buyers", 4419, int(seg["buyers"].sum()), 0)
    add("S2", "RFM segments reconcile to total revenue ($)", 362165, float(seg["total_revenue"].sum()), 0.5)
    return rows


def findings(b: dict, c, s, fm: dict) -> list[dict]:
    """Judgement: where the data says the plan / a claim needs a caveat or a fix. Computed, not typed."""
    out: list[dict] = []
    cohort = m.cohort_repeat_rates(c)
    nov = float(cohort.iloc[0]["repeat_rate_pct"])
    jan = float(cohort.iloc[-1]["repeat_rate_pct"])
    r30, n30 = m.mature_repeat_rate(s, 30)
    out.append({"severity": "HIGH", "area": "Baseline validity",
                "title": "91.8% one-time rate is inflated by the 3-month window",
                "detail": f"Repeat rate by first-order month: Nov {nov:.1f}% -> Jan {jan:.1f}%. Late buyers have had no time to repeat. "
                          f"Only buyers with a full 30-day follow-up window repeat at {100*r30:.1f}% (n={n30:,}). "
                          "Treat 8.9% / 91.8% as a floor, not a steady state; re-baseline on 12 months of data."})
    out.append({"severity": "HIGH", "area": "Guardrail 1 (AOV)",
                "title": "Hitting the target breaches the AOV guardrail",
                "detail": f"Repeat orders average ${b['repeat_aov']:.2f}, below the ${m.AOV_FLOOR:.2f} floor. Adding the "
                          f"{fm['inc_orders_q']:.0f} orders/qtr needed at that value lowers blended AOV to ${fm['blended_aov_after']:.2f}. "
                          f"Repeat AOV on incremental orders must reach >= ${m.AOV_FLOOR:.2f} (bundles / thresholds are mandatory, not optional)."})
    out.append({"severity": "HIGH", "area": "Financial model",
                "title": "Original share maths understated the gap by ~18%",
                "detail": f"15% of the current total ignores that extra repeat revenue also grows the denominator. Holding first-purchase revenue "
                          f"at ${b['first_rev']:,.0f}, repeat revenue must reach ${fm['required_repeat_rev_q']:,.0f}/qtr "
                          f"(+${fm['lift_needed_q']:,.0f}, +{fm['lift_needed_pct']:.0f}%) not +$22,171. The assumed $80 repeat order value is also "
                          f"${80-b['repeat_aov']:.0f} above the observed ${b['repeat_aov']:.2f}."})
    out.append({"severity": "MEDIUM", "area": "Financial model",
                "title": "1,330% ROI overstated: no ramp, no coupon deadweight, holiday baseline x4",
                "detail": f"Corrected exit-run-rate ROI is {fm['exit_run_rate']['roi_pct']:.0f}% and year-1 (ramped) ROI "
                          f"{fm['year1_ramped']['roi_pct']:.0f}% (net ${fm['year1_ramped']['net_profit']:,.0f}). Labour, Google Pay engineering and "
                          "promo funding are not costed, and Nov-Jan is the peak quarter, so even these are upper bounds."})
    gaps_le5 = int((c["gap_days"].dropna() <= 5).sum())
    out.append({"severity": "MEDIUM", "area": "Timing insight",
                "title": "There is no '8-day cliff' - repeat timing is front-loaded",
                "detail": f"{b['gap_same_day']} of {b['gap_n']} repeaters ({100*b['gap_same_day']/b['gap_n']:.0f}%) repurchase on day 0 and "
                          f"{100*gaps_le5/b['gap_n']:.0f}% within 5 days; the distribution decays smoothly. Median {b['gap_median']:.0f}d "
                          f"({b['gap_median_excl_same_day']:.1f}d excluding same-day, which may be split sessions). A Day 5-7 coupon therefore "
                          "mostly lands on people who already bought - hold the coupon until Day 5 and suppress on repurchase."})
    rb = m.repeat_rate_by(c, "first_touch_medium").set_index("first_touch_medium")
    cpc = rb.loc["cpc"]
    p = m.two_proportion_p(int(cpc["repeaters"]), int(cpc["buyers"]),
                           int(rb["repeaters"].sum() - cpc["repeaters"]), int(rb["buyers"].sum() - cpc["buyers"]))
    out.append({"severity": "MEDIUM", "area": "Pillar 4 (paid search)",
                "title": "CPC 'low repeat rate' is not statistically supported",
                "detail": f"CPC repeat rate {cpc['repeat_rate_pct']:.1f}% rests on {int(cpc['repeaters'])} repeaters out of {int(cpc['buyers'])} buyers "
                          f"(95% CI {cpc['ci_low_pct']:.1f}-{cpc['ci_high_pct']:.1f}%, p={p:.2f} vs other channels). $"
                          f"{cpc['avg_revenue']:.2f} is average buyer revenue, not ad spend, and the data has no keyword or cost fields. "
                          "Demote from 'prune keywords' to 'validate with Google Ads cost + keyword data first'."})
    dv = m.repeat_rate_by(c, "device").set_index("device")
    mob = m.two_proportion_p(int(dv.loc["mobile", "repeaters"]), int(dv.loc["mobile", "buyers"]),
                             int(dv.loc["desktop", "repeaters"]), int(dv.loc["desktop", "buyers"]))
    out.append({"severity": "LOW", "area": "Pillar 3 (mobile)",
                "title": "Mobile repeat gap is real",
                "detail": f"Mobile 6.94% vs desktop 9.11% (p={mob:.3f}). Supported - but device is the most frequent device in purchase visits, "
                          "not necessarily the repurchase device."})
    out.append({"severity": "LOW", "area": "Data hygiene",
                "title": f"{b['zero_rev_purchase_visits']} purchase visits have $0 revenue",
                "detail": f"They depress AOV: ${b['aov']:.2f} with them vs ${b['aov_ex_zero_rev']:.2f} without. The $68.60 floor is therefore "
                          "'tracking-gap-inclusive'; keep the definition fixed when monitoring or the guardrail will drift."})
    return out


# ----- doc drift: stale numbers that must never reappear -------------------------
STALE = {
    "239,087": "returning revenue is $240,497",
    "123,078": "new-visit revenue is $121,668",
    "66.0%": "returning share is 66.4%",
    "59.4%": "within-14-day share is 64.9%",
    "215 of 362": "within-14-day count is 235 of 362",
    "212 repeat buyers": "North Star target is 219/mo",
    "212 buyers": "North Star target is 219/mo",
    "120 → 212": "North Star target is 219/mo",
    "120 &rarr; 212": "North Star target is 219/mo",
    "+$22,171": "required incremental revenue is +$26,083",
    "+$88,684": "annualised figure recalculated",
    "1,330%": "ROI recalculated (447% exit run-rate / 332% year-1)",
    "448 Champions": "RFM segments redefined (112 Champions)",
    "1,925": "Dormant one-timers = 2,000",
    "$80.00": "observed repeat order value is $63.05",
    "c:/Users/Koushik": "stale Windows link",
    "c:\\Users\\Koushik": "stale Windows link",
}


def doc_drift() -> list[tuple[str, str, str]]:
    hits = []
    for name in DOCS:
        f = ROOT / name
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        if name.endswith("REQUIREMENTS.md"):      # the requirements doc quotes legacy values on purpose, in a marked block
            text = re.sub(r"<!--LEGACY-->.*?<!--/LEGACY-->", "", text, flags=re.S)
        for bad, why in STALE.items():
            if bad in text:
                hits.append((name, bad, why))
    return hits


def smoke_test_app() -> list[str]:
    from streamlit.testing.v1 import AppTest

    errors = []
    at = AppTest.from_file(str(ROOT / "src" / "app.py"), default_timeout=180)
    at.run()
    if at.exception:
        errors += [f"default view: {e.value}" for e in at.exception]
    # exercise filters + sliders
    for sb_idx, val in [(0, "mobile"), (1, "cpc")]:
        at.selectbox[sb_idx].select(val).run()
        if at.exception:
            errors += [f"filter {val}: {e.value}" for e in at.exception]
        at.selectbox[sb_idx].select("All").run()
    for target in (10.0, 20.0, 25.0):
        at.slider[0].set_value(target).run()
        if at.exception:
            errors += [f"target {target}: {e.value}" for e in at.exception]
    at.slider[0].set_value(15.0).run()
    if len(at.tabs) < 8:
        errors.append(f"expected 8 tabs, found {len(at.tabs)}")
    return errors


def main(argv: list[str]) -> int:
    c, s, _ = m.load_prepared()
    b = m.baseline(c, s)
    fm = m.financial_model(b)
    rows = claim_checks(b, c, s, fm)

    print("=" * 96)
    print("CLAIM SCORECARD  (published value vs. value re-derived from raw CSVs)")
    print("=" * 96)
    for r in rows:
        print(f"[{r['status']}] {r['id']:<4} {r['claim']:<52} published={r['expected']:<10} data={r['actual']:.4g}")
    fails = [r for r in rows if r["status"] == "FAIL"]

    print("\n" + "=" * 96)
    print("FINDINGS  (judgement - what the data says about the plan)")
    print("=" * 96)
    for f in findings(b, c, s, fm):
        print(f"[{f['severity']:<6}] {f['area']}: {f['title']}\n         {f['detail']}\n")

    drift = doc_drift()
    print("=" * 96)
    print("DOC-DRIFT CHECK  (stale numbers must not appear in README / ARCHITECTURE / roadmap / CSV)")
    print("=" * 96)
    if drift:
        for name, bad, why in drift:
            print(f"[FAIL] {name}: contains '{bad}'  -> {why}")
    else:
        print("[PASS] no stale figures found")

    app_errors: list[str] = []
    if "--app" in argv:
        print("\n" + "=" * 96)
        print("APP SMOKE TEST  (Streamlit AppTest: default view, device/channel filters, target slider 10-25%)")
        print("=" * 96)
        app_errors = smoke_test_app()
        print("[PASS] app renders all tabs without exceptions" if not app_errors else "\n".join(f"[FAIL] {e}" for e in app_errors))

    print("\n" + "=" * 96)
    ok = not fails and not drift and not app_errors
    print(f"RESULT: {sum(r['status']=='PASS' for r in rows)}/{len(rows)} claims pass, {len(fails)} fail, "
          f"{len(drift)} stale-doc hits, {len(app_errors)} app errors  ->  {'OK' if ok else 'NOT OK'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
