#!/usr/bin/env bash
set -euo pipefail

# Reproduce all QAE, John Hay, and SPS historical enrollment CSVs and charts
# (1990-91 through 2026-27, Pre-K excluded).
#
# Dependencies: Python 3.10+, requests, matplotlib, numpy
#   pip install -r requirements.txt

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "1/4 Fetching raw NCES CCD (1990-2024) + OSPI Report Card (2014-2025)..."
python3 scripts/fetch_qae_johnhay_timeseries.py

echo "2/4 Stripping Pre-K across all years and appending 2026-27 handout counts..."
python3 scripts/build_k5_timeseries_1990_2026.py

echo "3/4 Rendering 3-panel historical enrollment chart (1990-91 to 2026-27)..."
python3 scripts/plot_k5_timeseries_1990_2026.py

echo "4/5 Fetching & rendering K-5 grade-by-grade chart (2014-15 to 2025-26)..."
python3 scripts/build_and_plot_by_grade.py

echo "5/6 Rendering WSS-implied classroom regime heatmap (2014-15 to 2026-27)..."
python3 scripts/plot_classroom_regimes.py

echo "6/7 Running cohort-survival & birth-to-K projection model (2026-27 to 2031-32)..."
python3 scripts/cohort_survival_projections.py

echo "7/8 Comparing projections against official SPS / FLO Analytics 2024 forecasts..."
python3 scripts/compare_with_flo_forecasts.py

echo "8/8 Generating Option vs. Neighborhood closure-threat infographic (72 SPS schools)..."
python3 scripts/analyze_option_vs_nbhd.py

echo "Done. Outputs:"
ls -lh \
  data/qae_johnhay_sps_enrollment_1990_2025.csv \
  data/qae_johnhay_sps_k5_enrollment_1990_2026.csv \
  data/qae_johnhay_by_grade_2014_2025.csv \
  data/qae_johnhay_projections_2026_2031.csv \
  data/qae_johnhay_projection_grades_2026_2031.csv \
  data/qae_johnhay_cohort_params.json \
  data/sps_flo_2024_forecasts.csv \
  data/sps_option_vs_nbhd_2022_2025.csv \
  docs/assets/qae_johnhay_sps_k5_enrollment_1990_2026.png \
  docs/assets/qae_johnhay_by_grade_2014_2025.png \
  docs/assets/qae_johnhay_classroom_regimes_2014_2026.png \
  docs/assets/qae_johnhay_projections_2026_2031.png \
  docs/assets/qae_johnhay_vs_flo_forecasts.png \
  docs/assets/qae_johnhay_option_closure_infographic.png
