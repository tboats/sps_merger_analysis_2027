#!/usr/bin/env python3
"""
Build a Pre-K-stripped historical enrollment time series (1990-91 through 2026-27):
  - John Hay Elementary School (K-5)
  - Queen Anne Elementary (K-5)
  - Combined (QAE + John Hay, K-5)
  - Seattle Public Schools (SPS) overall (K-12, Pre-K stripped)

Sources:
  - 1990-91 to 2013-14: NCES CCD via Urban Institute Education Data API
    (total directory enrollment minus grade-pk enrollment when reported)
  - 2014-15 to 2025-26: WA OSPI Report Card (data.wa.gov rxjk-6ieq)
    (All Grades minus Pre-Kindergarten)
  - 2026-27: SPS Dec 7, 2026 merger handout (Shuldiner) K-5 counts
    (John Hay: 216, QAE: 186, Combined: 402); SPS total ~49,500 (approx. district context)

Outputs:
  - Projects/seattle-school-mergers/data/qae_johnhay_sps_k5_enrollment_1990_2026.csv
"""

import csv
import pathlib
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_PREV_CSV = DATA_DIR / "qae_johnhay_sps_enrollment_1990_2025.csv"
OUT_CSV = DATA_DIR / "qae_johnhay_sps_k5_enrollment_1990_2026.csv"

LEAID_SPS = "5307710"
NCESSCH_JH = "530771001192"
NCESSCH_QAE = "530771003318"


def fetch_json(url: str, params: dict | None = None, timeout: int = 25):
    try:
        r = requests.get(url, params=params, timeout=timeout)
        if r.status_code != 200:
            return None
        return r.json()
    except Exception as e:
        print(f"  WARN: {url} failed: {e}")
        return None


def fetch_nces_pk_year(year: int) -> dict:
    rec = {"year": year, "sps_pk": 0, "jh_pk": 0, "qae_pk": 0}
    # District PK
    d = fetch_json(
        f"https://educationdata.urban.org/api/v1/school-districts/ccd/enrollment/{year}/grade-pk/",
        {"leaid": LEAID_SPS},
    )
    if d and d.get("results"):
        val = d["results"][0].get("enrollment")
        if isinstance(val, (int, float)) and val > 0:
            rec["sps_pk"] = int(val)

    # JH PK
    jh = fetch_json(
        f"https://educationdata.urban.org/api/v1/schools/ccd/enrollment/{year}/grade-pk/",
        {"ncessch": NCESSCH_JH},
    )
    if jh and jh.get("results"):
        val = jh["results"][0].get("enrollment")
        if isinstance(val, (int, float)) and val > 0:
            rec["jh_pk"] = int(val)

    # QAE PK (only exists 2010+)
    if year >= 2010:
        qae = fetch_json(
            f"https://educationdata.urban.org/api/v1/schools/ccd/enrollment/{year}/grade-pk/",
            {"ncessch": NCESSCH_QAE},
        )
        if qae and qae.get("results"):
            val = qae["results"][0].get("enrollment")
            if isinstance(val, (int, float)) and val > 0:
                rec["qae_pk"] = int(val)

    return rec


def fetch_ospi_pk() -> dict:
    url = "https://data.wa.gov/resource/rxjk-6ieq.json"
    out = {"sps_pk": {}, "jh_pk": {}, "qae_pk": {}, "sps_all": {}, "jh_all": {}, "qae_all": {}}

    # Schools
    rows_s = fetch_json(url, {
        "$where": (
            "districtname = 'Seattle School District No. 1' "
            "AND schoolname in ('John Hay Elementary School', 'Queen Anne Elementary') "
            "AND gradelevel in ('All Grades', 'Pre-Kindergarten')"
        ),
        "$limit": 200,
    }) or []
    for r in rows_s:
        yr = int(r["schoolyear"].split("-")[0])
        val = int(r["all_students"]) if r.get("all_students") not in (None, "") else 0
        gl = r.get("gradelevel")
        sn = r.get("schoolname")
        if sn == "John Hay Elementary School":
            out["jh_all" if gl == "All Grades" else "jh_pk"][yr] = val
        elif sn == "Queen Anne Elementary":
            out["qae_all" if gl == "All Grades" else "qae_pk"][yr] = val

    # District
    rows_d = fetch_json(url, {
        "$where": (
            "organizationlevel = 'District' "
            "AND districtname = 'Seattle School District No. 1' "
            "AND gradelevel in ('All Grades', 'Pre-Kindergarten')"
        ),
        "$limit": 100,
    }) or []
    for r in rows_d:
        yr = int(r["schoolyear"].split("-")[0])
        val = int(r["all_students"]) if r.get("all_students") not in (None, "") else 0
        gl = r.get("gradelevel")
        out["sps_all" if gl == "All Grades" else "sps_pk"][yr] = val

    return out


