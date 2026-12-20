---
title: "Methodology, Equations & Data Provenance"
order: 7
---

# Methodology, Mathematical Specification & Data Provenance

<!-- ⚠️ SOURCE-VERIFIED — Cross-referenced with scripts/fetch-ospi-data.py, scripts/build-sps-dataset.py, scripts/academic-model.py, scripts/operational-model.py, scripts/breakeven-solver.py, scripts/run-all-scenarios.py, and tests/test-models.py on 2026-12-07 -->

> **Version**: 0.1.0 | **Last reviewed**: 2026-12-07

---

## 1. Reproducible Pipeline Architecture

Every number and chart in this documentation suite is generated reproducibly from public datasets and deterministic-seeded Python scripts inside `Projects/seattle-school-mergers/`:

| Stage | Script | Inputs | Outputs |
| :-- | :-- | :-- | :-- |
| **1. Live OSPI Ingestion** | `scripts/fetch-ospi-data.py` | Live `data.wa.gov` Socrata API (`wvqy-yp3m`, `fusr-6kv7`) | `data/ospi-raw-2025-26.json` |
| **2. 21-School Normalization** | `scripts/build-sps-dataset.py` | `data/ospi-raw-2025-26.json`, `data/baseline-dec7-sps.json`, `data/wss-formulas.json` | `data/sps-schools-21.json` |
| **3. Ledger A Engine** | `scripts/academic-model.py` | `data/literature-parameters.json`, `data/sps-schools-21.json` | 5-yr SD/months, 5 cohorts, 10,000-draw MC |
| **4. Ledger B Engine** | `scripts/operational-model.py` | `data/wss-formulas.json`, `data/baseline-dec7-sps.json`, `data/sps-schools-21.json` | Per-pupil FTEs, WSS cliff, facilities, 5-yr fiscal |
| **5. Break-Even Solver** | `scripts/breakeven-solver.py` | Ledgers A & B | Exact root-found attrition, split-SD, & PBL thresholds |
| **6. Production & Charts** | `scripts/run-all-scenarios.py`, `scripts/generate-charts.py` | All models & datasets | `data/model-outputs.json`, `docs/assets/*.png` |
| **7. Unit Test Verification** | `tests/test-models.py` | All engines | `8/8` passing (`python3 tests/test-models.py -v`) |

---

## 2. Mathematical Specification

### Ledger A: 5-Year Cumulative Academic Impact

For year $t \in \{1,2,3,4,5\}$, aggregate enrollment-weighted test-score impact $\Delta \sigma_t$ is:

$$\Delta \sigma_t = \underbrace{s_{\text{split}} \cdot \beta_{\text{split}} \cdot r_{\text{split},t}}_{\text{Split elimination}} + \underbrace{s_{\text{sing}} \cdot \beta_{\text{plc}} \cdot w_{\text{plc},t} \cdot r_{\text{sing},t}}_{\text{Anti-singleton PLC}} + \underbrace{\sum_{d \in D} \frac{N_d}{N} \max(-0.22,\, \delta_{\text{disp}} \cdot M_d) \cdot w_{\text{disp},t}}_{\text{Displaced closure shock}} + \underbrace{\frac{N_r}{N} \delta_{\text{recv}} \cdot w_{\text{recv},t}}_{\text{Receiving spillover}} + \underbrace{s_{\text{sped}} \cdot \frac{\Delta \bar{G}_{\text{sped}}}{10} \gamma_{\text{size}}}_{\text{SpEd grade-size drag}} + \underbrace{s_{\text{opt}} (1 - \rho_{\text{pbl}}) \delta_{\text{opt}} w_{\text{opt},t} + s_{\text{k8}} \delta_{\text{k8}} w_{\text{k8},t}}_{\text{Option/PBL \& K-8 disruption}} + \underbrace{s_{\text{wrap}} \delta_{\text{wrap}} w_{\text{wrap},t}}_{\text{Wraparound disruption}}$$

- **Attrition coupling (`Year 2+`):** $r_{\text{split},t} = 1$ for $t=1$, and $r_{\text{split},t} = \max(0, 1 - \text{splits\_returned}_{Y2} / \text{splits}_{\text{baseline}})$ for $t \ge 2$.
- **Disjoint vulnerability multiplier:** $M_d = 1 + p_{\text{sped},d}(\mu_{\text{sped}} - 1) + 0.65\,p_{\text{li},d}(\mu_{\text{li}} - 1)$, bounded at $-0.22\sigma/\text{yr}$ to prevent double-counting.
- **Monte Carlo (`N = 10,000`, `seed = 20261207`):** Independent triangular draws bounded on `[low, high]` with mode = `base` across all 10 literature parameters.
- **SD to Months of Learning:** $\text{Months} = (\Delta \sigma / 0.81) \times 9.0$ (Hill, Bloom, Black & Lipsey 2008 K–5 weighted mean annual growth).

