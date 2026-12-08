#!/usr/bin/env python3
"""
Compile normalized 21-school dataset (`data/sps-schools-21.json`) combining:
1. Live 2025-26 OSPI Report Card Enrollment & SBAC Assessments (`data/ospi-raw-2025-26.json`)
2. Verified Dec 7, 2026 SPS QAE/John Hay handouts & 10-grouping manifest (`data/baseline-dec7-sps.json`)
3. SPS Weighted Staffing Standards (`data/wss-formulas.json`)

Strict provenance rule: Every derived figure (e.g., singleton/split estimates for
schools without Dec 7 handouts) is explicitly tagged `derived_from_ospi_grade_counts`
and calibrated against QAE & John Hay observed Dec 7 counts.
"""

import json
import math
import pathlib
from typing import Any

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

BASELINE_PATH = DATA_DIR / "baseline-dec7-sps.json"
OSPI_RAW_PATH = DATA_DIR / "ospi-raw-2025-26.json"
WSS_PATH = DATA_DIR / "wss-formulas.json"
OUTPUT_PATH = DATA_DIR / "sps-schools-21.json"

# Canonical mapping from baseline grouping school names -> exact OSPI 2025-26 schoolname
OSPI_NAME_MAP = {
    "John Hay Elementary School": "John Hay Elementary School",
    "Queen Anne Elementary School": "Queen Anne Elementary",
    "Licton Springs K-8": "Licton Springs K-8",
    "Salmon Bay K-8": "Salmon Bay K-8 School",
    "Sacajawea Elementary School": "Sacajawea Elementary School",
    "John Rogers Elementary School": "John Rogers Elementary School",
    "Rainier View Elementary School": "Rainier View Elementary School",
    "Rising Star Elementary School": "Rising Star Elementary School",
    "Stevens Elementary School": "Stevens Elementary School",
    "Montlake Elementary School": "Montlake Elementary School",
    "Orca K-8": "Orca K-8 School",
    "Martin Luther King Jr. Elementary School": "Martin Luther King Jr. Elementary School",
    "Mercer International Middle School": "Mercer International Middle School",
    "Decatur Elementary School": "Stephen Decatur Elementary School",
    "View Ridge Elementary School": "View Ridge Elementary School",
    "Sanislo Elementary School": "Sanislo Elementary School",
    "Highland Park Elementary School": "Highland Park Elementary School",
    "Sandpoint Elementary School": "Sand Point Elementary",
    "Laurelhurst Elementary School": "Laurelhurst Elementary School",
    "Cedar Park Elementary School": "Cedar Park Elementary School",
    "James Baldwin Elementary School": "James Baldwin Elementary School",
}

GRADE_KEYS_K5 = ["Kindergarten", "1st Grade", "2nd Grade", "3rd Grade", "4th Grade", "5th Grade"]
GRADE_KEYS_68 = ["6th Grade", "7th Grade", "8th Grade"]


def to_int(val: Any) -> int:
    if val is None or val == "":
        return 0
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return 0


def parse_pct(val: Any, dat: Any = None) -> tuple[float | None, str | None]:
    """Parse OSPI percentage or censored dat string (e.g., '>97.90%', '<5.0%')."""
    raw = val if (val is not None and str(val).strip() != "") else dat
    if raw is None or str(raw).strip() == "":
        return None, None
    s = str(raw).strip()
    if s in {"N<10", "Suppressed", "No Students"}:
        return None, s
    censor_note = None
    if s.startswith(">") or s.startswith("<"):
        censor_note = s
        s = s[1:].strip()
    s = s.replace("%", "")
    try:
        v = float(s)
        return round(v / 100.0 if v > 1.0 else v, 4), censor_note
    except ValueError:
        return None, str(raw)


