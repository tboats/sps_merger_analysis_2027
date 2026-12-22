# QAE & John Hay Enrollment Time Series — Reproducibility Guide

Snapshot date: **2026-12-19**  
Google Doc: [QAE & John Hay Elementary Enrollment Trends (1990–91 to 2026–27, Pre-K Excluded)](https://docs.google.com/document/d/1p47yCsCWX_2oU06aCTDTAdMbGt-wBmKmGEu4CnUf7g0/edit)

## One-Command Reproduction

Requires Python 3.10+ with `requests`, `matplotlib`, and `numpy` (all included in `requirements.txt`). No API keys are required.

```bash
pip install -r requirements.txt
bash scripts/run_qae_johnhay_enrollment.sh
```

This runs, in order:
1. `scripts/fetch_qae_johnhay_timeseries.py` → `data/qae_johnhay_sps_enrollment_1990_2025.csv`
2. `scripts/build_k5_timeseries_1990_2026.py` → `data/qae_johnhay_sps_k5_enrollment_1990_2026.csv`
3. `scripts/plot_k5_timeseries_1990_2026.py` → `docs/assets/qae_johnhay_sps_k5_enrollment_1990_2026.png`
4. `scripts/build_and_plot_by_grade.py` → `data/qae_johnhay_by_grade_2014_2025.csv` & `docs/assets/qae_johnhay_by_grade_2014_2025.png`
5. `scripts/plot_classroom_regimes.py` → `docs/assets/qae_johnhay_classroom_regimes_2014_2026.png` (WSS-implied classroom-regime heatmap + Dec 2026 actual handout anchor)
6. `scripts/cohort_survival_projections.py` → `data/qae_johnhay_projections_2026_2031.csv`, `data/qae_johnhay_projection_grades_2026_2031.csv`, `data/qae_johnhay_cohort_params.json`, & `docs/assets/qae_johnhay_projections_2026_2031.png` (grade-by-grade cohort-survival + WA DOH King County birth-to-K projection model)
7. `scripts/compare_with_flo_forecasts.py` → `data/sps_flo_2024_forecasts.csv` & `docs/assets/qae_johnhay_vs_flo_forecasts.png` (comparison vs. official SPS / FLO Analytics April 2024 Tables A-1 to A-4)
8. `scripts/analyze_option_vs_nbhd.py` → `data/sps_option_vs_nbhd_2022_2025.csv` & `docs/assets/qae_johnhay_option_closure_infographic.png` (Option vs. Neighborhood closure-threat test, K-class decomposition & grade-by-grade HCC analysis across 72 SPS schools)

Frozen snapshot CSVs are committed under `data/` so anyone can diff a fresh live pull against the 2026-12-19 snapshot (OSPI occasionally revises historic counts).

## Exact External Sources & Identifiers

| Span | Source | Endpoint / Dataset ID | Identifiers |
| :--- | :--- | :--- | :--- |
| 1990–91 to 2013–14 | NCES Common Core of Data via Urban Institute Education Data API | `https://educationdata.urban.org/api/v1/schools/ccd/directory/{year}/`, `.../school-districts/ccd/directory/{year}/`, and `.../grade-pk/` | SPS LEA ID: `5307710`; John Hay: `530771001192`; QAE: `530771003318` |
| 2014–15 to 2025–26 | WA OSPI Report Card Enrollment (Final) | `https://data.wa.gov/resource/rxjk-6ieq.json` | `districtname='Seattle School District No. 1'`, `schoolname` in `('John Hay Elementary School', 'Queen Anne Elementary')` |
| 2026–27 (current) | SPS Dec 7, 2026 Proposed School Mergers handout (Shuldiner) | Manual input (not yet on OSPI Report Card) | K–5: John Hay `216`, QAE `186`, Combined `402`; SPS district context `~49,500` ("below 50,000") |

## Known Data Quirks & Handling

- **Pre-K Stripping:**
  - NCES CCD years (`1990–91` to `2013–14`) subtract positive `grade-pk` counts where reported.
  - OSPI years (`2014–15` to `2025–26`) subtract `gradelevel='Pre-Kindergarten'` from `All Grades`.
  - Audited Pre-K removed counts are saved in `john_hay_pk_removed`, `qae_pk_removed`, and `sps_pk_removed` inside `data/qae_johnhay_sps_k5_enrollment_1990_2026.csv`.
- **2014–15 & 2015–16 Kindergarten Split:** OSPI split Kindergarten into `'Kindergarten'` and `'Half-day Kindergarten'` in those two years. `scripts/build_and_plot_by_grade.py` sums both rows so grade-level totals match `All Grades` exactly.
- **2021–22 QAE VOPP Anomaly:** Queen Anne Elementary temporarily hosted part of SPS's Virtual Option Pilot Program (VOPP), inflating official QAE headcount to `489` OSPI (`480` NCES) for one school year only. Charts plot `2021–22` with hollow markers and dotted bridges.
- **2024–25 NCES vs. OSPI Difference:** NCES CCD directory counts for `2024–25` exclude Pre-K (`JH: 257`, `QAE: 159`), matching OSPI K–5 (`JH: 258`, `QAE: 159`) within 1 student.
