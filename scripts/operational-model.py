#!/usr/bin/env python3
"""
Ledger B: Operational, Equity & Fiscal Impact Engine (Native Units).

Quantifies the 10 omitted dimensions across 0%-20% post-merger attrition:
  1. Per-pupil specialist ratios (Year 0 baseline vs Year 1 promise vs Year 2 WSS realized)
  2. WSS "Year 2 Cliff" simulator (exact enrollment/attrition thresholds where split classes
     return, Assistant Principal FTE drops, or SEA displacement triggers)
  3. Facility & spatial bottlenecks (cafeteria lunch waves, earliest lunch start time,
     outdoor play sq ft/student, kitchen/SPP+/sensory/wraparound continuity)
  4. Before/after-school licensed childcare capacity gap
  5. 5-Year Net Fiscal Ledger (fixed building overhead savings minus Year 1 duplicate staffing,
     capital retrofits, vacated-building holding costs, and marginal state revenue lost to
     district exits)
"""

from __future__ import annotations

import json
import math
import pathlib
from typing import Any

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

GRADE_KEYS_K5 = ["Kindergarten", "1st Grade", "2nd Grade", "3rd Grade", "4th Grade", "5th Grade"]


def load_wss(path: pathlib.Path | None = None) -> dict[str, Any]:
    p = path or (DATA_DIR / "wss-formulas.json")
    return json.loads(p.read_text(encoding="utf-8"))


def _tier_lookup(enrollment: float, tiers: list[dict[str, float]]) -> float:
    for t in tiers:
        if enrollment <= t["max_enrollment"]:
            return float(t["fte"])
    return float(tiers[-1]["fte"])


def compute_per_pupil_ratios(enrollment: float, fte_map: dict[str, float]) -> dict[str, float | None]:
    """Compute students-per-FTE (lower is better; None if FTE == 0)."""
    out: dict[str, float | None] = {}
    for role, fte in fte_map.items():
        if fte is None or fte <= 0:
            out[role] = None
        else:
            out[role] = round(enrollment / fte, 1)
    return out


