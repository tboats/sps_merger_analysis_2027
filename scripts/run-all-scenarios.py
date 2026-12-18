#!/usr/bin/env python3
"""
Phase 3 Production Runner: Execute Tier 1 (QAE + John Hay 3-scenario deep-dive)
and Tier 2 (Districtwide 10 Groupings / 21 Schools aggregate) simulations, plus
2D break-even decision frontier grids.

Outputs: `data/model-outputs.json`
"""

from __future__ import annotations

import importlib.util
import json
import pathlib
import sys
from typing import Any

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SCRIPTS_DIR = BASE_DIR / "scripts"
OUTPUT_PATH = DATA_DIR / "model-outputs.json"


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


acad = _load("academic_model", "academic-model.py")
oper = _load("operational_model", "operational-model.py")
brke = _load("breakeven_solver", "breakeven-solver.py")

ATTRITION_GRID = [0.00, 0.05, 0.10, 0.15, 0.20]


def pick_district_receiving_school(grouping: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """
    Determine baseline receiving vs. displaced school(s) for each district grouping.
    - G01 (QAE / John Hay): SPS initial facility lean points to QAE (also modeled at John Hay in Tier 1).
    - G06 (Orca K-8 / MLK Jr. / Mercer MS): MLK Jr. receives K-5, Mercer receives 6-8; Orca K-8 is displaced.
    - All other 2-school pairs: larger enrollment school treated as baseline receiving campus.
    """
    gid = grouping["grouping_id"]
    schools = grouping["schools"]
    if gid == 1:
        recv = next(s for s in schools if "Queen Anne" in s["ospi_name"])
        disp = [s for s in schools if s is not recv]
        return recv, disp
    if gid == 6:
        recv = next(s for s in schools if "Martin Luther King" in s["ospi_name"])
        disp = [s for s in schools if s is not recv]
        return recv, disp
    # Larger K-5 / total enrollment school receives smaller school
    ordered = sorted(schools, key=lambda s: s["demographics"]["all_students_ospi_2025_26"], reverse=True)
    return ordered[0], ordered[1:]


def main() -> None:
    lit = acad.load_literature()
    wss = oper.load_wss()
    baseline = json.loads((DATA_DIR / "baseline-dec7-sps.json").read_text(encoding="utf-8"))
    schools21 = json.loads((DATA_DIR / "sps-schools-21.json").read_text(encoding="utf-8"))

    g1_schools = schools21["groupings"][0]["schools"]
    jh = next(s for s in g1_schools if "John Hay" in s["ospi_name"])
    qae = next(s for s in g1_schools if "Queen Anne" in s["ospi_name"])

    # =========================================================================
    # TIER 1: QAE + JOHN HAY DEEP-DIVE (3 Scenarios x 5 Attrition Levels)
    # =========================================================================
    qae_jh_runs: dict[str, Any] = {
        "status_quo": {},
        "merge_at_qae_unprotected": {},
        "merge_at_qae_protected": {},
        "merge_at_john_hay_unprotected": {},
        "merge_at_john_hay_protected": {},
    }

    sq_cfg = acad.MergerAcademicConfig("status_quo", qae, [jh])
    qae_jh_runs["status_quo"]["0.0"] = {
        "ledger_a": acad.simulate_academic_scenario(sq_cfg, lit, n_draws=10000, seed=20261207),
        "ledger_b": oper.evaluate_qae_john_hay_ledger_b(qae, jh, baseline, wss, "qae", 0.0),
    }

    scenario_defs = [
        ("merge_at_qae_unprotected", "qae", qae, [jh], 0.55, False),
        ("merge_at_qae_protected", "qae", qae, [jh], 0.95, True),
        ("merge_at_john_hay_unprotected", "john_hay", jh, [qae], 0.45, False),
        ("merge_at_john_hay_protected", "john_hay", jh, [qae], 0.95, True),
    ]

    for key, site, recv, disp, pbl_ret, wrap_mit in scenario_defs:
        for a in ATTRITION_GRID:
            lb = oper.evaluate_qae_john_hay_ledger_b(qae, jh, baseline, wss, site, a)
            splits_ret_share = min(1.0, lb["wss_year2_cliff"]["year2_split_classrooms"] / 7.0)
            sing_ret_share = min(1.0, lb["wss_year2_cliff"]["year2_singleton_grades"] / 4.0)
            cfg = acad.MergerAcademicConfig(
                scenario_name=key,
                receiving_school=recv,
                displaced_schools=disp,
                attrition_rate=a,
                pbl_retention_rate=pbl_ret,
                splits_return_in_year2_share=splits_ret_share,
                singletons_return_in_year2_share=sing_ret_share,
                wraparound_mitigated=wrap_mit,
            )
            la = acad.simulate_academic_scenario(cfg, lit, n_draws=10000, seed=20261207)
            qae_jh_runs[key][str(a)] = {"ledger_a": la, "ledger_b": lb}

    # Exact break-even thresholds for both Queen Anne sites
    be_qae = brke.solve_qae_john_hay_breakevens(qae, jh, baseline, lit, wss, "qae")
    be_jh = brke.solve_qae_john_hay_breakevens(qae, jh, baseline, lit, wss, "john_hay")

    # =========================================================================
    # SKEPTIC'S ASSUMPTION LADDER (PRIMARY SCENARIO: MERGE AT QAE, 10% ATTR)
    # Explicitly peels off each negative assumption one-by-one to show exactly
    # what drives the negative base estimate and where it flips positive.
    # =========================================================================
    base_p = acad._extract_param_dict(lit, "base")
    steel_p = acad._extract_param_dict(lit, "steelman")
    lb_qae_10 = qae_jh_runs["merge_at_qae_unprotected"]["0.1"]["ledger_b"]
    s_ret_10 = min(1.0, lb_qae_10["wss_year2_cliff"]["year2_split_classrooms"] / 7.0)

    def run_ladder_step(
        step_id: str,
        label: str,
        assumptions_changed: str,
        p_override: dict[str, float],
        pbl_ret: float,
        wrap_mit: bool,
        splits_ret: float = s_ret_10,
        site: str = "qae",
    ) -> dict[str, Any]:
        p = dict(base_p)
        p.update(p_override)
        recv = qae if site == "qae" else jh
        disp = [jh] if site == "qae" else [qae]
        cfg = acad.MergerAcademicConfig(
            scenario_name=f"merge_at_{site}_ladder",
            receiving_school=recv,
            displaced_schools=disp,
            attrition_rate=0.10,
            pbl_retention_rate=pbl_ret,
            splits_return_in_year2_share=splits_ret,
            wraparound_mitigated=wrap_mit,
        )
        res = acad._evaluate_given_params(cfg, lit, p)
        return {
            "step_id": step_id,
            "label": label,
            "assumptions_changed": assumptions_changed,
            "aggregate_5yr_sd": res["aggregate_cumulative_5yr_sd"],
            "aggregate_5yr_months": res["aggregate_cumulative_5yr_months"],
            "components_5yr_sd": res["components_5yr_sd"],
            "components_5yr_months": {
                k: acad.sd_to_months(v, lit) for k, v in res["components_5yr_sd"].items()
            },
            "cohorts_5yr_months": {
                ck: cv["cumulative_5yr_months"] for ck, cv in res["cohorts"].items()
            },
        }

    assumption_ladder_qae = [
        run_ladder_step(
            "L0_base_unprotected",
            "0. Base Case (Unprotected)",
            "All 5 negative literature mechanisms active; 55% PBL retention; unmitigated wraparound",
            {},
            pbl_ret=0.55,
            wrap_mit=False,
        ),
        run_ladder_step(
            "L1_qa_no_layoffs_pbl_wrap",
            "1. + Q&A No-Layoffs / QAE Site (PBL 90% & Funded Wraparound)",
            "Merger housed at QAE with no teacher layoffs (8-10% natural attrition only) -> 90% PBL continuity; wraparound retrofits funded",
            {},
            pbl_ret=0.90,
            wrap_mit=True,
        ),
        run_ladder_step(
            "L2_zero_sped_size_drag",
            "2. + Skeptical of NC SpEd Cohort-Size Drag (= 0)",
            "Assume pooling SpEd Focus/Extended Resource staff fully offsets Gershenson & Langbein (2015) school-size penalty",
            {"sped_size_slope": 0.0},
            pbl_ret=0.90,
            wrap_mit=True,
        ),
        run_ladder_step(
            "L3_smooth_qa_transition",
            "3. + Smooth Queen Anne Transition (Low Closure Shock)",
            "Replace Chicago-style closure trauma (-0.075 SD) with mild planned-merger shock (-0.025 SD displaced, -0.005 SD receiving, 1.05x subgroup mult)",
            {
                "sped_size_slope": 0.0,
                "disp_shock": -0.025,
                "recv_spill": -0.005,
                "sped_mult": 1.05,
                "li_mult": 1.05,
            },
            pbl_ret=0.90,
            wrap_mit=True,
        ),
        run_ladder_step(
            "L4_smooth_plus_wss_floor",
            "4. + Binding Year 2 WSS Floor (0 Splits Return)",
            "Same smooth transition + board guarantees 0 splits return in Year 2 even at 10% attrition",
            {
                "sped_size_slope": 0.0,
                "disp_shock": -0.025,
                "recv_spill": -0.005,
                "sped_mult": 1.05,
                "li_mult": 1.05,
            },
            pbl_ret=0.90,
            wrap_mit=True,
            splits_ret=0.0,
        ),
        run_ladder_step(
            "L5_full_steelman",
            "5. Full Steelman (Best-Case Split & PLC Gains)",
            "Smooth transition + upper-bound US split gain (+0.10 SD/yr) & PLC gain (+0.065 SD/yr) + 0 splits return",
            {
                "split_gain": steel_p["split_gain"],
                "plc_gain": steel_p["plc_gain"],
                "sped_size_slope": steel_p["sped_size_slope"],
                "disp_shock": steel_p["disp_shock"],
                "recv_spill": steel_p["recv_spill"],
                "sped_mult": steel_p["sped_mult"],
                "li_mult": steel_p["li_mult"],
                "option_dilution": steel_p["option_dilution"],
            },
            pbl_ret=0.95,
            wrap_mit=True,
            splits_ret=0.0,
        ),
    ]

    assumption_ladder_john_hay = [
        run_ladder_step(
            "L0_base_unprotected",
            "0. Base Case (Unprotected at John Hay)",
            "All negative mechanisms active; QAE displaced to John Hay with 45% PBL retention (no binding MOA)",
            {},
            pbl_ret=0.45,
            wrap_mit=False,
            site="john_hay",
        ),
        run_ladder_step(
            "L1_qa_no_layoffs_pbl_moa",
            "1. + No Teacher Layoffs & 90% PBL MOA",
            "No teacher layoffs (8-10%/yr natural attrition) + written MOA retaining 90% of QAE PBL faculty at John Hay",
            {},
            pbl_ret=0.90,
            wrap_mit=True,
            site="john_hay",
        ),
        run_ladder_step(
            "L2_zero_sped_size_drag",
            "2. + Skeptical of NC SpEd Cohort-Size Drag (= 0)",
            "Assume pooling SpEd Focus/Extended Resource teams at John Hay fully offsets Gershenson & Langbein (2015) size penalty",
            {"sped_size_slope": 0.0},
            pbl_ret=0.90,
            wrap_mit=True,
            site="john_hay",
        ),
        run_ladder_step(
            "L3_smooth_qa_transition",
            "3. + Smooth Queen Anne Transition (Low Closure Shock)",
            "Replace Chicago-style closure trauma (-0.075 SD) with mild planned-merger shock (-0.025 SD displaced, -0.005 SD receiving, 1.05x subgroup mult)",
            {
                "sped_size_slope": 0.0,
                "disp_shock": -0.025,
                "recv_spill": -0.005,
                "sped_mult": 1.05,
                "li_mult": 1.05,
            },
            pbl_ret=0.90,
            wrap_mit=True,
            site="john_hay",
        ),
        run_ladder_step(
            "L4_smooth_plus_wss_floor",
            "4. + Binding Year 2 WSS Floor (0 Splits Return)",
            "Same smooth transition + board guarantees 0 splits return in Year 2 even at 10% attrition",
            {
                "sped_size_slope": 0.0,
                "disp_shock": -0.025,
                "recv_spill": -0.005,
                "sped_mult": 1.05,
                "li_mult": 1.05,
            },
            pbl_ret=0.90,
            wrap_mit=True,
            splits_ret=0.0,
            site="john_hay",
        ),
        run_ladder_step(
            "L5_full_steelman",
            "5. Full Steelman (Best-Case Split & PLC Gains)",
            "Smooth transition + upper-bound US split gain (+0.10 SD/yr) & PLC gain (+0.065 SD/yr) + 0 splits return",
            {
                "split_gain": steel_p["split_gain"],
                "plc_gain": steel_p["plc_gain"],
                "sped_size_slope": steel_p["sped_size_slope"],
                "disp_shock": steel_p["disp_shock"],
                "recv_spill": steel_p["recv_spill"],
                "sped_mult": steel_p["sped_mult"],
                "li_mult": steel_p["li_mult"],
                "option_dilution": steel_p["option_dilution"],
            },
            pbl_ret=0.95,
            wrap_mit=True,
            splits_ret=0.0,
            site="john_hay",
        ),
    ]

    # 2D Decision Frontier Grid (Attrition % vs Split-Class Effect Size SD) for Merge at QAE & John Hay
    frontier_attr = [0.0, 0.025, 0.05, 0.075, 0.10, 0.125, 0.15, 0.175, 0.20]
    frontier_split_sd = [0.00, 0.02, 0.035, 0.05, 0.07, 0.09, 0.11, 0.13]
    base_p = acad._extract_param_dict(lit, "base")

    frontier_grids = {}
    for site_label, site, recv, disp, pbl_ret in [
        ("merge_at_qae_unprotected", "qae", qae, [jh], 0.55),
        ("merge_at_john_hay_protected", "john_hay", jh, [qae], 0.95),
    ]:
        grid = []
        for s_sd in frontier_split_sd:
            row = []
            for a in frontier_attr:
                lb_a = oper.evaluate_qae_john_hay_ledger_b(qae, jh, baseline, wss, site, a)
                s_ret = min(1.0, lb_a["wss_year2_cliff"]["year2_split_classrooms"] / 7.0)
                p_mod = dict(base_p)
                p_mod["split_gain"] = s_sd
                cfg = acad.MergerAcademicConfig(
                    scenario_name=site_label,
                    receiving_school=recv,
                    displaced_schools=disp,
                    attrition_rate=a,
                    pbl_retention_rate=pbl_ret,
                    splits_return_in_year2_share=s_ret,
                    wraparound_mitigated=(pbl_ret >= 0.9),
                )
                net_months = acad._evaluate_given_params(cfg, lit, p_mod)["aggregate_cumulative_5yr_months"]
                row.append(net_months)
            grid.append(row)
        frontier_grids[site_label] = {
            "attrition_axis": frontier_attr,
            "split_gain_sd_axis": frontier_split_sd,
            "net_5yr_months_matrix": grid,
        }

    # =========================================================================
    # TIER 2: DISTRICTWIDE AGGREGATE ACROSS ALL 10 GROUPINGS (21 SCHOOLS)
    # =========================================================================
    district_groupings = []
    agg_totals_by_attr: dict[str, dict[str, Any]] = {}

    for a in [0.0, 0.10, 0.20]:
        agg_totals_by_attr[str(a)] = {
            "total_students_modeled": 0,
            "weighted_base_5yr_sd_sum": 0.0,
            "weighted_steelman_5yr_sd_sum": 0.0,
            "weighted_p10_5yr_sd_sum": 0.0,
            "weighted_p90_5yr_sd_sum": 0.0,
            "weighted_sped_5yr_sd_sum": 0.0,
            "total_sped_students": 0.0,
            "weighted_li_5yr_sd_sum": 0.0,
            "total_li_students": 0.0,
            "total_net_5yr_fiscal_usd": 0,
            "total_net_5yr_fiscal_with_lease_usd": 0,
            "groupings_net_positive_base": 0,
            "groupings_net_positive_steelman": 0,
        }

    for grp in schools21["groupings"]:
        recv, disp = pick_district_receiving_school(grp)
        # Combined K-5 grade counts for WSS Year 2 simulation
        comb_grades: dict[str, int] = {g: 0 for g in oper.GRADE_KEYS_K5}
        for s in grp["schools"]:
            if s["role"] == "neighborhood_receiving_6_8":
                continue
            for g in oper.GRADE_KEYS_K5:
                comb_grades[g] += int(s["grade_counts_ospi_2025_26"].get(g, 0))

        # Baseline splits/singletons across grouping
        base_splits = sum(
            (
                s["classroom_structure"]["observed_split_classrooms_dec7"]
                if s["classroom_structure"]["observed_split_classrooms_dec7"] is not None
                else s["classroom_structure"]["estimated_split_classrooms_k5"]
            )
            for s in grp["schools"]
            if s["role"] != "neighborhood_receiving_6_8"
        )
        base_sings = sum(
            (
                s["classroom_structure"]["observed_singleton_grades_dec7"]
                if s["classroom_structure"]["observed_singleton_grades_dec7"] is not None
                else s["classroom_structure"]["estimated_singleton_grades_k5"]
            )
            for s in grp["schools"]
            if s["role"] != "neighborhood_receiving_6_8"
        )

        # Demographic totals for grouping (excluding Mercer MS 851 receiving students)
        modeled_schools = [s for s in grp["schools"] if s["role"] != "neighborhood_receiving_6_8"]
        grp_n = sum(
            (
                s["dec7_handout_details"]["enrollment_k5"]
                if s.get("dec7_handout_details")
                else s["demographics"]["all_students_ospi_2025_26"]
            )
            for s in modeled_schools
        )
        grp_sped_n = sum(
            (
                s["dec7_handout_details"]["enrollment_k5"]
                if s.get("dec7_handout_details")
                else s["demographics"]["all_students_ospi_2025_26"]
            )
            * float(s["demographics"]["sped_pct"] or 0.0)
            for s in modeled_schools
        )
        grp_li_n = sum(
            (
                s["dec7_handout_details"]["enrollment_k5"]
                if s.get("dec7_handout_details")
                else s["demographics"]["all_students_ospi_2025_26"]
            )
            * float(s["demographics"]["low_income_pct"] or 0.0)
            for s in modeled_schools
        )
        grp_mv_n = sum(int(s["demographics"]["homeless_mckinney_vento_count"] or 0) for s in modeled_schools)
        grp_ell_n = sum(int(s["demographics"]["ell_count"] or 0) for s in modeled_schools)

        grp_results_by_attr = {}
        for a in [0.0, 0.10, 0.20]:
            wss_y2 = oper.simulate_wss_year2_staffing(
                comb_grades, a, wss, sped_pct=grp_sped_n / max(1, grp_n), ell_pct=grp_ell_n / max(1, grp_n)
            )
            s_ret = min(1.0, wss_y2["year2_split_classrooms"] / max(1, base_splits)) if base_splits > 0 else 0.0
            sing_ret = min(1.0, wss_y2["year2_singleton_grades"] / max(1, base_sings)) if base_sings > 0 else 0.0

            cfg = acad.MergerAcademicConfig(
                scenario_name=f"grouping_{grp['grouping_id']:02d}",
                receiving_school=recv,
                displaced_schools=disp,
                attrition_rate=a,
                pbl_retention_rate=0.55,
                splits_return_in_year2_share=s_ret,
                singletons_return_in_year2_share=sing_ret,
                wraparound_mitigated=False,
            )
            la = acad.simulate_academic_scenario(cfg, lit, n_draws=10000, seed=20261207 + grp["grouping_id"])

            # Fiscal savings: note Orca K-8 closes 1 building (Orca) and distributes to MLK + Mercer
            site_tag = "qae" if grp["grouping_id"] == 1 else "generic"
            fisc = oper.simulate_5yr_fiscal_ledger(site_tag, grp_n, a, wss)

            grp_results_by_attr[str(a)] = {
                "base_5yr_sd": la["base"]["aggregate_cumulative_5yr_sd"],
                "base_5yr_months": la["base"]["aggregate_cumulative_5yr_months"],
                "steelman_5yr_sd": la["steelman"]["aggregate_cumulative_5yr_sd"],
                "steelman_5yr_months": la["steelman"]["aggregate_cumulative_5yr_months"],
                "mc_p10_5yr_months": la["monte_carlo"]["p10_5yr_months"],
                "mc_p50_5yr_months": la["monte_carlo"]["p50_5yr_months"],
                "mc_p90_5yr_months": la["monte_carlo"]["p90_5yr_months"],
                "prob_net_positive": la["monte_carlo"]["prob_net_positive"],
                "cohorts_5yr_months": {
                    ck: cv["cumulative_5yr_months"] for ck, cv in la["base"]["cohorts"].items()
                },
                "year2_splits_returned": wss_y2["year2_split_classrooms"],
                "year2_ap_fte": wss_y2["assistant_principal_fte"],
                "net_5yr_fiscal_savings_usd": fisc["net_5yr_fiscal_savings_usd"],
            }

            # Accumulate districtwide weighted totals
            acc = agg_totals_by_attr[str(a)]
            n_mod = la["base"]["total_students_modeled"]
            acc["total_students_modeled"] += n_mod
            acc["weighted_base_5yr_sd_sum"] += n_mod * la["base"]["aggregate_cumulative_5yr_sd"]
            acc["weighted_steelman_5yr_sd_sum"] += n_mod * la["steelman"]["aggregate_cumulative_5yr_sd"]
            acc["weighted_p10_5yr_sd_sum"] += n_mod * la["monte_carlo"]["p10_5yr_sd"]
            acc["weighted_p90_5yr_sd_sum"] += n_mod * la["monte_carlo"]["p90_5yr_sd"]
            acc["weighted_sped_5yr_sd_sum"] += grp_sped_n * la["base"]["cohorts"]["sped_spp"]["cumulative_5yr_sd"]
            acc["total_sped_students"] += grp_sped_n
            acc["weighted_li_5yr_sd_sum"] += grp_li_n * la["base"]["cohorts"]["low_income_mckinney_ell"]["cumulative_5yr_sd"]
            acc["total_li_students"] += grp_li_n
            acc["total_net_5yr_fiscal_usd"] += fisc["net_5yr_fiscal_savings_usd"]
            acc["total_net_5yr_fiscal_with_lease_usd"] += fisc["net_5yr_fiscal_savings_with_lease_usd"]
            if la["base"]["aggregate_cumulative_5yr_sd"] > 0:
                acc["groupings_net_positive_base"] += 1
            if la["steelman"]["aggregate_cumulative_5yr_sd"] > 0:
                acc["groupings_net_positive_steelman"] += 1

        district_groupings.append(
            {
                "grouping_id": grp["grouping_id"],
                "name": grp["name"],
                "region": grp["region"],
                "option_or_k8_affected": grp["option_or_k8_affected"],
                "baseline_receiving_school": recv["ospi_name"],
                "baseline_displaced_schools": [d["ospi_name"] for d in disp],
                "modeled_students": grp_n,
                "sped_pct": round(grp_sped_n / max(1, grp_n), 4),
                "low_income_pct": round(grp_li_n / max(1, grp_n), 4),
                "ell_pct": round(grp_ell_n / max(1, grp_n), 4),
                "mckinney_vento_count": grp_mv_n,
                "baseline_splits_k5": base_splits,
                "baseline_singletons_k5": base_sings,
                "results_by_attrition": grp_results_by_attr,
            }
        )

    # Finalize districtwide averages
    district_aggregate = {}
    for a_str, acc in agg_totals_by_attr.items():
        n = max(1, acc["total_students_modeled"])
        base_sd = round(acc["weighted_base_5yr_sd_sum"] / n, 5)
        st_sd = round(acc["weighted_steelman_5yr_sd_sum"] / n, 5)
        p10_sd = round(acc["weighted_p10_5yr_sd_sum"] / n, 5)
        p90_sd = round(acc["weighted_p90_5yr_sd_sum"] / n, 5)
        sped_sd = round(acc["weighted_sped_5yr_sd_sum"] / max(1.0, acc["total_sped_students"]), 5)
        li_sd = round(acc["weighted_li_5yr_sd_sum"] / max(1.0, acc["total_li_students"]), 5)
        district_aggregate[a_str] = {
            "total_students_modeled": n,
            "weighted_base_5yr_sd": base_sd,
            "weighted_base_5yr_months": acad.sd_to_months(base_sd, lit),
            "weighted_steelman_5yr_sd": st_sd,
            "weighted_steelman_5yr_months": acad.sd_to_months(st_sd, lit),
            "weighted_p10_5yr_months": acad.sd_to_months(p10_sd, lit),
            "weighted_p90_5yr_months": acad.sd_to_months(p90_sd, lit),
            "weighted_sped_cohort_5yr_months": acad.sd_to_months(sped_sd, lit),
            "weighted_low_income_cohort_5yr_months": acad.sd_to_months(li_sd, lit),
            "total_net_5yr_fiscal_savings_10_groupings_usd": acc["total_net_5yr_fiscal_usd"],
            "total_net_5yr_fiscal_savings_with_lease_10_groupings_usd": acc["total_net_5yr_fiscal_with_lease_usd"],
            "groupings_net_positive_base": acc["groupings_net_positive_base"],
            "groupings_net_positive_steelman": acc["groupings_net_positive_steelman"],
        }

    output = {
        "metadata": {
            "version": "0.3.0",
            "generated": "2026-12-17",
            "monte_carlo_draws": 10000,
            "rng_seed": 20261207,
            "attrition_grid": ATTRITION_GRID,
            "qa_session_updates": [
                "Dec 16, 2026 Board Proposal: Superintendent proposed merging QAE into John Hay (reversing earlier QAE lean)",
                "No teachers lose jobs; excess absorbed via 8-10%/yr natural attrition (non-backfill)",
                "Buildings retained (not sold) and potentially leased to community orgs or Seattle Public Library"
            ],
        },
        "qae_john_hay": {
            "scenarios": qae_jh_runs,
            "assumption_ladder_merge_at_john_hay_10pct": assumption_ladder_john_hay,
            "assumption_ladder_merge_at_qae_10pct": assumption_ladder_qae,
            "breakeven_thresholds": {
                "merge_at_qae": be_qae,
                "merge_at_john_hay": be_jh,
            },
            "decision_frontier_grids": frontier_grids,
        },
        "districtwide_10_groupings": {
            "aggregate_by_attrition": district_aggregate,
            "groupings": district_groupings,
        },
    }

    OUTPUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"Saved full simulation outputs to {OUTPUT_PATH}\n")

    # Print crisp audit summary
    print("=== TIER 1: QAE + JOHN HAY HEADLINE (10% ATTRITION) ===")
    for k in ["merge_at_qae_unprotected", "merge_at_qae_protected", "merge_at_john_hay_unprotected", "merge_at_john_hay_protected"]:
        la = qae_jh_runs[k]["0.1"]["ledger_a"]
        lb = qae_jh_runs[k]["0.1"]["ledger_b"]
        print(
            f"  {k:32s} | Base={la['base']['aggregate_cumulative_5yr_months']:+.2f} mo "
            f"(P10={la['monte_carlo']['p10_5yr_months']:+.2f}, P90={la['monte_carlo']['p90_5yr_months']:+.2f}, P>0={la['monte_carlo']['prob_net_positive']*100:.1f}%) "
            f"| Steelman={la['steelman']['aggregate_cumulative_5yr_months']:+.2f} mo "
            f"| 5yrFiscal=${lb['fiscal_5yr']['net_5yr_fiscal_savings_usd']:,}"
        )
        ch = la["base"]["cohorts"]
        print(
            f"    Cohorts (mo): disp={ch['displaced_gened']['cumulative_5yr_months']:+.2f}, "
            f"recv={ch['receiving_gened']['cumulative_5yr_months']:+.2f}, "
            f"opt_PBL={ch['option_pbl_or_k8']['cumulative_5yr_months']:+.2f}, "
            f"SpEd={ch['sped_spp']['cumulative_5yr_months']:+.2f}, "
            f"LI/MV/ELL={ch['low_income_mckinney_ell']['cumulative_5yr_months']:+.2f}"
        )

    print("\n=== BREAK-EVEN THRESHOLDS (QAE vs JOHN HAY) ===")
    print("  Merge at QAE:", json.dumps(be_qae, indent=2))
    print("  Merge at John Hay:", json.dumps(be_jh, indent=2))

    print("\n=== SKEPTIC'S ASSUMPTION LADDER (MERGE AT JOHN HAY — DEC 16 PROPOSAL, 10% ATTRITION) ===")
    for st in assumption_ladder_john_hay:
        print(
            f"  {st['label']:58s} | Net={st['aggregate_5yr_months']:+.2f} mo (SD={st['aggregate_5yr_sd']:+.4f}) "
            f"| SpEd={st['cohorts_5yr_months']['sped_spp']:+.2f} | LI={st['cohorts_5yr_months']['low_income_mckinney_ell']:+.2f} "
            f"| QAE_PBL={st['cohorts_5yr_months']['option_pbl_or_k8']:+.2f}"
        )

    print("\n=== SKEPTIC'S ASSUMPTION LADDER (MERGE AT QAE COUNTERFACTUAL, 10% ATTRITION) ===")
    for st in assumption_ladder_qae:
        print(
            f"  {st['label']:58s} | Net={st['aggregate_5yr_months']:+.2f} mo (SD={st['aggregate_5yr_sd']:+.4f}) "
            f"| SpEd={st['cohorts_5yr_months']['sped_spp']:+.2f} | LI={st['cohorts_5yr_months']['low_income_mckinney_ell']:+.2f} "
            f"| QAE_PBL={st['cohorts_5yr_months']['option_pbl_or_k8']:+.2f}"
        )

    print("\n=== FISCAL WITH COMMUNITY/LIBRARY LEASE OFFSET (10% ATTRITION) ===")
    print(f"  Merge at QAE: Vacant=${qae_jh_runs['merge_at_qae_unprotected']['0.1']['ledger_b']['fiscal_5yr']['net_5yr_fiscal_savings_usd']:,} | With Lease=${qae_jh_runs['merge_at_qae_unprotected']['0.1']['ledger_b']['fiscal_5yr']['net_5yr_fiscal_savings_with_lease_usd']:,}")
    print(f"  Districtwide 10 Groupings: Vacant=${district_aggregate['0.1']['total_net_5yr_fiscal_savings_10_groupings_usd']:,} | With Lease=${district_aggregate['0.1']['total_net_5yr_fiscal_savings_with_lease_10_groupings_usd']:,}")

    print("\n=== TIER 2: DISTRICTWIDE 10 GROUPINGS (10% ATTRITION) ===")
    da = district_aggregate["0.1"]
    print(
        f"  Aggregate ({da['total_students_modeled']} students): Base={da['weighted_base_5yr_months']:+.2f} mo "
        f"[P10={da['weighted_p10_5yr_months']:+.2f}, P90={da['weighted_p90_5yr_months']:+.2f}], "
        f"Steelman={da['weighted_steelman_5yr_months']:+.2f} mo | SpEd={da['weighted_sped_cohort_5yr_months']:+.2f} mo, "
        f"LI/MV/ELL={da['weighted_low_income_cohort_5yr_months']:+.2f} mo | "
        f"Positive Base={da['groupings_net_positive_base']}/10, Steelman={da['groupings_net_positive_steelman']}/10 | "
        f"5yr Fiscal=${da['total_net_5yr_fiscal_savings_10_groupings_usd']:,}"
    )
    for g in district_groupings:
        r = g["results_by_attrition"]["0.1"]
        print(
            f"  G{g['grouping_id']:02d} {g['name']:52s} | Base={r['base_5yr_months']:+.2f} mo | Steel={r['steelman_5yr_months']:+.2f} mo | "
            f"P>0={r['prob_net_positive']*100:4.1f}% | SpEd={r['cohorts_5yr_months']['sped_spp']:+.2f} | Opt/K8={r['cohorts_5yr_months']['option_pbl_or_k8']:+.2f} | "
            f"Yr2Splits={r['year2_splits_returned']}"
        )


if __name__ == "__main__":
    main()
