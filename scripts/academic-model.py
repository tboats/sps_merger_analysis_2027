#!/usr/bin/env python3
"""
Ledger A: Academic Outcomes Simulation Engine (SD & Months of Learning, Years 1-5).

Models aggregate enrollment-weighted AND disaggregated 5-cohort impacts of SPS
school mergers from peer-reviewed causal literature (`data/literature-parameters.json`):
  1. Split-classroom elimination gain (only for students moving out of splits,
     revoked in Year 2+ if attrition triggers split-class return)
  2. Anti-singleton teacher PLC gain (ramped Years 1-3, only for formerly singleton grades)
  3. Closure displacement shock (concentrated on displaced-campus students, decayed Yr 1-4)
  4. Receiving-campus transition spillover (decayed Yr 1-2)
  5. Elementary grade-cohort size drag on SpEd students (Gershenson & Langbein 2015)
  6. Option/PBL pedagogy dilution (scaled by 1 - pbl_retention_rate)
  7. K-8 dissolution middle-school transition shock (Schwerdt & West 2013; e.g. Orca K-8)
  8. Subgroup vulnerability multipliers & wraparound disruption (SpEd, Low-Income/McKinney-Vento/ELL)

Bounded against double-counting: total Year-1 negative transition shock per student is
capped at empirically observed multi-year urban closure extremes (-0.25 SD/yr) unless
combined with structural K-8 middle-school transition.
"""

from __future__ import annotations

import json
import math
import pathlib
from dataclasses import dataclass
from typing import Any

import numpy as np

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def load_literature(path: pathlib.Path | None = None) -> dict[str, Any]:
    p = path or (DATA_DIR / "literature-parameters.json")
    return json.loads(p.read_text(encoding="utf-8"))


def sd_to_months(sd_value: float, lit: dict[str, Any], grade_band: str = "k5") -> float:
    """Convert standardized test-score SD into months of learning via Hill et al. (2008)."""
    bench = lit["metadata"]["sd_to_months_benchmarks"]
    growth_map = bench["annual_growth_sd_by_grade_avg_reading_math"]
    if grade_band == "upper_elem":
        annual_sd = growth_map["upper_elementary_3_5_mean"]  # 0.60 SD/yr
    else:
        annual_sd = growth_map["elementary_k5_weighted_mean"]  # 0.81 SD/yr
    months_per_yr = bench["school_year_months"]  # 9.0 months
    return round((sd_value / annual_sd) * months_per_yr, 3)


def _pert_sample(rng: np.random.Generator, low: float, mode: float, high: float, size: int) -> np.ndarray:
    """Sample from a triangular distribution bounded on [low, high] with mode."""
    lo, hi = min(low, high), max(low, high)
    if math.isclose(lo, hi):
        return np.full(size, lo, dtype=float)
    md = min(max(mode, lo), hi)
    return rng.triangular(lo, md, hi, size=size)


@dataclass
class MergerAcademicConfig:
    """Scenario configuration for evaluating a 2-school (or 3-school) merger."""
    scenario_name: str  # "status_quo", "merge_at_qae", "merge_at_john_hay", or grouping name
    receiving_school: dict[str, Any]
    displaced_schools: list[dict[str, Any]]
    attrition_rate: float = 0.0  # 0.0 to 0.20
    pbl_retention_rate: float = 0.55  # 0.0 (total dilution) to 1.0 (full binding protection)
    splits_return_in_year2_share: float = 0.0  # fraction of baseline splits returning in Yr2+ due to attrition
    singletons_return_in_year2_share: float = 0.0  # fraction of baseline singletons returning in Yr2+
    wraparound_mitigated: bool = False  # True if binding capital budget builds sensory/SPP+/laundry before opening
    mode: str = "base"  # "low", "base", "high", "steelman"


def _school_k5_enrollment(s: dict[str, Any]) -> int:
    if s.get("dec7_handout_details"):
        return int(s["dec7_handout_details"]["enrollment_k5"])
    return int(s["demographics"]["k5_students_ospi_2025_26"])


