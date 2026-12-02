"""
Single source of truth for every number used by the dashboard, the standalone
analytics script, the verification suite and the documentation.

Nothing in app.py / repeat_buyer_analytics.py / verify.py should hard-code a
headline figure: they call the functions below so the numbers cannot drift.

Definitions (see REQUIREMENTS.md section 3):
  * Purchase visit   = a session with purchased == 1
  * Repeat buyer     = a buyer with >= 2 purchase visits (customers.purchase_visits >= 2)
  * Repeat revenue   = revenue from a buyer's 2nd, 3rd, ... purchase visit
  * Baseline window  = 1 Nov 2020 - 31 Jan 2021 (3 months, holiday-inflated)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent      # project root
DATA_DIR = ROOT_DIR / "data" / "raw"                    # customers / sessions / products / pages CSVs
DOCS_DIR = ROOT_DIR / "docs"
OUTPUT_DIR = ROOT_DIR / "outputs"

# ----- Project targets & guardrails (business inputs, not derived) ---------------
TARGET_REPEAT_SHARE = 0.15       # 12-month goal: repeat-visit revenue share
AOV_FLOOR = 68.60                # Guardrail 1
NEW_BUYER_FLOOR = 1470           # Guardrail 2 (new buyers / month)
ONE_TIME_RATE_TARGET = 0.85      # one-time-buyer share target (<=)
REPEAT_LTV_TARGET = 190.00
DATA_END = pd.Timestamp("2021-01-31")

# ----- Modelling assumptions (NOT in the data - stated openly) -------------------
ASSUMPTIONS = {
    "gross_margin": 0.50,            # data pack has no margins
    "crm_monthly_cost": 175.0,
    "creative_setup_cost": 1000.0,
    "coupon_pct": 0.10,              # lifecycle coupon (matches the 10% discount cap)
    "coupon_redemption_baseline": 0.50,  # share of *already-repeating* orders that also redeem a coupon (deadweight)
    "year1_ramp": (0.10, 0.40, 0.70, 1.00),  # share of target lift realised in each quarter of year 1
}

# Rule-based RFM segments (replace the old tertile scoring: reproducible & sums to 100%)
SEGMENT_ORDER = [
    "Champions (repeat, $200+)",
    "Loyal Repeaters (repeat, <$200)",
    "In-Window High-Value One-Timers",
    "In-Window Standard One-Timers",
    "Dormant One-Timers",
    "Lost One-Timers",
]
IN_WINDOW_DAYS = 14        # one-timer bought <= 14 days before data end -> still inside the re-engagement window
LOST_AFTER_DAYS = 60       # one-timer last bought > 60 days ago -> lost
HIGH_VALUE_USD = 75.0      # ~ AOV: one-timer whose spend >= $75
CHAMPION_USD = 200.0


# =============================================================================
# Loading & preparation
# =============================================================================
def load_raw(data_dir: Path | str = DATA_DIR):
    d = Path(data_dir)
    customers = pd.read_csv(d / "customers.csv", dtype={"user_id": str})
    sessions = pd.read_csv(d / "sessions.csv", dtype={"user_id": str})
    products = pd.read_csv(d / "products.csv")
    return customers, sessions, products


def prepare(customers: pd.DataFrame, sessions: pd.DataFrame):
    """Add datetimes, purchase sequence, gap_days; group placeholder channels as 'unknown'."""
    customers = customers.copy()
    sessions = sessions.copy()
    sessions["date"] = pd.to_datetime(sessions["date"])
    customers["first_order_dt"] = pd.to_datetime(customers["first_order"])
    customers["last_order_dt"] = pd.to_datetime(customers["last_order"])

    unk = {"<Other>": "unknown", "(data deleted)": "unknown"}
    sessions["first_touch_medium"] = sessions["first_touch_medium"].replace(unk)
    customers["first_touch_medium"] = customers["first_touch_medium"].replace(unk)

    purch = (
        sessions.loc[sessions["purchased"] == 1]
        .sort_values(["user_id", "date", "session_key"])
        .copy()
    )
    purch["purchase_seq"] = purch.groupby("user_id").cumcount() + 1
    sessions = sessions.merge(purch[["session_key", "purchase_seq"]], on="session_key", how="left")

    first_two = purch[purch["purchase_seq"].isin([1, 2])]
    piv = first_two.pivot(index="user_id", columns="purchase_seq", values="date").dropna()
    gap = (piv[2] - piv[1]).dt.days
    customers["gap_days"] = customers["user_id"].map(gap)
    return customers, sessions


def load_prepared(data_dir: Path | str = DATA_DIR):
    c, s, p = load_raw(data_dir)
    c, s = prepare(c, s)
    return c, s, p


# =============================================================================
# Headline baseline
# =============================================================================
def baseline(customers: pd.DataFrame, sessions: pd.DataFrame) -> dict:
    """All headline figures for a (possibly filtered) customers/sessions pair."""
    n_buyers = len(customers)
    n_repeat = int((customers["purchase_visits"] >= 2).sum())
    n_single = n_buyers - n_repeat

    total_rev = float(sessions["revenue_usd"].sum())
    total_orders = int(sessions["orders"].sum())
    rep = sessions[sessions["purchase_seq"] > 1]
    repeat_rev = float(rep["revenue_usd"].sum())
    repeat_orders = int(rep["orders"].sum())
    first_rev = total_rev - repeat_rev

    vt = sessions.groupby("visitor_type").agg(
        visits=("session_key", "count"), purchases=("purchased", "sum"), revenue=("revenue_usd", "sum")
    )
    for k in ("new", "returning"):
        if k not in vt.index:
            vt.loc[k] = 0
    vt["conv_pct"] = 100 * vt["purchases"] / vt["visits"].replace(0, np.nan)
    vt["rev_per_visit"] = vt["revenue"] / vt["visits"].replace(0, np.nan)

    months = customers.groupby(customers["first_order_dt"].dt.to_period("M")).size()
    gaps = customers["gap_days"].dropna()

    zero_rev_visits = int(((sessions["purchased"] == 1) & (sessions["revenue_usd"] == 0)).sum())
    pv = sessions[(sessions["purchased"] == 1) & (sessions["revenue_usd"] > 0)]

    return {
        "n_buyers": n_buyers,
        "n_single": n_single,
        "n_repeat": n_repeat,
        "pct_single": 100 * n_single / n_buyers if n_buyers else 0.0,
        "ltv_single": float(customers.loc[customers["purchase_visits"] == 1, "revenue_usd"].mean()),
        "ltv_repeat": float(customers.loc[customers["purchase_visits"] >= 2, "revenue_usd"].mean()),
        "total_rev": total_rev,
        "total_orders": total_orders,
        "first_rev": first_rev,
        "repeat_rev": repeat_rev,
        "repeat_orders": repeat_orders,
        "repeat_share_pct": 100 * repeat_rev / total_rev if total_rev else 0.0,
        "aov": total_rev / total_orders if total_orders else 0.0,
        "aov_ex_zero_rev": float(pv["revenue_usd"].sum() / pv["orders"].sum()) if len(pv) else 0.0,
        "zero_rev_purchase_visits": zero_rev_visits,
        "repeat_aov": repeat_rev / repeat_orders if repeat_orders else 0.0,
        "conv_new_pct": float(vt.loc["new", "conv_pct"]),
        "conv_ret_pct": float(vt.loc["returning", "conv_pct"]),
        "rpv_new": float(vt.loc["new", "rev_per_visit"]),
        "rpv_ret": float(vt.loc["returning", "rev_per_visit"]),
        "rev_new": float(vt.loc["new", "revenue"]),
        "rev_ret": float(vt.loc["returning", "revenue"]),
        "ret_rev_share_pct": 100 * float(vt.loc["returning", "revenue"]) / total_rev if total_rev else 0.0,
        "new_buyers_per_mo": float(months.mean()) if len(months) else 0.0,
        "repeat_buyers_per_mo": n_repeat / 3.0,
        "gap_n": int(len(gaps)),
        "gap_median": float(gaps.median()) if len(gaps) else float("nan"),
        "gap_p25": float(gaps.quantile(0.25)) if len(gaps) else float("nan"),
        "gap_p75": float(gaps.quantile(0.75)) if len(gaps) else float("nan"),
        "gap_le7": int((gaps <= 7).sum()),
        "gap_le14": int((gaps <= 14).sum()),
        "gap_gt30": int((gaps > 30).sum()),
        "gap_same_day": int((gaps == 0).sum()),
        "gap_median_excl_same_day": float(gaps[gaps >= 1].median()) if (gaps >= 1).any() else float("nan"),
    }


def monthly_repeat_buyers(sessions: pd.DataFrame) -> pd.DataFrame:
    """Distinct buyers making a 2nd+ purchase visit in each calendar month (true monthly North Star)."""
    rep = sessions[sessions["purchase_seq"] > 1].copy()
    rep["month"] = rep["date"].dt.to_period("M").astype(str)
    return (
        rep.groupby("month")
        .agg(repeat_buyers=("user_id", "nunique"), repeat_revenue=("revenue_usd", "sum"))
        .reset_index()
    )


# =============================================================================
# Censoring-aware repeat rates (the 3-month window truncates late buyers)
# =============================================================================
def mature_repeat_rate(sessions: pd.DataFrame, within_days: int) -> tuple[float, int]:
    """Share of first-time purchasers who bought again within `within_days`,
    counting only buyers whose full follow-up window fits inside the data."""
    p = sessions[sessions["purchase_seq"].isin([1, 2])]
    first = p[p["purchase_seq"] == 1].set_index("user_id")["date"]
    second = p[p["purchase_seq"] == 2].set_index("user_id")["date"]
    m = pd.DataFrame({"d1": first}).join(pd.DataFrame({"d2": second}))
    eligible = m[m["d1"] <= DATA_END - pd.Timedelta(days=within_days)]
    gap = (eligible["d2"] - eligible["d1"]).dt.days
    return float((gap <= within_days).mean()), int(len(eligible))


def cohort_repeat_rates(customers: pd.DataFrame) -> pd.DataFrame:
    """Repeat rate by month of first order - shows the right-censoring effect."""
    c = customers.copy()
    c["cohort"] = c["first_order_dt"].dt.to_period("M").astype(str)
    return (
        c.groupby("cohort")
        .agg(buyers=("user_id", "count"), repeaters=("purchase_visits", lambda x: int((x >= 2).sum())))
        .assign(repeat_rate_pct=lambda d: 100 * d["repeaters"] / d["buyers"])
        .reset_index()
    )


# =============================================================================
# Statistics helpers
# =============================================================================
def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    ph = k / n
    d = 1 + z * z / n
    centre = (ph + z * z / (2 * n)) / d
    half = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return (float(centre - half), float(centre + half))


def repeat_rate_by(customers: pd.DataFrame, col: str) -> pd.DataFrame:
    g = customers.assign(rep=customers["purchase_visits"] >= 2).groupby(col)["rep"].agg(["sum", "count"])
    g = g.rename(columns={"sum": "repeaters", "count": "buyers"})
    g["repeat_rate_pct"] = 100 * g["repeaters"] / g["buyers"]
    ci = g.apply(lambda r: wilson_ci(int(r["repeaters"]), int(r["buyers"])), axis=1)
    g["ci_low_pct"] = [100 * c[0] for c in ci]
    g["ci_high_pct"] = [100 * c[1] for c in ci]
    g["avg_revenue"] = customers.groupby(col)["revenue_usd"].mean()
    return g.reset_index()


def two_proportion_p(k1: int, n1: int, k2: int, n2: int) -> float:
    """Two-sided z-test p-value for equal proportions (no scipy dependency)."""
    from math import erf, sqrt

    p = (k1 + k2) / (n1 + n2)
    se = sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    z = abs(k1 / n1 - k2 / n2) / se
    return float(2 * (1 - 0.5 * (1 + erf(z / sqrt(2)))))


# =============================================================================
# RFM segmentation (rule-based, exhaustive, sums to 100%)
# =============================================================================
def assign_segment(row) -> str:
    if row["purchase_visits"] >= 2:
        return SEGMENT_ORDER[0] if row["revenue_usd"] >= CHAMPION_USD else SEGMENT_ORDER[1]
    if row["recency_days"] <= IN_WINDOW_DAYS:
        return SEGMENT_ORDER[2] if row["revenue_usd"] >= HIGH_VALUE_USD else SEGMENT_ORDER[3]
    if row["recency_days"] <= LOST_AFTER_DAYS:
        return SEGMENT_ORDER[4]
    return SEGMENT_ORDER[5]


ACTIONS = {
    SEGMENT_ORDER[0]: "VIP tier: early access to apparel drops, loyalty perks",
    SEGMENT_ORDER[1]: "Keep warm: replenishment / cross-category nudges, no discount needed",
    SEGMENT_ORDER[2]: "IMMEDIATE: Day 0-14 lifecycle + premium cross-sell (no coupon until Day 5)",
    SEGMENT_ORDER[3]: "IMMEDIATE: Day 0-14 lifecycle flow, threshold-based incentive",
    SEGMENT_ORDER[4]: "Win-back: minimum-spend voucher, holdout-tested",
    SEGMENT_ORDER[5]: "Seasonal win-back only (low expected return)",
}


def rfm_segments(customers: pd.DataFrame) -> pd.DataFrame:
    out = customers.copy()
    out["segment"] = out.apply(assign_segment, axis=1)
    return out


def segment_summary(customers: pd.DataFrame) -> pd.DataFrame:
    rfm = rfm_segments(customers)
    t = (
        rfm.groupby("segment")
        .agg(
            buyers=("user_id", "count"),
            avg_recency=("recency_days", "mean"),
            avg_spend=("revenue_usd", "mean"),
            total_revenue=("revenue_usd", "sum"),
        )
        .reindex(SEGMENT_ORDER)
        .dropna(how="all")
        .reset_index()
    )
    t["pct_buyers"] = 100 * t["buyers"] / max(len(rfm), 1)
    t["pct_revenue"] = 100 * t["total_revenue"] / max(rfm["revenue_usd"].sum(), 1)
    t["recommended_action"] = t["segment"].map(ACTIONS)
    return t


# =============================================================================
# Financial model (corrected share math, explicit assumptions)
# =============================================================================
def required_repeat_revenue(first_rev: float, target_share: float) -> float:
    """Repeat revenue R* such that R* / (first_rev + R*) = target_share, holding first-purchase revenue constant.

    NOTE: the original plan used target_share * current_total, which ignores that
    extra repeat revenue also enlarges the denominator and so understates the gap.
    """
    return target_share / (1 - target_share) * first_rev


def financial_model(b: dict, target_share: float = TARGET_REPEAT_SHARE, margin: float | None = None,
                    realization: float = 1.0, assumptions: dict | None = None) -> dict:
    a = {**ASSUMPTIONS, **(assumptions or {})}
    margin = a["gross_margin"] if margin is None else margin

    r_star = required_repeat_revenue(b["first_rev"], target_share)
    lift_full_q = max(0.0, r_star - b["repeat_rev"])          # quarterly run-rate lift needed for the target
    lift_q = lift_full_q * realization                         # lift actually delivered
    inc_orders_q = lift_q / b["repeat_aov"] if b["repeat_aov"] else 0.0

    tooling = a["crm_monthly_cost"] * 12 + a["creative_setup_cost"]
    ramp_q = float(sum(a["year1_ramp"]))                       # quarter-equivalents of full lift in year 1
    deadweight_per_q = a["coupon_pct"] * b["repeat_rev"] * a["coupon_redemption_baseline"]

    def annual(quarters_equiv: float) -> dict:
        rev = lift_q * quarters_equiv
        gp = rev * margin
        dead = deadweight_per_q * quarters_equiv
        net = gp - tooling - dead
        cost = tooling + dead
        return {"revenue": rev, "gross_profit": gp, "tooling": tooling, "coupon_deadweight": dead,
                "net_profit": net, "roi_pct": 100 * net / cost if cost else float("nan")}

    new_total_rev = b["total_rev"] + lift_q
    new_total_orders = b["total_orders"] + inc_orders_q
    return {
        "target_share": target_share,
        "required_repeat_rev_q": r_star,
        "baseline_repeat_rev_q": b["repeat_rev"],
        "lift_needed_q": lift_full_q,
        "lift_needed_pct": 100 * lift_full_q / b["repeat_rev"] if b["repeat_rev"] else float("nan"),
        "lift_q": lift_q,
        "achieved_share_pct": 100 * (b["repeat_rev"] + lift_q) / new_total_rev if new_total_rev else 0.0,
        "inc_orders_q": inc_orders_q,
        "repeat_aov": b["repeat_aov"],
        "target_repeat_buyers_per_mo": b["repeat_buyers_per_mo"] * r_star / b["repeat_rev"] if b["repeat_rev"] else 0.0,
        "blended_aov_after": new_total_rev / new_total_orders if new_total_orders else 0.0,
        "min_repeat_aov_for_guardrail": AOV_FLOOR,
        "exit_run_rate": annual(4.0),          # target quarter x 4 (upper bound: holiday baseline)
        "year1_ramped": annual(ramp_q),        # realistic first-year delivery
        "ramp_quarter_equivalents": ramp_q,
    }


def legacy_financial_claims() -> dict:
    """The figures originally published in README/ARCHITECTURE (kept only to show what changed)."""
    return {"incremental_rev_q": 22171, "net_profit_annual": 41242, "roi_pct": 1330, "north_star_target": 212,
            "repeat_aov_assumed": 80.0, "incremental_orders_q": 277}
