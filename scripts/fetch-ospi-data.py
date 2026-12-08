#!/usr/bin/env python3
"""
Fetch live 2025-26 OSPI Washington State Report Card Enrollment and Assessment
data from data.wa.gov Socrata API for all 21 Seattle Public Schools proposed
for 2027-28 consolidation.

Datasets (verified 2026-12-07):
- wvqy-yp3m: Report Card Enrollment 2025-26 School Year - Final
- fusr-6kv7: Report Card Assessment Data 2025-26 School Year
"""

import json
import pathlib
import sys
import requests

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_PATH = DATA_DIR / "ospi-raw-2025-26.json"

ENROLLMENT_DATASET = "wvqy-yp3m"
ASSESSMENT_DATASET = "fusr-6kv7"

TARGET_OSPI_SCHOOL_NAMES = [
    "John Hay Elementary School",
    "Queen Anne Elementary",
    "Licton Springs K-8",
    "Salmon Bay K-8 School",
    "Sacajawea Elementary School",
    "John Rogers Elementary School",
    "Rainier View Elementary School",
    "Rising Star Elementary School",
    "Stevens Elementary School",
    "Montlake Elementary School",
    "Orca K-8 School",
    "Martin Luther King Jr. Elementary School",
    "Mercer International Middle School",
    "Stephen Decatur Elementary School",
    "View Ridge Elementary School",
    "Sanislo Elementary School",
    "Highland Park Elementary School",
    "Sand Point Elementary",
    "Laurelhurst Elementary School",
    "Cedar Park Elementary School",
    "James Baldwin Elementary School",
]


def fetch_socrata_rows(dataset_id: str, where_clause: str, limit: int = 5000) -> list[dict]:
    url = f"https://data.wa.gov/resource/{dataset_id}.json"
    params = {"$where": where_clause, "$limit": limit}
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    quoted = ", ".join(f"'{name}'" for name in TARGET_OSPI_SCHOOL_NAMES)

    print(f"Fetching 2025-26 OSPI Enrollment ({ENROLLMENT_DATASET}) for 21 schools...")
    enroll_where = f"districtname like '%Seattle%' AND schoolname in ({quoted})"
    enroll_rows = fetch_socrata_rows(ENROLLMENT_DATASET, enroll_where, limit=5000)
    print(f"  Retrieved {len(enroll_rows)} enrollment rows.")

    print(f"Fetching 2025-26 OSPI Assessment ({ASSESSMENT_DATASET}) for 21 schools...")
    assess_where = (
        f"districtname like '%Seattle%' AND schoolname in ({quoted}) "
        f"AND gradelevel='All Grades' AND testadministration='SBAC' "
        f"AND studentgroup in ('All Students', 'Low-Income', 'Students with Disabilities', 'English Language Learners')"
    )
    assess_rows = fetch_socrata_rows(ASSESSMENT_DATASET, assess_where, limit=5000)
    print(f"  Retrieved {len(assess_rows)} assessment rows.")

    found_enroll = sorted(set(r.get("schoolname", "") for r in enroll_rows))
    found_assess = sorted(set(r.get("schoolname", "") for r in assess_rows))
    missing_enroll = sorted(set(TARGET_OSPI_SCHOOL_NAMES) - set(found_enroll))
    missing_assess = sorted(set(TARGET_OSPI_SCHOOL_NAMES) - set(found_assess))

    print(f"  Schools matched in Enrollment: {len(found_enroll)}/21 (missing: {missing_enroll})")
    print(f"  Schools matched in Assessment: {len(found_assess)}/21 (missing: {missing_assess})")

    payload = {
        "metadata": {
            "source_portal": "https://data.wa.gov/",
            "enrollment_dataset_id": ENROLLMENT_DATASET,
            "enrollment_dataset_name": "Report Card Enrollment 2025-26 School Year - Final",
            "assessment_dataset_id": ASSESSMENT_DATASET,
            "assessment_dataset_name": "Report Card Assessment Data 2025-26 School Year",
            "schools_requested": len(TARGET_OSPI_SCHOOL_NAMES),
            "schools_found_enrollment": len(found_enroll),
            "schools_found_assessment": len(found_assess),
            "missing_enrollment": missing_enroll,
            "missing_assessment": missing_assess,
        },
        "enrollment_rows": enroll_rows,
        "assessment_rows": assess_rows,
    }

    OUTPUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved raw OSPI data to {OUTPUT_PATH}")
    if missing_enroll:
        sys.exit(1)


if __name__ == "__main__":
    main()
