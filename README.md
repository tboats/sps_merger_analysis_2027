# Seattle Public Schools 2027–28 Proposed School Mergers: Quantitative Impact Model

> **Interactive Shareable Report (GitHub Pages):** https://tboats.github.io/sps_merger_analysis_2027/

An independent, open-source **Dual-Ledger Quantitative Impact Model** evaluating Seattle Public Schools' (SPS) proposed consolidation of **21 schools into 10 groupings** for 2027–28, with a flagship deep-dive on **Queen Anne Elementary (QAE) + John Hay Elementary** and a districtwide aggregate model across all 10 groupings (`4,604` directly modeled students; `5,711` total OSPI 2025–26 students across all 21 schools).

---

## Core Questions Tested

1. **Superintendent's Educational Rationale:** Does eliminating split-grade classrooms and "singleton" grades (one teacher per grade) yield net-positive student achievement (measured in standardized math/reading test-score **standard deviations `SD/year`** and **months of learning**) once closure displacement, school-size effects, and program dilution are included?
2. **Skeptic's Audit:** Exactly which negative assumptions drive the base estimate, how strong is the empirical evidence behind each one, and under what assumptions does **Merge at QAE** flip net-positive?
3. **Narrow-Group Equity & Operational Reality:** How do outcomes diverge across **5 narrow cohorts** (Displaced Gen-Ed, Receiving Gen-Ed, Option/PBL & K–8, Special Education/IEP, and Low-Income/McKinney-Vento/ELL), and what happens to per-pupil specialist ratios, WSS Year 2 attrition cliffs, cafeteria lunch waves, outdoor play space, childcare capacity, and 5-year net fiscal savings?

---

## Headline Results (`10%` Post-Merger Student Attrition, 5-Year Horizon)

| Scenario | Academic Net (Base) | Monte Carlo `P10`–`P90` | Steelmanned Ceiling | SpEd Cohort | Low-Inc / MV / ELL | 5-Yr Net Fiscal (Vacant / With Lease) |
| :-- | :--: | :--: | :--: | :--: | :--: | :--: |
| **Merge at QAE (Unprotected)** | **`-1.35 mo`** | `-2.04` to `-0.69 mo` | `+2.29 mo` | `-2.79 mo` | `-1.81 mo` | `+\$2.62M` / **`+\$3.62M`** |
| **Merge at QAE (Protected PBL/Wraparound)** | **`-0.75 mo`** | `-1.35` to `-0.09 mo` | `+2.34 mo` | `-2.79 mo` | `-0.88 mo` | `+\$2.62M` / **`+\$3.62M`** |
| **Merge at QAE (Skeptic's Smooth Transition + WSS Floor)** | **`+0.66 mo`** | — | `+2.59 mo` | `+0.71 mo` | `+0.63 mo` | `+\$2.62M` / **`+\$3.62M`** |
| **Merge at John Hay (Protected PBL)** | **`-0.57 mo`** | `-1.11` to `+0.06 mo` | `+2.38 mo` | `-2.33 mo` | **`+0.21 mo`** | `+\$3.32M` / **`+\$4.32M`** |
| **Districtwide Aggregate (10 Groupings / 21 Schools)** | **`-1.12 mo`** (`0/10` +) | `-1.58` to `-0.67 mo` | `+1.17 mo` (`10/10` +) | `-2.53 mo` | `-1.02 mo` | `+\$27.88M` / **`+\$37.88M`** |

---

## Repository Structure

- `index.html`, `style.css`, `model_data.js` — Publication-grade interactive web report (works on GitHub Pages and offline).
- `assets/` — 6 high-DPI analytical PNG charts embedded in the report.
- `docs/` — Complete 7-document Markdown analysis suite ([Executive Summary](./docs/executive-summary.md), [Context & Framework](./docs/context-and-framework.md), [Literature Meta-Analysis](./docs/literature-meta-analysis.md), [QAE & John Hay Deep-Dive](./docs/qae-john-hay-deep-dive.md), [Narrow-Group Equity & Break-Even](./docs/narrow-group-equity-and-breakeven.md), [Districtwide Model](./docs/districtwide-aggregate-model.md), [Methodology & Data Sources](./docs/methodology-and-data-sources.md)).
- `data/` — Live 2025–26 OSPI Washington State Report Card data (`data.wa.gov` datasets `wvqy-yp3m` & `fusr-6kv7`), SPS Dec 7 handouts, WSS staffing formulas, peer-reviewed literature parameters, and `model-outputs.json`.
- `scripts/` — Reproducible Python data ingestion, Dual-Ledger simulation, break-even solver, and chart generation scripts.
- `tests/test-models.py` — Unit tests (`9/9` passing).

---

## Reproduce Locally

```bash
pip install -r requirements.txt

# 1. Refresh live 2025-26 OSPI Report Card data for all 21 SPS schools
python3 scripts/fetch-ospi-data.py
python3 scripts/build-sps-dataset.py

# 2. Run unit tests (9/9)
python3 tests/test-models.py -v

# 3. Re-run Dual-Ledger simulations (10,000-draw Monte Carlo) & regenerate all 6 charts
python3 scripts/run-all-scenarios.py
python3 scripts/generate-charts.py
```

---

## Primary Data Sources

- **OSPI Washington State Report Card (Open Data):** `https://data.wa.gov/` (`wvqy-yp3m` 2025–26 Final Enrollment; `fusr-6kv7` 2025–26 SBAC Assessments)
- **Seattle Public Schools:** 2025–26 / 2026–27 Gold & Purple Books (Weighted Staffing Standards), P223 Enrollment Reporting, Dec 7, 2026 QAE/John Hay meeting handouts, and Superintendent Ben Shuldiner Q&A
- **Peer-Reviewed Causal Literature:** Sims (2008), Mariano & Kirby (2009), Veenman (1995/96), Mason & Burns (1996/97), Checchi & De Paola (2018), Jackson & Bruegmann (2009), Ronfeldt et al. (2015), Gordon et al. (2018), Engberg et al. (2012), Brummet (2014), Bifulco & Schwegman (2020), Gershenson & Langbein (2015), Schwerdt & West (2013), Hill et al. (2008)