### Ledger B: WSS Year 2 Cliff & 5-Year Net Fiscal Savings

- **Per-Pupil Specialist Ratio:** $\text{Ratio}_k = E_t / \text{FTE}_{k,t}$ (students per 1.0 FTE; lower is better).
- **WSS Assistant Principal Trigger:** Certificated teacher FTE $= (E_{K3}/17.0) + (E_{45}/28.0) + (E_{\text{sped}}/15.0) + (E_{\text{ell}}/35.0)$, triggering `0.5 FTE` AP above `25.5 FTE`, `1.0 FTE` above `29.0 FTE`, and `2.0 FTE` above `39.0 FTE` (per SPS Purple Book).
- **5-Year Net Fiscal Impact:**
  $$\text{NetFiscal}_{5\text{yr}} = 5 \cdot \text{OverheadSavings} - \text{Yr1DupTransition} - \text{CapitalRetrofit} - 5 \cdot \text{HoldingCost} - E_{\text{exit}} \cdot (\text{GrossRevLoss}_{Y1} + 4 \cdot \text{NetFiscalDrag}_{Y2-5})$$
  where $E_{\text{exit}} = E_0 \cdot a \cdot s_{\text{exit}}$ (base $s_{\text{exit}} = 55\%$, gross state revenue loss `\$12,200/pupil`, net post-staff-adjustment drag `\$5,200/pupil/yr`).

---

## 3. Data Provenance & Explicit Limitations

| Data Element | Provenance Tag | Limitations & Sensitivity Notes |
| :-- | :-- | :-- |
| **21-School Enrollment, Grade Counts, Demographics (Low-Income, SpEd, ELL, McKinney-Vento, Pre-K)** | `ospi_wvqy_yp3m_2025_26` (Live official WA State OSPI Report Card) | Reflects 2025–26 Final headcounts; QAE/John Hay K–5 counts are also anchored to Dec 7, 2026 SPS handouts (`186` & `216`). |
| **21-School 2025–26 SBAC Math & ELA Proficiency** | `ospi_fusr_6kv7_2025_26` (Live official WA State OSPI) | Decatur is top-censored (`>97.90%` in `dat` column) and parsed cleanly as `0.979` lower bound. |
| **QAE & John Hay Splits, Singletons, FTEs & Facilities** | `observed_dec7_sps_handout` | Direct from Dec 7, 2026 SPS meeting handouts & John Hay PTSA facility audit. Outdoor play sq ft (`22k` vs `46k`) and childcare caps (`75` vs `85`) are grounded estimates matching the `>2x` ratio and licensing norms. |
| **Splits & Singletons for Non-Queen Anne Groupings (G02–G10)** | `derived_from_ospi_grade_counts` | Derived from live OSPI grade-by-grade headcounts calibrated to SPS WSS room shortfalls; exact building-level schedules should be verified once SPS releases handouts for all 9 closure / 11 receiving groupings (Dec. 16, 2026 official proposal). |
| **School-Level Travel / Walk-Zone & Bus Tier Shifts** | Qualitative / operational flags | Exact address-level GIS walk-zone routing requires student home geocodes not publicly available; modeled via displacement vulnerability and childcare/transit attrition sensitivity (`0%–20%`). |
| **Teacher Peer Quality Distribution & Non-Cognitive Outcomes** | Parameterized via literature range | Long-term non-cognitive effects (community cohesion, belonging, staff morale) are captured indirectly through attrition sensitivity and subgroup disruption multipliers rather than separate non-test scores. |

---

## 4. Unit Test Verification Summary

Verified via `python3 Projects/seattle-school-mergers/tests/test-models.py -v` (`8/8` passing in `0.08s`):

- ✅ `test_21_schools_complete_and_conserved`: All 21 schools / 10 groupings non-empty and complete.
- ✅ `test_dec7_exact_per_pupil_ratios`: Reproduces QAE Librarian (`1:206.7 → 1:287.1`) and John Hay Music (`1:432.0 → 1:804.0`).
- ✅ `test_qae_vs_john_hay_lunch_waves`: Confirms QAE pre-11 AM lunch bottleneck vs. John Hay (`>2x` play space).
- ✅ `test_attrition_monotonicity_wss_and_fiscal`: Confirms `0` splits at `0%` attrition (`402` students) and monotonic split increase + fiscal decrease across `0%–20%`.
- ✅ `test_status_quo_is_zero_baseline`: Exact `0.0` baseline counterfactual.
- ✅ `test_monte_carlo_seed_determinism_and_steelman_bound`: Reproducible seeded draws; `P10 ≤ P50 ≤ P90` and `Steelman > Base`.
- ✅ `test_displaced_vs_receiving_asymmetry_and_sped_drag`: Site choice flips vulnerable cohort impact; SpEd size drag strictly negative.
- ✅ `test_breakeven_solver_returns_valid_thresholds`: Convergent break-even roots verified.