def estimate_singletons_and_splits(grade_counts: dict[str, int], wss: dict) -> dict:
    """
    Estimate K-5 singleton grades and split-class pressure directly from grade-by-grade
    OSPI enrollment counts, calibrated to SPS Dec 7 QAE (186 -> 2 splits, 4 singletons)
    and John Hay (216 -> 5 splits, 0 singletons).

    Mechanics:
    - A grade is a singleton when 1 <= n_g <= singleton_ceiling (K-3: 26, 4-5: 29)
      so a single teacher can carry the grade (possibly shedding a few overflow pupils).
    - Split-class pressure occurs whenever a grade falls in the fractional-section band
      (too large for 1 standalone room, too small to fund 2 full rooms under SPS WSS
      ~23.5 avg elementary classroom divisor) OR when total WSS-funded classrooms fall
      short of sum(ceil(n_g / cap_g)).
    """
    cap_k3 = 24
    cap_45 = 28
    singleton_k3 = 26
    singleton_45 = 29

    singleton_grades = 0
    singleton_students = 0
    fractional_grades = 0
    total_k5 = 0
    standalone_rooms_needed = 0

    for g in GRADE_KEYS_K5:
        n = grade_counts.get(g, 0)
        if n <= 0:
            continue
        total_k5 += n
        is_k3 = g in GRADE_KEYS_K5[:4]
        cap = cap_k3 if is_k3 else cap_45
        s_ceil = singleton_k3 if is_k3 else singleton_45
        standalone_rooms_needed += math.ceil(n / cap)
        if n <= s_ceil:
            singleton_grades += 1
            singleton_students += n
        # Fractional-section band: leaves a non-trivial remainder above whole rooms
        rem = n % cap
        if (n > cap and 4 <= rem <= int(cap * 0.78)) or (0 < n < int(cap * 0.65)):
            fractional_grades += 1

    if total_k5 == 0:
        return {
            "k5_enrollment_ospi": 0,
            "estimated_singleton_grades_k5": 0,
            "estimated_split_classrooms_k5": 0,
            "estimated_split_student_share": 0.0,
            "estimated_singleton_student_share": 0.0,
            "provenance": "derived_from_ospi_grade_counts",
        }

    # WSS funded homerooms across K-5 (~23.5 students/homeroom effective district average)
    funded_rooms = max(1, round(total_k5 / 23.5))
    room_shortfall = max(0, standalone_rooms_needed - funded_rooms)
    # Each room shortfall creates ~1-1.5 split classrooms across adjacent grades
    estimated_splits = min(5, max(room_shortfall, fractional_grades // 2))
    # Very small schools (<130 K-5) typically combine adjacent small grades into 2-4 splits
    if total_k5 < 130:
        estimated_splits = max(estimated_splits, min(4, math.ceil((6 - funded_rooms))))

    split_student_share = round(min(1.0, (estimated_splits * 23.0) / total_k5), 4)
    singleton_student_share = round(min(1.0, singleton_students / total_k5), 4)

    return {
        "k5_enrollment_ospi": total_k5,
        "estimated_wss_funded_homerooms_k5": funded_rooms,
        "estimated_standalone_rooms_needed_k5": standalone_rooms_needed,
        "estimated_singleton_grades_k5": singleton_grades,
        "estimated_split_classrooms_k5": estimated_splits,
        "estimated_split_student_share": split_student_share,
        "estimated_singleton_student_share": singleton_student_share,
        "provenance": "derived_from_ospi_grade_counts",
    }


def main() -> None:
    baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    ospi_raw = json.loads(OSPI_RAW_PATH.read_text(encoding="utf-8"))
    wss = json.loads(WSS_PATH.read_text(encoding="utf-8"))

    # Index OSPI enrollment by schoolname -> gradelevel -> row
    enroll_by_school: dict[str, dict[str, dict]] = {}
    for row in ospi_raw["enrollment_rows"]:
        sn = row.get("schoolname", "")
        gl = row.get("gradelevel", "")
        enroll_by_school.setdefault(sn, {})[gl] = row

    # Index OSPI assessments by schoolname -> (studentgroup, testsubject) -> (pct, note)
    assess_by_school: dict[str, dict[str, dict[str, tuple[float | None, str | None]]]] = {}
    for row in ospi_raw["assessment_rows"]:
        sn = row.get("schoolname", "")
        sg = row.get("studentgroup", "")
        subj = row.get("testsubject", "")
        pct, note = parse_pct(row.get("percent_consistent_grade"), row.get("dat"))
        assess_by_school.setdefault(sn, {}).setdefault(sg, {})[subj] = (pct, note)

    dec7_qae = baseline["qae_john_hay_handout_dec7"]["qae"]
    dec7_jh = baseline["qae_john_hay_handout_dec7"]["john_hay"]

    compiled_groupings = []
    audit_summary = {"total_schools": 0, "ospi_matched": 0, "total_students_all_grades": 0, "total_k5_students": 0}

    for grp in baseline["proposed_groupings_10"]:
        grp_schools = []
        for s_ref in grp["schools"]:
            audit_summary["total_schools"] += 1
            bname = s_ref["name"]
            ospi_name = OSPI_NAME_MAP[bname]
            grades_map = enroll_by_school.get(ospi_name, {})
            all_row = grades_map.get("All Grades", {})
            if all_row:
                audit_summary["ospi_matched"] += 1

            total_all = to_int(all_row.get("all_students"))
            audit_summary["total_students_all_grades"] += total_all

            grade_counts = {}
            for g in GRADE_KEYS_K5 + GRADE_KEYS_68 + ["Pre-Kindergarten"]:
                if g in grades_map:
                    grade_counts[g] = to_int(grades_map[g].get("all_students"))

            k5_total = sum(grade_counts.get(g, 0) for g in GRADE_KEYS_K5)
            g68_total = sum(grade_counts.get(g, 0) for g in GRADE_KEYS_68)
            prek_total = grade_counts.get("Pre-Kindergarten", 0)
            audit_summary["total_k5_students"] += k5_total

            def ratio(field: str) -> float | None:
                if total_all <= 0:
                    return None
                return round(to_int(all_row.get(field)) / total_all, 4)

            demographics = {
                "all_students_ospi_2025_26": total_all,
                "k5_students_ospi_2025_26": k5_total,
                "g68_students_ospi_2025_26": g68_total,
                "prek_students_ospi_2025_26": prek_total,
                "low_income_count": to_int(all_row.get("low_income")),
                "low_income_pct": ratio("low_income"),
                "ell_count": to_int(all_row.get("english_language_learners")),
                "ell_pct": ratio("english_language_learners"),
                "sped_count": to_int(all_row.get("students_with_disabilities")),
                "sped_pct": ratio("students_with_disabilities"),
                "homeless_mckinney_vento_count": to_int(all_row.get("homeless")),
                "homeless_mckinney_vento_pct": ratio("homeless"),
                "highly_capable_count": to_int(all_row.get("highly_capable")),
                "highly_capable_pct": ratio("highly_capable"),
                "mobile_pct": ratio("mobile"),
                "bipoc_pct": round(1.0 - (ratio("white") or 0.0), 4) if total_all > 0 else None,
                "provenance": "ospi_wvqy_yp3m_2025_26",
            }

            assess = assess_by_school.get(ospi_name, {})

            def get_assess(sg: str, subj: str) -> float | None:
                return assess.get(sg, {}).get(subj, (None, None))[0]

            def get_assess_note(sg: str, subj: str) -> str | None:
                return assess.get(sg, {}).get(subj, (None, None))[1]

            sbac_2025_26 = {
                "all_students_ela_pct": get_assess("All Students", "ELA"),
                "all_students_ela_note": get_assess_note("All Students", "ELA"),
                "all_students_math_pct": get_assess("All Students", "Math"),
                "all_students_math_note": get_assess_note("All Students", "Math"),
                "low_income_math_pct": get_assess("Low-Income", "Math"),
                "sped_math_pct": get_assess("Students with Disabilities", "Math"),
                "ell_math_pct": get_assess("English Language Learners", "Math"),
                "provenance": "ospi_fusr_6kv7_2025_26",
            }

            # Structure & classroom incidence
            derived_struct = estimate_singletons_and_splits(grade_counts, wss)
            classroom_structure = dict(derived_struct)

            # Override QAE & John Hay with exact verified Dec 7 SPS handout figures while preserving OSPI comparison
            dec7_override = None
            if ospi_name == "Queen Anne Elementary":
                dec7_override = dec7_qae
            elif ospi_name == "John Hay Elementary School":
                dec7_override = dec7_jh

            if dec7_override is not None:
                e_k5 = dec7_override["enrollment_k5"]
                splits = dec7_override["split_classrooms"]
                singletons = dec7_override["singleton_grades"]
                classroom_structure.update(
                    {
                        "observed_k5_enrollment_dec7": e_k5,
                        "observed_split_classrooms_dec7": splits,
                        "observed_singleton_grades_dec7": singletons,
                        "split_student_share": round(min(1.0, (splits * 23.0) / e_k5), 4),
                        "singleton_student_share": round(min(1.0, (singletons / 6.0)), 4),
                        "active_source": "observed_dec7_sps_handout",
                    }
                )
            else:
                classroom_structure.update(
                    {
                        "observed_k5_enrollment_dec7": None,
                        "observed_split_classrooms_dec7": None,
                        "observed_singleton_grades_dec7": None,
                        "split_student_share": derived_struct["estimated_split_student_share"],
                        "singleton_student_share": derived_struct["estimated_singleton_student_share"],
                        "active_source": "derived_from_ospi_grade_counts",
                    }
                )

            school_record = {
                "baseline_name": bname,
                "ospi_name": ospi_name,
                "school_code": all_row.get("schoolcode"),
                "role": s_ref["role"],
                "grade_band": s_ref["grade_band"],
                "grade_counts_ospi_2025_26": grade_counts,
                "demographics": demographics,
                "sbac_2025_26": sbac_2025_26,
                "classroom_structure": classroom_structure,
                "dec7_handout_details": dec7_override,
            }
            grp_schools.append(school_record)

        # Combined grouping summary (note: exclude Mercer MS 6-8 from K-5 sum when computing K-5 merged size)
        k5_sum = sum(
            (s["dec7_handout_details"]["enrollment_k5"] if s["dec7_handout_details"] else s["demographics"]["k5_students_ospi_2025_26"])
            for s in grp_schools
            if s["role"] != "neighborhood_receiving_6_8"
        )
        all_sum = sum(s["demographics"]["all_students_ospi_2025_26"] for s in grp_schools)

        compiled_groupings.append(
            {
                "grouping_id": grp["grouping_id"],
                "name": grp["name"],
                "region": grp["region"],
                "grade_band": grp["grade_band"],
                "option_or_k8_affected": grp["option_or_k8_affected"],
                "combined_k5_enrollment": k5_sum,
                "combined_all_grades_enrollment": all_sum,
                "schools": grp_schools,
            }
        )

    output = {
        "metadata": {
            "version": "0.1.0",
            "created": "2026-12-07",
            "ospi_sources": ospi_raw["metadata"],
            "audit_summary": audit_summary,
        },
        "groupings": compiled_groupings,
    }

    OUTPUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"Built {OUTPUT_PATH}")
    print(f"Audit: {audit_summary}")
    for g in compiled_groupings:
        s_str = ", ".join(
            f"{s['ospi_name']} (all={s['demographics']['all_students_ospi_2025_26']}, K5={s['demographics']['k5_students_ospi_2025_26']}, LI={round((s['demographics']['low_income_pct'] or 0)*100)}%, SpEd={round((s['demographics']['sped_pct'] or 0)*100)}%, ELL={round((s['demographics']['ell_pct'] or 0)*100)}%, MV={s['demographics']['homeless_mckinney_vento_count']}, Math={round((s['sbac_2025_26']['all_students_math_pct'] or 0)*100)}%)"
            for s in g["schools"]
        )
        print(f"  G{g['grouping_id']:02d} [{g['name']}]: {s_str}")


if __name__ == "__main__":
    main()