def main() -> None:
    # Load baseline raw CSV (1990-2025)
    prev = {}
    with open(RAW_PREV_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            prev[int(r["year"])] = r

    # Fetch NCES PK for 1990..2013
    nces_years = list(range(1990, 2014))
    print(f"Fetching NCES CCD grade-pk for {nces_years[0]}..{nces_years[-1]}...")
    nces_pk = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_nces_pk_year, y): y for y in nces_years}
        for f in as_completed(futs):
            rec = f.result()
            nces_pk[rec["year"]] = rec

    print("Fetching OSPI rxjk-6ieq All Grades & Pre-Kindergarten (2014-15..2025-26)...")
    ospi = fetch_ospi_pk()

    rows = []
    for y in range(1990, 2026):
        sy = f"{y}-{str(y + 1)[-2:]}"
        if y <= 2013:
            p = prev[y]
            jh_all = int(p["nces_john_hay"]) if p["nces_john_hay"] else None
            qae_all = int(p["nces_qae"]) if p["nces_qae"] else None
            sps_all = int(p["nces_sps"]) if p["nces_sps"] else None
            pk = nces_pk[y]
            jh_pk, qae_pk, sps_pk = pk["jh_pk"], pk["qae_pk"], pk["sps_pk"]
            src = "NCES_CCD_exPK"
        else:
            jh_all = ospi["jh_all"].get(y)
            qae_all = ospi["qae_all"].get(y)
            sps_all = ospi["sps_all"].get(y)
            jh_pk = ospi["jh_pk"].get(y, 0)
            qae_pk = ospi["qae_pk"].get(y, 0)
            sps_pk = ospi["sps_pk"].get(y, 0)
            src = "OSPI_ReportCard_exPK"

        jh_k5 = (jh_all - jh_pk) if jh_all is not None else None
        qae_k5 = (qae_all - qae_pk) if qae_all is not None else None
        sps_k12 = (sps_all - sps_pk) if sps_all is not None else None
        comb_k5 = (jh_k5 + (qae_k5 or 0)) if jh_k5 is not None else None
        pct = round(100.0 * comb_k5 / sps_k12, 3) if (comb_k5 is not None and sps_k12) else None

        rows.append({
            "year": y,
            "school_year": sy,
            "john_hay_k5": jh_k5,
            "qae_k5": qae_k5,
            "qae_plus_jh_k5": comb_k5,
            "sps_k12": sps_k12,
            "qae_jh_pct_of_sps": pct,
            "john_hay_pk_removed": jh_pk,
            "qae_pk_removed": qae_pk,
            "sps_pk_removed": sps_pk,
            "source": src,
        })

    # Append 2026-27 from Shuldiner Dec 7, 2026 handout
    rows.append({
        "year": 2026,
        "school_year": "2026-27",
        "john_hay_k5": 216,
        "qae_k5": 186,
        "qae_plus_jh_k5": 402,
        "sps_k12": 49500,  # Approx district context ("below 50,000")
        "qae_jh_pct_of_sps": round(100.0 * 402 / 49500, 3),
        "john_hay_pk_removed": 0,
        "qae_pk_removed": 0,
        "sps_pk_removed": 0,
        "source": "SPS_Handout_Dec2026_K5_SPSapprox",
    })

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nWrote {len(rows)} rows to {OUT_CSV}")
    print(f"\n{'SY':<8} {'JH_K5':>6} {'QAE_K5':>6} {'Comb':>6} {'SPS_K12':>8} {'%SPS':>6} | {'JH_PK':>5} {'QAE_PK':>6} {'SPS_PK':>6}  Source")
    for r in rows:
        def fmt(v):
            return "" if v is None else str(v)
        print(
            f"{r['school_year']:<8} {fmt(r['john_hay_k5']):>6} {fmt(r['qae_k5']):>6} "
            f"{fmt(r['qae_plus_jh_k5']):>6} {fmt(r['sps_k12']):>8} {fmt(r['qae_jh_pct_of_sps']):>6} | "
            f"{r['john_hay_pk_removed']:>5} {r['qae_pk_removed']:>6} {r['sps_pk_removed']:>6}  {r['source']}"
        )


if __name__ == "__main__":
    main()