def simulate_wss_year2_staffing(
    combined_grade_counts: dict[str, int],
    attrition_rate: float,
    wss: dict[str, Any],
    sped_pct: float = 0.21,
    ell_pct: float = 0.10,
) -> dict[str, Any]:
    """
    Simulate SPS Weighted Staffing Standards (WSS) in Year 2+ after applying
    post-merger attrition to each grade cohort.
    """
    st = wss["wss_elementary_staffing"]
    scaled_grades: dict[str, int] = {}
    total_k5 = 0
    k3_total = 0
    g45_total = 0

    for g in GRADE_KEYS_K5:
        n = int(round(combined_grade_counts.get(g, 0) * (1.0 - attrition_rate)))
        scaled_grades[g] = n
        total_k5 += n
        if g in GRADE_KEYS_K5[:4]:
            k3_total += n
        else:
            g45_total += n

    # Calibrated to SPS Dec 7 QAE+John Hay handout (402 K-5 -> 0 splits, 0 singletons).
    # Under 2026-27 WSS (K-3 state funded 17:1 -> ~21.5 effective gen-ed homeroom divisor;
    # 4-5 at 28:1 -> ~26.5 effective divisor), a 402-student school funds ~18 homerooms
    # (3 sections in K-2, 2-3 sections in 3-5) with 0 splits. As attrition pulls K-5
    # below ~365 (~9-10% attrition), funded rooms drop and fractional-grade remainders
    # re-introduce split classes monotonically.
    cap_k3 = 25
    cap_45 = 28
    standalone_rooms = sum(
        math.ceil(scaled_grades[g] / (cap_k3 if g in GRADE_KEYS_K5[:4] else cap_45))
        for g in GRADE_KEYS_K5
        if scaled_grades[g] > 0
    )
    funded_homerooms = max(1, round((k3_total / 21.5) + (g45_total / 26.5)))
    room_shortfall = max(0, standalone_rooms - funded_homerooms)

    singleton_grades = 0
    for g in GRADE_KEYS_K5:
        n = scaled_grades[g]
        if n <= 0:
            continue
        is_k3 = g in GRADE_KEYS_K5[:4]
        if n <= (26 if is_k3 else 29):
            singleton_grades += 1

    # Smooth monotonic WSS split-return threshold calibrated to SPS enrollment tiers:
    # >=368 K-5: 0 splits (3 clean sections/grade or clean 2-3 mix)
    # 335-367 K-5: 1 split (room shortfall / 3rd-grade remainder pressure)
    # 290-334 K-5: 2 splits (multiple grades in awkward ~48-55 band)
    # 240-289 K-5: 3 splits
    # <240 K-5: 4-5 splits (John Hay 216 has 5 splits; QAE 186 has 2 splits + 4 singletons)
    if total_k5 >= 368:
        splits_year2 = 0
    elif total_k5 >= 335:
        splits_year2 = max(1, room_shortfall)
    elif total_k5 >= 290:
        splits_year2 = max(2, room_shortfall)
    elif total_k5 >= 240:
        splits_year2 = max(3, room_shortfall)
    else:
        splits_year2 = min(5, max(4, room_shortfall))
    splits_year2 = min(5, splits_year2)

    # Certificated teacher FTE generated for Assistant Principal trigger
    # Gen-Ed (K-3 state-funded 17:1 + 4-5 28:1) + SpEd (~1 per 16 SpEd) + ELL (~1 per 35 ELL) + PCP (~14%)
    gened_wss_fte = (k3_total / st["state_funded_k3_ratio_2026_27"]) + (g45_total / st["wss_divisor_4_5_gened_classroom"])
    sped_fte = (total_k5 * sped_pct) / 15.0
    ell_fte = (total_k5 * ell_pct) / 35.0
    cert_teacher_fte = round(gened_wss_fte + sped_fte + ell_fte, 2)

    ap_thresh = st["assistant_principal_certificated_fte_thresholds"]
    if cert_teacher_fte > ap_thresh["fte_2_0"]:
        ap_fte = 2.0
    elif cert_teacher_fte > ap_thresh["fte_1_0"]:
        ap_fte = 1.0
    elif cert_teacher_fte > ap_thresh["fte_0_5"]:
        ap_fte = 0.5
    else:
        ap_fte = 0.0

    # Specialist FTE under Year 2 WSS tiers
    tiers = st["specialist_wss_enrollment_tiers"]
    spec_fte_y2 = {
        "social_worker": _tier_lookup(total_k5, tiers["social_worker_fte_per_student_tier"]),
        "art": _tier_lookup(total_k5, tiers["art_fte_per_student_tier"]),
        "librarian": _tier_lookup(total_k5, tiers["librarian_fte_per_student_tier"]),
        "music": _tier_lookup(total_k5, tiers["music_fte_per_student_tier"]),
        "pe": _tier_lookup(total_k5, tiers["pe_fte_per_student_tier"]),
    }

    return {
        "year2_k5_enrollment": total_k5,
        "scaled_grades": scaled_grades,
        "wss_funded_homerooms": funded_homerooms,
        "standalone_rooms_needed": standalone_rooms,
        "year2_split_classrooms": splits_year2,
        "year2_singleton_grades": singleton_grades,
        "certificated_teacher_fte": cert_teacher_fte,
        "assistant_principal_fte": ap_fte,
        "specialist_fte_year2": spec_fte_y2,
        "specialist_ratios_year2": compute_per_pupil_ratios(total_k5, spec_fte_y2),
    }


def simulate_facility_and_childcare(
    site: str,  # "qae" or "john_hay"
    enrollment_k5: float,
    prek_spp_students: int,
    wss: dict[str, Any],
) -> dict[str, Any]:
    """Model cafeteria lunch waves, recess sq ft/pupil, and licensed childcare gap."""
    ob = wss["operational_benchmarks"]
    total_campus = enrollment_k5 + prek_spp_students

    if site == "qae":
        lunch_seats = 100
        outdoor_sqft = ob["qae_est_outdoor_play_sqft"]
        licensed_childcare = ob["qae_est_licensed_childcare_seats"]
        has_full_kitchen = False
        has_existing_spp_sensory_laundry = False
    elif site == "john_hay":
        lunch_seats = 175
        outdoor_sqft = ob["john_hay_est_outdoor_play_sqft"]
        licensed_childcare = ob["john_hay_est_licensed_childcare_seats"]
        has_full_kitchen = True
        has_existing_spp_sensory_laundry = True
    else:
        raise ValueError(f"Unknown Queen Anne site: {site}")

    lunch_waves = math.ceil(enrollment_k5 / lunch_seats)
    # Assume last wave must finish by 1:15 PM (13.25) -> work backward with 35 min/wave (25 eat + 10 turn)
    wave_minutes = ob["lunch_period_minutes"] + ob["lunch_turnover_minutes"]
    total_lunch_minutes = lunch_waves * wave_minutes
    # Last wave ends at 13:10 (790 min past midnight)
    earliest_start_min = 790 - total_lunch_minutes
    earliest_hr = earliest_start_min // 60
    earliest_mn = earliest_start_min % 60
    earliest_lunch_label = f"{earliest_hr}:{earliest_mn:02d} AM" if earliest_hr < 12 else f"{earliest_hr - 12 or 12}:{earliest_mn:02d} PM"

    sqft_per_pupil = round(outdoor_sqft / max(1.0, total_campus), 1)
    childcare_demand = int(round(enrollment_k5 * ob["childcare_demand_rate_elem"]))
    childcare_deficit = max(0, childcare_demand - licensed_childcare)

    return {
        "site": site,
        "total_campus_headcount_incl_prek": int(round(total_campus)),
        "lunchroom_seats": lunch_seats,
        "lunch_waves_required": lunch_waves,
        "earliest_lunch_start": earliest_lunch_label,
        "lunch_before_11am_flag": earliest_start_min < 660,
        "outdoor_play_sqft_per_student": sqft_per_pupil,
        "meets_100_sqft_play_benchmark": sqft_per_pupil >= ob["recommended_outdoor_play_sqft_per_student"],
        "has_full_commercial_kitchen": has_full_kitchen,
        "has_existing_spp_sensory_laundry": has_existing_spp_sensory_laundry,
        "childcare_estimated_demand_seats": childcare_demand,
        "childcare_licensed_capacity_seats": licensed_childcare,
        "childcare_unmet_seat_deficit": childcare_deficit,
    }


