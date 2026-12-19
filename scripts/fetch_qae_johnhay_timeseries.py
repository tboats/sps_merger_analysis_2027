#!/usr/bin/env python3
"""
Fetch historical enrollment time series (1990-91 through 2025-26) for:
  - John Hay Elementary School (NCES ID: 530771001192)
  - Queen Anne Elementary (NCES ID: 530771003318)
  - Seattle Public Schools district total (NCES LEA ID: 5307710)

Sources:
  1. Urban Institute Education Data Portal (NCES CCD Directory API), fall years 1990..2024
  2. Washington OSPI Report Card Enrollment (data.wa.gov Socrata rxjk-6ieq), 2014-15..2025-26

Notes:
  - Fall year Y corresponds to school year Y-(Y+1), e.g. 1990 = 1990-91, 2025 = 2025-26.
  - Saves raw and merged CSV outputs to Projects/seattle-school-mergers/data/.
"""

import csv
import json
import pathlib
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUT_CSV = DATA_DIR / "qae_johnhay_sps_enrollment_1990_2025.csv"
OUT_JSON = DATA_DIR / "qae_johnhay_sps_enrollment_raw.json"

LEAID_SPS = "5307710"
NCESSCH_JOHN_HAY = "530771001192"
NCESSCH_QAE = "530771003318"


def fetch_json(url: str, params: dict | None = None, timeout: int = 30) -> dict | list | None:
    try:
        r = requests.get(url, params=params, timeout=timeout)
        if r.status_code != 200:
            return None
        return r.json()
    except Exception as e:
        print(f"  WARN: {url} failed: {e}")
        return None


def fetch_nces_year(year: int) -> dict:
    rec = {
        "year": year,
        "school_year": f"{year}-{str(year + 1)[-2:]}",
        "nces_sps": None,
        "nces_sps_schools": None,
        "nces_john_hay": None,
        "nces_qae": None,
    }
    # District
    d_url = f"https://educationdata.urban.org/api/v1/school-districts/ccd/directory/{year}/"
    d = fetch_json(d_url, {"leaid": LEAID_SPS})
    if d and d.get("results"):
        row = d["results"][0]
        rec["nces_sps"] = row.get("enrollment")
        rec["nces_sps_schools"] = row.get("number_of_schools")

    # John Hay
    s_url = f"https://educationdata.urban.org/api/v1/schools/ccd/directory/{year}/"
    jh = fetch_json(s_url, {"ncessch": NCESSCH_JOHN_HAY})
    if jh and jh.get("results"):
        rec["nces_john_hay"] = jh["results"][0].get("enrollment")

    # Queen Anne Elementary
    qae = fetch_json(s_url, {"ncessch": NCESSCH_QAE})
    if qae and qae.get("results"):
        rec["nces_qae"] = qae["results"][0].get("enrollment")

    return rec


def fetch_ospi_multi_year() -> dict:
    url = "https://data.wa.gov/resource/rxjk-6ieq.json"
    out = {"sps": {}, "john_hay": {}, "qae": {}, "qae_2021_22_grades": []}

    # Schools
    params_s = {
        "$where": (
            "districtname = 'Seattle School District No. 1' "
            "AND schoolname in ('John Hay Elementary School', 'Queen Anne Elementary') "
            "AND gradelevel = 'All Grades'"
        ),
        "$limit": 200,
    }
    rows_s = fetch_json(url, params_s) or []
    for r in rows_s:
        sy = r.get("schoolyear")
        yr = int(sy.split("-")[0])
        val = int(r["all_students"]) if r.get("all_students") not in (None, "") else None
        if r.get("schoolname") == "John Hay Elementary School":
            out["john_hay"][yr] = val
        elif r.get("schoolname") == "Queen Anne Elementary":
            out["qae"][yr] = val

    # District
    params_d = {
        "$where": (
            "organizationlevel = 'District' "
            "AND districtname = 'Seattle School District No. 1' "
            "AND gradelevel = 'All Grades'"
        ),
        "$limit": 100,
    }
    rows_d = fetch_json(url, params_d) or []
    for r in rows_d:
        sy = r.get("schoolyear")
        yr = int(sy.split("-")[0])
        val = int(r["all_students"]) if r.get("all_students") not in (None, "") else None
        out["sps"][yr] = val

    # Grade-level check for QAE 2021-22 anomaly
    params_qae_21 = {
        "$where": (
            "districtname = 'Seattle School District No. 1' "
            "AND schoolname = 'Queen Anne Elementary' "
            "AND schoolyear = '2021-22'"
        ),
        "$limit": 50,
    }
    out["qae_2021_22_grades"] = fetch_json(url, params_qae_21) or []

    return out