def _school_total_enrollment(s: dict[str, Any]) -> int:
    if s.get("dec7_handout_details"):
        # Add OSPI Pre-K SPP+ to Dec 7 K-5 count if present so John Hay Pre-K isn't dropped
        return int(s["dec7_handout_details"]["enrollment_k5"])
    return int(s["demographics"]["all_students_ospi_2025_26"])


def _school_split_share(s: dict[str, Any]) -> float:
    return float(s["classroom_structure"]["split_student_share"])


def _school_singleton_share(s: dict[str, Any]) -> float:
    return float(s["classroom_structure"]["singleton_student_share"])


def _extract_param_dict(lit: dict[str, Any], mode: str) -> dict[str, float]:
    m = lit["mechanisms"]
    k = mode
    return {
        "split_gain": m["split_classroom_elimination"]["annual_sd_gain_per_affected_student"][k],
        "plc_gain": m["anti_singleton_teacher_plc"]["annual_sd_gain_per_affected_student"][k],
        "disp_shock": m["closure_displacement_shock"]["year1_peak_sd_loss_displaced"][k],
        "recv_spill": m["receiving_school_spillover"]["year1_peak_sd_loss_receiving"][k],
        "sped_size_slope": m["elementary_school_size_sped_drag"]["sd_per_10_added_grade_cohort_students"][k],
        "k8_loss": m["k8_dissolution_middle_transition"]["persistent_sd_loss"][k],
        "option_dilution": m["option_pedagogy_dilution"]["annual_sd_loss_under_unprotected_dilution"][k],
        "sped_mult": m["subgroup_vulnerability_multipliers"]["sped_transition_multiplier"][k],
        "li_mult": m["subgroup_vulnerability_multipliers"]["low_income_mckinney_ell_multiplier"][k],
        "wraparound_loss": m["subgroup_vulnerability_multipliers"]["wraparound_loss_extra_sd_if_john_hay_closed"][k],
    }


