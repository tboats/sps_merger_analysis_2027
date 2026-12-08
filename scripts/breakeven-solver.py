#!/usr/bin/env python3
"""
Break-Even Decision Threshold Solver.

Solves backward for the exact conditions separating a net-positive merger from a
net-negative merger:
  1. Max post-merger attrition % before split classrooms return in Year 2 (WSS cliff)
  2. Max post-merger attrition % before Assistant Principal FTE drops below 0.5 or 1.0
  3. Min PBL / specialized-program retention rate needed for QAE option cohort to break even
  4. Min split-classroom effect size (SD/yr) required for 5-year aggregate academic net > 0
  5. Max attrition % (and district-exit share) before 5-year Net Fiscal Savings turn negative
"""

from __future__ import annotations

import importlib.util
import pathlib
import sys
from typing import Any

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent


def _load_module(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


acad = _load_module("academic_model", "academic-model.py")
oper = _load_module("operational_model", "operational-model.py")


def solve_qae_john_hay_breakevens(
    qae_school: dict[str, Any],
    jh_school: dict[str, Any],
    baseline_dec7: dict[str, Any],
    lit: dict[str, Any],
    wss: dict[str, Any],
    site: str,  # "qae" or "john_hay"
) -> dict[str, Any]:
    """Solve exact break-even thresholds for Merge at QAE or Merge at John Hay."""
    receiving = qae_school if site == "qae" else jh_school
    displaced = [jh_school] if site == "qae" else [qae_school]

    # 1. Attrition cliff: finest 0.5% grid from 0% to 35%
    attr_split_return = None
    attr_ap_drop_below_1 = None
    attr_ap_drop_below_0_5 = None
    attr_fiscal_negative = None

    for step in range(0, 71):
        a = round(step * 0.005, 4)
        lb = oper.evaluate_qae_john_hay_ledger_b(qae_school, jh_school, baseline_dec7, wss, site, a)
        if attr_split_return is None and lb["wss_year2_cliff"]["year2_split_classrooms"] > 0:
            attr_split_return = a
        if attr_ap_drop_below_1 is None and lb["wss_year2_cliff"]["assistant_principal_fte"] < 1.0:
            attr_ap_drop_below_1 = a
        if attr_ap_drop_below_0_5 is None and lb["wss_year2_cliff"]["assistant_principal_fte"] < 0.5:
            attr_ap_drop_below_0_5 = a
        if attr_fiscal_negative is None and lb["fiscal_5yr"]["net_5yr_fiscal_savings_usd"] < 0:
            attr_fiscal_negative = a

    # 2. Solve minimum split-class effect size (SD/yr) for 5-year aggregate academic net >= 0 at 10% attrition
    base_p = acad._extract_param_dict(lit, "base")
    lb_10 = oper.evaluate_qae_john_hay_ledger_b(qae_school, jh_school, baseline_dec7, wss, site, 0.10)
    splits_ret_share_10 = min(1.0, lb_10["wss_year2_cliff"]["year2_split_classrooms"] / 7.0)

    def agg_net_at_split_gain(split_sd: float, pbl_ret: float = 0.55, attrition: float = 0.10) -> float:
        p = dict(base_p)
        p["split_gain"] = split_sd
        lb_a = oper.evaluate_qae_john_hay_ledger_b(qae_school, jh_school, baseline_dec7, wss, site, attrition)
        s_ret = min(1.0, lb_a["wss_year2_cliff"]["year2_split_classrooms"] / 7.0)
        cfg = acad.MergerAcademicConfig(
            scenario_name=f"merge_at_{site}",
            receiving_school=receiving,
            displaced_schools=displaced,
            attrition_rate=attrition,
            pbl_retention_rate=pbl_ret,
            splits_return_in_year2_share=s_ret,
            wraparound_mitigated=False,
        )
        return acad._evaluate_given_params(cfg, lit, p)["aggregate_cumulative_5yr_sd"]

    # Binary search for break-even split_gain in [0.0, 0.30] at 0% and 10% attrition
    def bisect_split_gain(attrition: float, pbl_ret: float = 0.55) -> float | None:
        lo, hi = 0.0, 0.30
        if agg_net_at_split_gain(lo, pbl_ret, attrition) >= 0:
            return 0.0
        if agg_net_at_split_gain(hi, pbl_ret, attrition) < 0:
            return None
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if agg_net_at_split_gain(mid, pbl_ret, attrition) >= 0:
                hi = mid
            else:
                lo = mid
        return round(hi, 4)

    # 3. Minimum PBL retention rate for QAE option cohort to break even (at 0% and 10% attrition, base params)
    def bisect_pbl_retention_for_option_cohort(attrition: float) -> float | None:
        lb_a = oper.evaluate_qae_john_hay_ledger_b(qae_school, jh_school, baseline_dec7, wss, site, attrition)
        s_ret = min(1.0, lb_a["wss_year2_cliff"]["year2_split_classrooms"] / 7.0)

        def opt_net(pbl_ret: float) -> float:
            cfg = acad.MergerAcademicConfig(
                scenario_name=f"merge_at_{site}",
                receiving_school=receiving,
                displaced_schools=displaced,
                attrition_rate=attrition,
                pbl_retention_rate=pbl_ret,
                splits_return_in_year2_share=s_ret,
            )
            return acad._evaluate_given_params(cfg, lit, base_p)["cohorts"]["option_pbl_or_k8"]["cumulative_5yr_sd"]

        if opt_net(0.0) >= 0:
            return 0.0
        if opt_net(1.0) < 0:
            return None  # Even 100% PBL retention cannot offset displacement/spillover shock
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if opt_net(mid) >= 0:
                hi = mid
            else:
                lo = mid
        return round(hi, 4)

    # 4. Max attrition % for 5-year aggregate academic net >= 0 under Base (with full PBL protection vs unprotected)
    def max_attrition_for_agg_positive(pbl_ret: float, mode: str = "base") -> float | None:
        p = acad._extract_param_dict(lit, mode)
        last_pos = None
        for step in range(0, 61):
            a = round(step * 0.005, 4)
            lb_a = oper.evaluate_qae_john_hay_ledger_b(qae_school, jh_school, baseline_dec7, wss, site, a)
            s_ret = min(1.0, lb_a["wss_year2_cliff"]["year2_split_classrooms"] / 7.0)
            cfg = acad.MergerAcademicConfig(
                scenario_name=f"merge_at_{site}",
                receiving_school=receiving,
                displaced_schools=displaced,
                attrition_rate=a,
                pbl_retention_rate=pbl_ret,
                splits_return_in_year2_share=s_ret,
                wraparound_mitigated=(pbl_ret >= 0.9),
            )
            val = acad._evaluate_given_params(cfg, lit, p)["aggregate_cumulative_5yr_sd"]
            if val >= 0:
                last_pos = a
        return last_pos

    return {
        "site": site,
        "wss_cliff_attrition_thresholds": {
            "split_classes_return_at_attrition_pct": attr_split_return,
            "ap_drops_below_1_0_fte_at_attrition_pct": attr_ap_drop_below_1,
            "ap_drops_below_0_5_fte_at_attrition_pct": attr_ap_drop_below_0_5,
        },
        "fiscal_5yr_breakeven_attrition_pct": attr_fiscal_negative,
        "academic_breakeven_split_gain_sd_at_0pct_attrition": bisect_split_gain(0.0, pbl_ret=0.55),
        "academic_breakeven_split_gain_sd_at_10pct_attrition": bisect_split_gain(0.10, pbl_ret=0.55),
        "academic_breakeven_split_gain_sd_if_pbl_protected_10pct": bisect_split_gain(0.10, pbl_ret=0.95),
        "min_pbl_retention_for_option_cohort_breakeven_0pct": bisect_pbl_retention_for_option_cohort(0.0),
        "min_pbl_retention_for_option_cohort_breakeven_10pct": bisect_pbl_retention_for_option_cohort(0.10),
        "max_attrition_for_agg_academic_positive_base_unprotected": max_attrition_for_agg_positive(0.55, "base"),
        "max_attrition_for_agg_academic_positive_base_protected": max_attrition_for_agg_positive(0.95, "base"),
        "max_attrition_for_agg_academic_positive_steelman": max_attrition_for_agg_positive(0.95, "steelman"),
        "splits_return_share_at_10pct_attrition": round(splits_ret_share_10, 4),
    }


if __name__ == "__main__":
    print("Break-even solver (breakeven-solver.py) loaded successfully.")