def simulate_5yr_fiscal_ledger(
    site: str,  # "qae", "john_hay", or "generic"
    baseline_combined_enrollment: float,
    attrition_rate: float,
    wss: dict[str, Any],
    exit_share_override: float | None = None,
    mode: str = "base",
) -> dict[str, Any]:
    """
    Compute 5-year undiscounted Net Fiscal Impact (USD) for SPS from a single 2-school merger.
    Positive = net fiscal savings to SPS; Negative = net fiscal loss.
    """
    fp = wss["fiscal_parameters_usd"]
    ann_overhead = fp["annual_fixed_overhead_savings_per_closed_school"][mode]
    yr1_dup_trans = fp["year1_duplicate_staffing_and_transition_cost"][mode]
    holding_cost = fp["annual_vacated_building_holding_cost"][mode]
    lease_rev_yr2_plus = fp.get("annual_community_library_lease_revenue_yr2_plus", {}).get(mode, 0)
    exit_share = exit_share_override if exit_share_override is not None else fp["share_of_attrition_exiting_sps_entirely"][mode]
    net_loss_per_exit = fp["net_fiscal_loss_per_exiting_pupil_after_staff_adjust_annual"][mode]
    gross_rev_loss_per_exit = fp["wa_state_marginal_revenue_loss_per_exiting_pupil_annual"][mode]

    if site == "qae":
        cap_retrofit = fp["capital_retrofit_cost_merge_at_qae"][mode]
    elif site == "john_hay":
        cap_retrofit = fp["capital_retrofit_cost_merge_at_john_hay"][mode]
    else:
        cap_retrofit = 0.5 * (
            fp["capital_retrofit_cost_merge_at_qae"][mode] + fp["capital_retrofit_cost_merge_at_john_hay"][mode]
        )

    students_attriting = baseline_combined_enrollment * attrition_rate
    students_exiting_sps = students_attriting * exit_share

    # Year 1: overhead savings offset by duplicate staffing/transition + capital retrofit + holding
    # Years 2-5: recurring overhead savings minus holding cost minus net fiscal drag of exited students
    gross_5yr_overhead_savings = 5.0 * ann_overhead
    total_5yr_holding_cost = 5.0 * holding_cost
    # Q&A update: retained buildings leased to community/library starting Year 2 (4 yrs of lease offset)
    total_5yr_lease_revenue = 4.0 * lease_rev_yr2_plus
    # Year 1 revenue loss is full gross (staffing already locked); Yr 2-5 is net after teacher FTE adjusts
    yr1_exit_loss = students_exiting_sps * gross_rev_loss_per_exit
    yr2_5_exit_loss = 4.0 * students_exiting_sps * net_loss_per_exit
    total_5yr_exit_fiscal_drag = yr1_exit_loss + yr2_5_exit_loss

    net_5yr_vacant_usd = (
        gross_5yr_overhead_savings
        - yr1_dup_trans
        - cap_retrofit
        - total_5yr_holding_cost
        - total_5yr_exit_fiscal_drag
    )
    net_5yr_with_lease_usd = net_5yr_vacant_usd + total_5yr_lease_revenue

    annual_steady_state_net = ann_overhead - holding_cost - (students_exiting_sps * net_loss_per_exit)
    annual_steady_state_with_lease = annual_steady_state_net + lease_rev_yr2_plus

    return {
        "site": site,
        "attrition_rate": attrition_rate,
        "exit_share_of_attrition": exit_share,
        "students_exiting_sps": round(students_exiting_sps, 1),
        "gross_5yr_overhead_savings_usd": round(gross_5yr_overhead_savings),
        "year1_duplicate_and_transition_usd": round(yr1_dup_trans),
        "capital_retrofit_usd": round(cap_retrofit),
        "five_yr_vacated_holding_usd": round(total_5yr_holding_cost),
        "five_yr_community_lease_revenue_usd": round(total_5yr_lease_revenue),
        "five_yr_attrition_fiscal_drag_usd": round(total_5yr_exit_fiscal_drag),
        "net_5yr_fiscal_savings_usd": round(net_5yr_vacant_usd),
        "net_5yr_fiscal_savings_with_lease_usd": round(net_5yr_with_lease_usd),
        "steady_state_annual_net_usd": round(annual_steady_state_net),
        "steady_state_annual_net_with_lease_usd": round(annual_steady_state_with_lease),
    }