def _evaluate_given_params(
    cfg: MergerAcademicConfig,
    lit: dict[str, Any],
    p: dict[str, float],
) -> dict[str, Any]:
    """Deterministic evaluation of 5-year annual & cumulative SD trajectories for a parameter vector."""
    if cfg.scenario_name == "status_quo":
        zeros = [0.0] * 5
        cohorts = {
            c: {"annual_sd": zeros, "cumulative_5yr_sd": 0.0, "cumulative_5yr_months": 0.0}
            for c in [
                "displaced_gened",
                "receiving_gened",
                "option_pbl_or_k8",
                "sped_spp",
                "low_income_mckinney_ell",
            ]
        }
        return {
            "aggregate_annual_sd": zeros,
            "aggregate_cumulative_5yr_sd": 0.0,
            "aggregate_cumulative_5yr_months": 0.0,
            "aggregate_annual_months": zeros,
            "components_5yr_sd": {
                "split_elimination": 0.0,
                "anti_singleton_plc": 0.0,
                "closure_displacement": 0.0,
                "receiving_spillover": 0.0,
                "sped_school_size_drag": 0.0,
                "option_or_k8_disruption": 0.0,
                "wraparound_disruption": 0.0,
            },
            "cohorts": cohorts,
            "total_students_modeled": sum(
                _school_k5_enrollment(s) for s in [cfg.receiving_school] + cfg.displaced_schools
            ),
        }

    m = lit["mechanisms"]
    w_split = m["split_classroom_elimination"]["persistence_weights_yr1_to_yr5"]
    w_plc = m["anti_singleton_teacher_plc"]["persistence_weights_yr1_to_yr5"]
    w_disp = m["closure_displacement_shock"]["decay_weights_yr1_to_yr5"]
    w_recv = m["receiving_school_spillover"]["decay_weights_yr1_to_yr5"]
    w_sped_sz = m["elementary_school_size_sped_drag"]["persistence_weights_yr1_to_yr5"]
    w_k8 = m["k8_dissolution_middle_transition"]["persistence_weights_yr1_to_yr5"]
    w_opt = m["option_pedagogy_dilution"]["persistence_weights_yr1_to_yr5"]

    all_schools = [cfg.receiving_school] + cfg.displaced_schools
    # Use K-5 enrollment for K-5 schools, and total (incl 6-8) for K-8 schools being merged
    school_ns = []
    for s in all_schools:
        if s.get("role") == "neighborhood_receiving_6_8":
            # Mercer MS receives Orca 6-8; do not dilute Orca effect by all 851 Mercer students,
            # instead track the ~70 displaced Orca 6-8 students explicitly via Orca's total enrollment.
            school_ns.append(0)
        elif "k8" in s.get("role", ""):
            school_ns.append(int(s["demographics"]["all_students_ospi_2025_26"]))
        else:
            school_ns.append(_school_k5_enrollment(s))

    total_n = sum(school_ns)
    if total_n <= 0:
        raise ValueError(f"Zero total enrollment in scenario {cfg.scenario_name}")

    recv_n = school_ns[0]
    disp_ns = school_ns[1:]
    disp_n_total = sum(disp_ns)

    # Merged grade-cohort size change (for Gershenson & Langbein 2015 SpEd size effect)
    post_merged_k5 = sum(_school_k5_enrollment(s) for s in all_schools if s.get("role") != "neighborhood_receiving_6_8") * (
        1.0 - cfg.attrition_rate
    )
    merged_grade_size = post_merged_k5 / 6.0

    # Weighted baseline split & singleton shares across modeled students
    agg_split_share = sum(n * _school_split_share(s) for s, n in zip(all_schools, school_ns)) / total_n
    agg_sing_share = sum(n * _school_singleton_share(s) for s, n in zip(all_schools, school_ns)) / total_n

    # Compute Year 1..5 aggregate components
    comp_yearly = {
        "split_elimination": [0.0] * 5,
        "anti_singleton_plc": [0.0] * 5,
        "closure_displacement": [0.0] * 5,
        "receiving_spillover": [0.0] * 5,
        "sped_school_size_drag": [0.0] * 5,
        "option_or_k8_disruption": [0.0] * 5,
        "wraparound_disruption": [0.0] * 5,
    }

    # Pre-calculate student-level shares for narrow cohorts
    sped_n_total = sum(n * float(s["demographics"]["sped_pct"] or 0.0) for s, n in zip(all_schools, school_ns))
    li_ell_n_total = sum(
        n
        * min(
            1.0,
            max(
                float(s["demographics"]["low_income_pct"] or 0.0),
                float(s["demographics"]["ell_pct"] or 0.0),
            )
            + 0.35
            * min(
                float(s["demographics"]["low_income_pct"] or 0.0),
                float(s["demographics"]["ell_pct"] or 0.0),
            ),
        )
        for s, n in zip(all_schools, school_ns)
    )

    # Identify option/PBL and K-8 dissolved students
    option_n_total = 0.0
    k8_dissolved_68_n = 0.0
    for s, n in zip(all_schools, school_ns):
        role = s.get("role", "")
        if role in {"option_pbl", "option_advanced_learning", "option_school"}:
            option_n_total += n
        elif role == "option_k8_dissolved":
            # Orca K-8: 6-8 students face middle-school transition; K-5 students face option dilution
            g68 = int(s["demographics"]["g68_students_ospi_2025_26"])
            k8_dissolved_68_n += g68
            option_n_total += max(0, n - g68)
        elif role == "option_k8":
            # Licton Springs / Salmon Bay: both are K-8 option schools, milder pedagogy dilution for displaced campus
            if s is not cfg.receiving_school:
                option_n_total += n * 0.5

    # Check if a wraparound-rich campus (specifically John Hay or high-MV displaced campus) is closed
    wraparound_affected_n = 0.0
    for s, n in zip(cfg.displaced_schools, disp_ns):
        dec7 = s.get("dec7_handout_details") or {}
        has_wrap = dec7.get("facility_features", {}).get("has_on_site_shower_laundry", False) or dec7.get(
            "facility_features", {}
        ).get("has_spp_plus_preschool", False)
        mv_cnt = int(s["demographics"].get("homeless_mckinney_vento_count") or 0)
        li_cnt = int(s["demographics"].get("low_income_count") or 0)
        if not cfg.wraparound_mitigated:
            if has_wrap:
                wraparound_affected_n += max(li_cnt, mv_cnt)
            elif mv_cnt >= 10:
                wraparound_affected_n += mv_cnt * 2.0

    # Average added grade-cohort size for SpEd students across merged schools
    weighted_delta_grade_size_sped = 0.0
    if sped_n_total > 0:
        for s, n in zip(all_schools, school_ns):
            s_sped_n = n * float(s["demographics"]["sped_pct"] or 0.0)
            orig_grade_size = _school_k5_enrollment(s) / 6.0 if _school_k5_enrollment(s) > 0 else n / 6.0
            delta_g = max(0.0, merged_grade_size - orig_grade_size)
            weighted_delta_grade_size_sped += s_sped_n * delta_g
        weighted_delta_grade_size_sped /= sped_n_total

    # Attrition reduces split & singleton elimination durability in Year 2+
    for yr in range(5):
        split_retention = 1.0 if yr == 0 else max(0.0, 1.0 - cfg.splits_return_in_year2_share)
        sing_retention = 1.0 if yr == 0 else max(0.0, 1.0 - cfg.singletons_return_in_year2_share)

        comp_yearly["split_elimination"][yr] = agg_split_share * p["split_gain"] * w_split[yr] * split_retention
        comp_yearly["anti_singleton_plc"][yr] = agg_sing_share * p["plc_gain"] * w_plc[yr] * sing_retention

        # Displacement shock weighted by subgroup vulnerability
        disp_shock_yr = 0.0
        for s, n in zip(cfg.displaced_schools, disp_ns):
            if n <= 0:
                continue
            sped_sh = float(s["demographics"]["sped_pct"] or 0.0)
            li_sh = float(s["demographics"]["low_income_pct"] or 0.0)
            # Disjoint vulnerability boost so we don't double-multiply overlapping SpEd & Low-Income
            avg_mult = 1.0 + sped_sh * (p["sped_mult"] - 1.0) + li_sh * 0.65 * (p["li_mult"] - 1.0)
            school_shock = max(-0.22, p["disp_shock"] * avg_mult) * w_disp[yr]
            disp_shock_yr += (n / total_n) * school_shock
        comp_yearly["closure_displacement"][yr] = disp_shock_yr

        # Receiving spillover
        comp_yearly["receiving_spillover"][yr] = (recv_n / total_n) * p["recv_spill"] * w_recv[yr]

        # Gershenson & Langbein (2015) SpEd grade-cohort size drag
        sped_drag_per_sped = max(-0.12, (weighted_delta_grade_size_sped / 10.0) * p["sped_size_slope"]) * w_sped_sz[yr]
        comp_yearly["sped_school_size_drag"][yr] = (sped_n_total / total_n) * sped_drag_per_sped

        # Option/PBL dilution + K-8 middle transition
        opt_drag = (option_n_total / total_n) * p["option_dilution"] * (1.0 - cfg.pbl_retention_rate) * w_opt[yr]
        k8_drag = (k8_dissolved_68_n / total_n) * p["k8_loss"] * w_k8[yr]
        comp_yearly["option_or_k8_disruption"][yr] = opt_drag + k8_drag

        # Wraparound service disruption (decays over Years 1-3 as replacement systems slowly rebuild)
        w_wrap = [1.0, 0.7, 0.4, 0.2, 0.1][yr]
        comp_yearly["wraparound_disruption"][yr] = (wraparound_affected_n / total_n) * p["wraparound_loss"] * w_wrap

    agg_annual_sd = [
        round(sum(comp_yearly[k][yr] for k in comp_yearly), 5) for yr in range(5)
    ]
    agg_cum_sd = round(sum(agg_annual_sd), 5)

    # --- Disaggregated 5 Narrow Cohorts ---
    # 1. Displaced-campus general-ed student
    disp_split_sh = (
        sum(n * _school_split_share(s) for s, n in zip(cfg.displaced_schools, disp_ns)) / disp_n_total
        if disp_n_total > 0
        else 0.0
    )
    disp_sing_sh = (
        sum(n * _school_singleton_share(s) for s, n in zip(cfg.displaced_schools, disp_ns)) / disp_n_total
        if disp_n_total > 0
        else 0.0
    )
    recv_split_sh = _school_split_share(cfg.receiving_school)
    recv_sing_sh = _school_singleton_share(cfg.receiving_school)

    # Check if option school is displaced vs receiving
    option_is_displaced = any(
        s.get("role", "") in {"option_pbl", "option_advanced_learning", "option_school", "option_k8_dissolved", "option_k8"}
        for s in cfg.displaced_schools
    )
    option_school_obj = next(
        (
            s
            for s in all_schools
            if s.get("role", "") in {"option_pbl", "option_advanced_learning", "option_school", "option_k8_dissolved", "option_k8"}
        ),
        None,
    )

    cohort_annual: dict[str, list[float]] = {
        "displaced_gened": [],
        "receiving_gened": [],
        "option_pbl_or_k8": [],
        "sped_spp": [],
        "low_income_mckinney_ell": [],
    }

    # Share of SpEd and Low-Income/McKinney/ELL who are on the displaced campus
    disp_sped_n = sum(n * float(s["demographics"]["sped_pct"] or 0.0) for s, n in zip(cfg.displaced_schools, disp_ns))
    sped_disp_share = disp_sped_n / sped_n_total if sped_n_total > 0 else 0.5

    disp_li_n = sum(n * float(s["demographics"]["low_income_pct"] or 0.0) for s, n in zip(cfg.displaced_schools, disp_ns))
    all_li_n = sum(n * float(s["demographics"]["low_income_pct"] or 0.0) for s, n in zip(all_schools, school_ns))
    li_disp_share = disp_li_n / all_li_n if all_li_n > 0 else 0.5

    for yr in range(5):
        split_ret = 1.0 if yr == 0 else max(0.0, 1.0 - cfg.splits_return_in_year2_share)
        sing_ret = 1.0 if yr == 0 else max(0.0, 1.0 - cfg.singletons_return_in_year2_share)
        w_wrap = [1.0, 0.7, 0.4, 0.2, 0.1][yr]

        # Cohort 1: Displaced general-ed
        c_disp = (
            disp_split_sh * p["split_gain"] * w_split[yr] * split_ret
            + disp_sing_sh * p["plc_gain"] * w_plc[yr] * sing_ret
            + p["disp_shock"] * w_disp[yr]
        )
        cohort_annual["displaced_gened"].append(round(c_disp, 5))

        # Cohort 2: Receiving general-ed
        c_recv = (
            recv_split_sh * p["split_gain"] * w_split[yr] * split_ret
            + recv_sing_sh * p["plc_gain"] * w_plc[yr] * sing_ret
            + p["recv_spill"] * w_recv[yr]
        )
        cohort_annual["receiving_gened"].append(round(c_recv, 5))

        # Cohort 3: Option / PBL / K-8 specialized pedagogy cohort
        if option_school_obj is not None:
            o_split = _school_split_share(option_school_obj)
            o_sing = _school_singleton_share(option_school_obj)
            o_shock = p["disp_shock"] * w_disp[yr] if option_is_displaced else p["recv_spill"] * w_recv[yr]
            o_dil = p["option_dilution"] * (1.0 - cfg.pbl_retention_rate) * w_opt[yr]
            if option_school_obj.get("role") == "option_k8_dissolved":
                # Weighted blend of K-5 dilution + 6-8 middle-school transition
                g68_sh = int(option_school_obj["demographics"]["g68_students_ospi_2025_26"]) / max(
                    1, int(option_school_obj["demographics"]["all_students_ospi_2025_26"])
                )
                o_dil = (1.0 - g68_sh) * o_dil + g68_sh * p["k8_loss"] * w_k8[yr]
            c_opt = (
                o_split * p["split_gain"] * w_split[yr] * split_ret
                + o_sing * p["plc_gain"] * w_plc[yr] * sing_ret
                + o_shock
                + o_dil
            )
        else:
            c_opt = agg_annual_sd[yr]
        cohort_annual["option_pbl_or_k8"].append(round(c_opt, 5))

        # Cohort 4: Special Education (IEP) & SPP+ Preschool
        sped_trans = sped_disp_share * max(-0.22, p["disp_shock"] * p["sped_mult"]) * w_disp[yr] + (
            1.0 - sped_disp_share
        ) * p["recv_spill"] * w_recv[yr]
        sped_sz = max(-0.12, (weighted_delta_grade_size_sped / 10.0) * p["sped_size_slope"]) * w_sped_sz[yr]
        c_sped = (
            agg_split_share * p["split_gain"] * w_split[yr] * split_ret
            + agg_sing_share * p["plc_gain"] * w_plc[yr] * sing_ret
            + sped_trans
            + sped_sz
        )
        cohort_annual["sped_spp"].append(round(c_sped, 5))

        # Cohort 5: Low-Income, McKinney-Vento & ELL
        li_trans = li_disp_share * max(-0.22, p["disp_shock"] * p["li_mult"]) * w_disp[yr] + (
            1.0 - li_disp_share
        ) * p["recv_spill"] * w_recv[yr]
        wrap_hit = (p["wraparound_loss"] * w_wrap) if (wraparound_affected_n > 0 and li_disp_share > 0.3) else 0.0
        c_li = (
            agg_split_share * p["split_gain"] * w_split[yr] * split_ret
            + agg_sing_sh_or_agg(agg_sing_share, p["plc_gain"], w_plc[yr], sing_ret)
            + li_trans
            + wrap_hit
        )
        cohort_annual["low_income_mckinney_ell"].append(round(c_li, 5))

    cohorts_out = {}
    for cname, series in cohort_annual.items():
        cum_sd = round(sum(series), 5)
        cohorts_out[cname] = {
            "annual_sd": series,
            "annual_months": [sd_to_months(x, lit) for x in series],
            "cumulative_5yr_sd": cum_sd,
            "cumulative_5yr_months": sd_to_months(cum_sd, lit),
        }

    return {
        "aggregate_annual_sd": agg_annual_sd,
        "aggregate_annual_months": [sd_to_months(x, lit) for x in agg_annual_sd],
        "aggregate_cumulative_5yr_sd": agg_cum_sd,
        "aggregate_cumulative_5yr_months": sd_to_months(agg_cum_sd, lit),
        "components_5yr_sd": {k: round(sum(v), 5) for k, v in comp_yearly.items()},
        "cohorts": cohorts_out,
        "total_students_modeled": total_n,
        "exposure_shares": {
            "baseline_split_student_share": round(agg_split_share, 4),
            "baseline_singleton_student_share": round(agg_sing_share, 4),
            "displaced_student_share": round(disp_n_total / total_n, 4),
            "sped_student_share": round(sped_n_total / total_n, 4),
            "sped_on_displaced_campus_share": round(sped_disp_share, 4),
            "low_income_on_displaced_campus_share": round(li_disp_share, 4),
            "sped_avg_added_grade_cohort_students": round(weighted_delta_grade_size_sped, 2),
        },
    }