def main() -> None:
    years = list(range(1990, 2025))
    print(f"Fetching NCES CCD data via Urban Institute API for {years[0]}..{years[-1]}...")
    nces_by_year = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_nces_year, y): y for y in years}
        for f in as_completed(futs):
            rec = f.result()
            nces_by_year[rec["year"]] = rec

    print("Fetching OSPI Report Card multi-year data (rxjk-6ieq)...")
    ospi = fetch_ospi_multi_year()

    # Check QAE 2021-22 grade breakdown
    print("\nQAE 2021-22 grade breakdown from OSPI rxjk-6ieq:")
    for r in sorted(ospi["qae_2021_22_grades"], key=lambda x: x.get("gradelevel", "")):
        print(f"  grade={r.get('gradelevel'):>12}  all_students={r.get('all_students')}")

    all_years = sorted(set(years) | set(ospi["sps"].keys()))
    rows = []
    for y in all_years:
        sy = f"{y}-{str(y + 1)[-2:]}"
        n = nces_by_year.get(y, {})
        ospi_sps = ospi["sps"].get(y)
        ospi_jh = ospi["john_hay"].get(y)
        ospi_qae = ospi["qae"].get(y)

        # Primary series: NCES CCD for 1990-2024, OSPI for 2025 (or fallback if NCES missing)
        # Note: treat negative sentinel values (e.g. -1, -2, -9) in NCES as None
        def clean_nces(v):
            return v if (isinstance(v, (int, float)) and v >= 0) else None

        n_sps = clean_nces(n.get("nces_sps"))
        n_jh = clean_nces(n.get("nces_john_hay"))
        n_qae = clean_nces(n.get("nces_qae"))

        sps_val = n_sps if n_sps is not None else ospi_sps
        jh_val = n_jh if n_jh is not None else ospi_jh
        qae_val = n_qae if n_qae is not None else ospi_qae

        # Combined QAE + JH (note: before QAE opened in 2010-11, QAE is None/0 so combined = JH)
        qae_for_sum = qae_val if qae_val is not None else 0
        combined = (jh_val + qae_for_sum) if jh_val is not None else None
        share_pct = round(100.0 * combined / sps_val, 3) if (combined is not None and sps_val) else None

        source = "NCES_CCD" if n_sps is not None else "OSPI_ReportCard"
        rows.append({
            "year": y,
            "school_year": sy,
            "john_hay": jh_val,
            "qae": qae_val,
            "qae_plus_jh": combined,
            "sps_total": sps_val,
            "qae_jh_pct_of_sps": share_pct,
            "primary_source": source,
            "nces_john_hay": n_jh,
            "nces_qae": n_qae,
            "nces_sps": n_sps,
            "ospi_john_hay": ospi_jh,
            "ospi_qae": ospi_qae,
            "ospi_sps": ospi_sps,
        })

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    OUT_JSON.write_text(json.dumps({"rows": rows, "ospi_qae_2021_22_grades": ospi["qae_2021_22_grades"]}, indent=2), encoding="utf-8")
    print(f"\nWrote {len(rows)} rows to {OUT_CSV}")

    # Quick summary table
    print(f"\n{'SY':<8} {'JH':>6} {'QAE':>6} {'JH+QAE':>7} {'SPS':>7} {'%SPS':>6} | {'o_JH':>5} {'o_QAE':>5} {'o_SPS':>6}")
    for r in rows:
        def fmt(v):
            return "" if v is None else str(v)
        print(
            f"{r['school_year']:<8} {fmt(r['john_hay']):>6} {fmt(r['qae']):>6} "
            f"{fmt(r['qae_plus_jh']):>7} {fmt(r['sps_total']):>7} {fmt(r['qae_jh_pct_of_sps']):>6} | "
            f"{fmt(r['ospi_john_hay']):>5} {fmt(r['ospi_qae']):>5} {fmt(r['ospi_sps']):>6}"
        )


if __name__ == "__main__":
    main()