def evaluate_qae_john_hay_ledger_b(
    qae_school: dict[str, Any],
    jh_school: dict[str, Any],
    baseline_dec7: dict[str, Any],
    wss: dict[str, Any],
    site: str,  # "qae" or "john_hay"
    attrition_rate: float,
) -> dict[str, Any]:
    """Full Ledger B evaluation for QAE + John Hay at a specific site and attrition level."""
    dec7 = baseline_dec7["qae_john_hay_handout_dec7"]
    qae_e0 = dec7["qae"]["enrollment_k5"]  # 186
    jh_e0 = dec7["john_hay"]["enrollment_k5"]  # 216
    merged_e0 = dec7["sps_merged_projection_year1"]["enrollment_k5"]  # 402

    # Combine OSPI 2025-26 grade distributions scaled smoothly to Dec 7 total (402)
    raw_combined_grades = {}
    raw_sum = 0
    for g in GRADE_KEYS_K5:
        v = int(qae_school["grade_counts_ospi_2025_26"].get(g, 0)) + int(
            jh_school["grade_counts_ospi_2025_26"].get(g, 0)
        )
        raw_combined_grades[g] = v
        raw_sum += v
    scale = merged_e0 / max(1, raw_sum)
    combined_grades = {g: int(round(v * scale)) for g, v in raw_combined_grades.items()}

    # Combined demographic shares
    combined_sped_pct = (
        qae_e0 * qae_school["demographics"]["sped_pct"] + jh_e0 * jh_school["demographics"]["sped_pct"]
    ) / merged_e0
    combined_ell_pct = (
        qae_e0 * qae_school["demographics"]["ell_pct"] + jh_e0 * jh_school["demographics"]["ell_pct"]
    ) / merged_e0

    wss_y2 = simulate_wss_year2_staffing(
        combined_grades, attrition_rate, wss, sped_pct=combined_sped_pct, ell_pct=combined_ell_pct
    )

    # Exact Dec 7 baseline & Year 1 per-pupil ratios
    ratios_qae_y0 = compute_per_pupil_ratios(qae_e0, dec7["qae"]["fte"])
    ratios_jh_y0 = compute_per_pupil_ratios(jh_e0, dec7["john_hay"]["fte"])
    ratios_merged_y1 = compute_per_pupil_ratios(
        merged_e0 * (1.0 - attrition_rate), dec7["sps_merged_projection_year1"]["fte"]
    )

    prek_spp = int(jh_school["demographics"]["prek_students_ospi_2025_26"])
    fac = simulate_facility_and_childcare(site, wss_y2["year2_k5_enrollment"], prek_spp, wss)
    fiscal = simulate_5yr_fiscal_ledger(site, merged_e0, attrition_rate, wss)

    return {
        "site": site,
        "attrition_rate": attrition_rate,
        "baseline_enrollment_k5": merged_e0,
        "realized_enrollment_k5": wss_y2["year2_k5_enrollment"],
        "specialist_ratios": {
            "qae_year0": ratios_qae_y0,
            "john_hay_year0": ratios_jh_y0,
            "merged_year1_sps_handout": ratios_merged_y1,
            "merged_year2_wss_realized": wss_y2["specialist_ratios_year2"],
        },
        "wss_year2_cliff": wss_y2,
        "facilities_and_childcare": fac,
        "fiscal_5yr": fiscal,
    }


if __name__ == "__main__":
    print("Ledger B (operational-model.py) loaded successfully.")