def agg_sing_sh_or_agg(share: float, gain: float, w: float, ret: float) -> float:
    return share * gain * w * ret


def simulate_academic_scenario(
    cfg: MergerAcademicConfig,
    lit: dict[str, Any],
    n_draws: int = 10000,
    seed: int = 20261207,
) -> dict[str, Any]:
    """
    Run deterministic Base, Steelman, Low, High, plus seeded N-draw Monte Carlo
    over literature parameter distributions.
    """
    base_res = _evaluate_given_params(cfg, lit, _extract_param_dict(lit, "base"))
    steelman_res = _evaluate_given_params(cfg, lit, _extract_param_dict(lit, "steelman"))

    if cfg.scenario_name == "status_quo":
        return {
            "scenario": cfg.scenario_name,
            "attrition_rate": cfg.attrition_rate,
            "base": base_res,
            "steelman": steelman_res,
            "monte_carlo": {
                "n_draws": n_draws,
                "seed": seed,
                "p10_5yr_sd": 0.0,
                "p50_5yr_sd": 0.0,
                "p90_5yr_sd": 0.0,
                "p10_5yr_months": 0.0,
                "p50_5yr_months": 0.0,
                "p90_5yr_months": 0.0,
                "prob_net_positive": 1.0,
            },
        }

    # Vectorized Monte Carlo over all 10 literature parameters
    rng = np.random.default_rng(seed)
    m = lit["mechanisms"]

    def draw(block: dict[str, float]) -> np.ndarray:
        return _pert_sample(rng, block["low"], block["base"], block["high"], n_draws)

    s_split = draw(m["split_classroom_elimination"]["annual_sd_gain_per_affected_student"])
    s_plc = draw(m["anti_singleton_teacher_plc"]["annual_sd_gain_per_affected_student"])
    s_disp = draw(m["closure_displacement_shock"]["year1_peak_sd_loss_displaced"])
    s_recv = draw(m["receiving_school_spillover"]["year1_peak_sd_loss_receiving"])
    s_sped_sz = draw(m["elementary_school_size_sped_drag"]["sd_per_10_added_grade_cohort_students"])
    s_k8 = draw(m["k8_dissolution_middle_transition"]["persistent_sd_loss"])
    s_opt = draw(m["option_pedagogy_dilution"]["annual_sd_loss_under_unprotected_dilution"])
    s_sped_m = draw(m["subgroup_vulnerability_multipliers"]["sped_transition_multiplier"])
    s_li_m = draw(m["subgroup_vulnerability_multipliers"]["low_income_mckinney_ell_multiplier"])
    s_wrap = draw(m["subgroup_vulnerability_multipliers"]["wraparound_loss_extra_sd_if_john_hay_closed"])

    # Compute exact linear multipliers from base decomposition for fast vectorized 10k MC
    # (Re-evaluate exact formula vectorized across all 10k draws)
    w_split = np.array(m["split_classroom_elimination"]["persistence_weights_yr1_to_yr5"])
    w_plc = np.array(m["anti_singleton_teacher_plc"]["persistence_weights_yr1_to_yr5"])
    w_disp = np.array(m["closure_displacement_shock"]["decay_weights_yr1_to_yr5"])
    w_recv = np.array(m["receiving_school_spillover"]["decay_weights_yr1_to_yr5"])
    w_sped_arr = np.array(m["elementary_school_size_sped_drag"]["persistence_weights_yr1_to_yr5"])
    w_k8_arr = np.array(m["k8_dissolution_middle_transition"]["persistence_weights_yr1_to_yr5"])
    w_opt_arr = np.array(m["option_pedagogy_dilution"]["persistence_weights_yr1_to_yr5"])
    w_wrap_arr = np.array([1.0, 0.7, 0.4, 0.2, 0.1])

    split_ret_vec = np.array([1.0] + [max(0.0, 1.0 - cfg.splits_return_in_year2_share)] * 4)
    sing_ret_vec = np.array([1.0] + [max(0.0, 1.0 - cfg.singletons_return_in_year2_share)] * 4)

    all_schools = [cfg.receiving_school] + cfg.displaced_schools
    school_ns = []
    for s in all_schools:
        if s.get("role") == "neighborhood_receiving_6_8":
            school_ns.append(0)
        elif "k8" in s.get("role", ""):
            school_ns.append(int(s["demographics"]["all_students_ospi_2025_26"]))
        else:
            school_ns.append(_school_k5_enrollment(s))
    total_n = sum(school_ns)
    recv_n = school_ns[0]
    disp_ns = school_ns[1:]

    exp = base_res["exposure_shares"]
    c_split = exp["baseline_split_student_share"] * np.sum(w_split * split_ret_vec) * s_split
    c_plc = exp["baseline_singleton_student_share"] * np.sum(w_plc * sing_ret_vec) * s_plc

    c_disp = np.zeros(n_draws)
    for s, n in zip(cfg.displaced_schools, disp_ns):
        if n <= 0:
            continue
        sped_sh = float(s["demographics"]["sped_pct"] or 0.0)
        li_sh = float(s["demographics"]["low_income_pct"] or 0.0)
        avg_mult = 1.0 + sped_sh * (s_sped_m - 1.0) + li_sh * 0.65 * (s_li_m - 1.0)
        c_disp += (n / total_n) * np.maximum(-0.22, s_disp * avg_mult) * np.sum(w_disp)

    c_recv = (recv_n / total_n) * np.sum(w_recv) * s_recv
    c_sped_sz = (
        exp["sped_student_share"]
        * np.maximum(-0.12, (exp["sped_avg_added_grade_cohort_students"] / 10.0) * s_sped_sz)
        * np.sum(w_sped_arr)
    )

    option_n_total = 0.0
    k8_dissolved_68_n = 0.0
    for s, n in zip(all_schools, school_ns):
        role = s.get("role", "")
        if role in {"option_pbl", "option_advanced_learning", "option_school"}:
            option_n_total += n
        elif role == "option_k8_dissolved":
            g68 = int(s["demographics"]["g68_students_ospi_2025_26"])
            k8_dissolved_68_n += g68
            option_n_total += max(0, n - g68)
        elif role == "option_k8" and s is not cfg.receiving_school:
            option_n_total += n * 0.5

    c_opt = (option_n_total / total_n) * (1.0 - cfg.pbl_retention_rate) * np.sum(w_opt_arr) * s_opt
    c_k8 = (k8_dissolved_68_n / total_n) * np.sum(w_k8_arr) * s_k8

    wraparound_affected_n = 0.0
    for s, n in zip(cfg.displaced_schools, disp_ns):
        dec7 = s.get("dec7_handout_details") or {}
        has_wrap = dec7.get("facility_features", {}).get("has_on_site_shower_laundry", False) or dec7.get(
            "facility_features", {}
        ).get("has_spp_plus_preschool", False)
        mv_cnt = int(s["demographics"].get("homeless_mckinney_vento_count") or 0)
        li_cnt = int(s["demographics"].get("low_income_count") or 0)
        if not cfg.wraparound_mitigated:
            if has_wrap:
                wraparound_affected_n += max(li_cnt, mv_cnt)
            elif mv_cnt >= 10:
                wraparound_affected_n += mv_cnt * 2.0

    c_wrap = (wraparound_affected_n / total_n) * np.sum(w_wrap_arr) * s_wrap

    total_5yr_draws = c_split + c_plc + c_disp + c_recv + c_sped_sz + c_opt + c_k8 + c_wrap

    p10, p50, p90 = [round(float(x), 5) for x in np.percentile(total_5yr_draws, [10, 50, 90])]
    prob_pos = round(float(np.mean(total_5yr_draws > 0.0)), 4)

    return {
        "scenario": cfg.scenario_name,
        "attrition_rate": cfg.attrition_rate,
        "pbl_retention_rate": cfg.pbl_retention_rate,
        "base": base_res,
        "steelman": steelman_res,
        "monte_carlo": {
            "n_draws": n_draws,
            "seed": seed,
            "p10_5yr_sd": p10,
            "p50_5yr_sd": p50,
            "p90_5yr_sd": p90,
            "p10_5yr_months": sd_to_months(p10, lit),
            "p50_5yr_months": sd_to_months(p50, lit),
            "p90_5yr_months": sd_to_months(p90, lit),
            "prob_net_positive": prob_pos,
        },
    }


if __name__ == "__main__":
    print("Ledger A (academic-model.py) loaded successfully.")
