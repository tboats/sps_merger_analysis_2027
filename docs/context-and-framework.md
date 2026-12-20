---
title: "Context & Analytical Framework Brief"
order: 2
---

# SPS 2027–28 Proposed School Mergers — Context & Analytical Framework

<!-- ⚠️ SOURCE-VERIFIED — Cross-referenced with User Context Google Doc (Dec 7, 2026 SPS Handouts), project.md, data/baseline-dec7-sps.json, and data/sps-schools-21.json on 2026-12-07 -->

> **Version**: 0.1.0 | **Last reviewed**: 2026-12-07
> **Status**: Active & complete — all quantitative simulation outputs are now live in [Executive Summary](./executive-summary.md), [QAE & John Hay Deep-Dive](./qae-john-hay-deep-dive.md), and [Districtwide 10-Grouping Model](./districtwide-aggregate-model.md).

---

## 1. Executive Context & District Timeline

In late October 2026, Seattle Public Schools (SPS) Superintendent Ben Shuldiner floated evaluating **21 schools across 10 groupings**. On **December 16, 2026**, the official proposal narrowed to **9 closures / 11 receiving schools (20 unique schools)** targeting **September 2027 (2027–28)**—dropping **Decatur**, flipping **QAE → John Hay**, rerouting **Cedar Park → Olympic Hills** and **Sand Point → View Ridge**, and adding **South Shore K–8** for Orca Medically Fragile.

- **Enrollment & Structural Context:** Districtwide enrollment has fallen below 50,000 students (down from ~56,000 pre-pandemic), leaving many small elementary schools with split-grade classrooms and "singleton" grades (one teacher per grade). SPS adopted a \$1.34 billion General Fund budget for 2026–27 after ~\$50 million in cuts to close an ~\$87 million deficit, with structural deficits projected through 2028–29.
- **Superintendent's Stated Rationale:** Unlike the withdrawn 2024 closure proposal (originally up to 21 closures for ~\$31.5M in projected savings), Superintendent Shuldiner frames these consolidations primarily around **educational outcomes** — specifically eliminating split-grade classrooms and singleton grades, improving teacher collaboration, and pooling specialist staff.
- **Decision Timeline:**
  - **Nov–Dec 2026:** Closed family-only and staff listening sessions at proposed paired campuses.
  - **Jan–Feb 2027:** Broader community meetings and public hearings.
  - **Late Feb / Early Mar 2027:** Expected Seattle School Board vote.
  - **September 2027:** Target implementation (2027–28 school year).

---

## 2. Oct. 2026 Baseline Groupings (21 Schools → 10 Configurations; Official Dec. 16 Plan: 9 Closures / 11 Receiving)

| # | Proposed Grouping | Region | Grade Band | Option / K–8 / Special Program Flag |
| :--: | :-- | :-- | :--: | :-- |
| 1 | **John Hay Elementary / Queen Anne Elementary (QAE)** | Queen Anne | K–5 | Yes — QAE is Option (Project-Based Learning) |
| 2 | Licton Springs K–8 / Salmon Bay K–8 | North / NW Seattle | K–8 | Yes — Both K–8 Option schools |
| 3 | Sacajawea Elementary / John Rogers Elementary | NE Seattle | K–5 | No (Neighborhood) |
| 4 | Rainier View Elementary / Rising Star Elementary | South Seattle | K–5 | No (Neighborhood) |
| 5 | Stevens Elementary / Montlake Elementary | Capitol Hill / Montlake | K–5 | No (Neighborhood) |
| 6 | Orca K–8 / Martin Luther King Jr. (K–5) / Mercer MS (6–8) | South Seattle | K–8 split | Yes — Three-way K–8 dissolution |
| 7 | Decatur Elementary / View Ridge Elementary | NE Seattle | K–5 | Yes — Decatur is Option / Advanced Learning |
| 8 | Captain Stephen E. Sanislo / Highland Park Elementary | West Seattle / Delridge | K–5 | No (Neighborhood) |
| 9 | Sandpoint Elementary / Laurelhurst Elementary | NE Seattle | K–5 | No (Neighborhood) |
| 10 | Cedar Park Elementary / James Baldwin Elementary | Northgate / Lake City | K–5 | Yes — Cedar Park is Option school |

---

## 3. Flagship Case Study Baseline: John Hay & Queen Anne Elementary

Compiled from the December 7, 2026 SPS meeting handouts and Seattle's Child reporting:

| Metric / Feature | Current John Hay | Current QAE | SPS Merged Projection (Year 1*) | Immediate Analytical Note |
| :-- | :-- | :-- | :-- | :-- |
| **School Type** | Neighborhood Attendance | Option School (PBL) | TBD (Unresolved) | Risk of PBL model dilution |
| **Building Age & Size** | Built 1989 (51,362 sq ft) | Remodeled 2019 (65,661 sq ft) | TBD (Contested) | Site choice flips who is displaced |
| **K–5 Enrollment** | 216 | 186 | 402 | Sensitive to 5%–20% post-merger attrition |
| **Split Classrooms** | 5 | 2 | 0 | Primary claimed academic benefit |
| **"Singleton" Grades** | 0 | 4 | 0 | Primary claimed teacher-PLC benefit |
| **Social Worker FTE** | 0.5 (1:432) | 0.5 (1:372) | 1.0 (1:402) | Roughly flat per pupil |
| **Art FTE** | 0.5 (1:432) | 0.5 (1:372) | 1.0 (1:402) | Roughly flat per pupil |
| **Librarian FTE** | 0.5 (1:432) | 0.9 (1:207) | 1.4 (1:287) | **Per-pupil drop for QAE** (1:207 → 1:287) |
| **Music FTE** | 0.5 (1:432) | 0.0 (unlisted) | 0.5 (1:804) | **Halves per-pupil access for John Hay** |
| **PE FTE** | 1.0 (1:216) | 1.0 (1:186) | 2.0 (1:201) | Roughly flat per pupil |
| **Special Ed Pathways** | Resource, Ext. Resource, Focus | Resource | Resource, Ext. Resource, Focus | High transition risk if moved off John Hay |

*\*SPS caveat: "Estimate pending enrollment." Under district transition rules, duplicate positions (including co-principals) are only held through Year 1; Year 2+ reverts to Weighted Staffing Standards (WSS).*

### Key Facility & Program Trade-Offs (QAE vs. John Hay)

- **SPS Facility Lean (QAE):** Newer 2019 remodel and larger total square footage (65,661 vs. 51,362 sq ft).
- **John Hay Community Counter-Analysis:** Larger lunchroom (~175 seats vs. QAE's ~100 seats, where 402 students requires 4+ lunch waves starting as early as 10:30 AM), full commercial kitchen, >2x outdoor play area, single-building layout with clearer sightlines, existing SPP+ preschool classrooms, sensory rooms, and on-site shower/laundry facilities serving unhoused/low-income students.
- **Joint PTSA Core Demand:** Binding written commitments (with funded budgets and timelines) before the School Board vote covering multi-year staffing floors, PBL preservation/teacher training, sibling/enrollment guarantees, SpEd/SPP+ continuity, fresh meal prep, and capital retrofits.

---

## 4. Analytical Model Design (Dual-Ledger Architecture)

Locked via `/grill-me` alignment (implemented in Phases 1–4 of the Detail Plan):

1. **Two-Tier Scope:** Flagship deep-dive on **QAE + John Hay** (`Status Quo` vs. `Merge at QAE` vs. `Merge at John Hay` across `0%–20%` attrition) + **Districtwide Aggregate Model** based on the Oct. 2026 10-grouping baseline (21 schools; official Dec. 16 plan is **9 closures / 11 receiving schools**).
2. **Ledger A — Academic Outcomes (SD & Months of Learning, Years 1–5):**
   - Synthesizes peer-reviewed causal literature across split/multigrade classes (Veenman 1995/1996; Mason & Burns 1996; Sims 2008; Mariano & Kirby 2009; Checchi & De Paola 2018), teacher collaboration/PLCs (Jackson & Bruegmann 2009; Ronfeldt et al. 2015), school closure/displacement & receiving-school spillovers (Engberg et al. 2012; Brummet 2014; Gordon et al. 2018; Bifulco & Schwegman 2020), elementary school size (Gershenson & Langbein 2015), and K–8 transitions (Schwerdt & West 2013).
   - Evaluates **Steelmanned Upper-Bound**, **Base Central Estimate**, and **10,000-draw Monte Carlo Uncertainty Bands (`P10`/`P50`/`P90`)**.
3. **Ledger B — Operational, Equity & Fiscal Impacts (Native Units):**
   - Covers all 10 omitted dimensions from the analytical brief: net 5-year fiscal savings vs. Year 1 duplicate staffing & capital retrofits, WSS **Year 2 Attrition Cliff** (5%–20%), vacated building holding costs, per-pupil specialist ratios (including omitted Nurses/Counselors/ELL), Option/PBL & K–8 dilution, SpEd/SPP+/McKinney-Vento continuity, cafeteria lunch waves & recess sq ft, walk zones/traffic/bus tiers, licensed childcare capacity caps, and SEA seniority/displacement rules.
4. **5 Disaggregated Narrow Cohorts:**
   - Displaced-campus vs. receiving-campus general-ed students
   - Option-school / specialized-pedagogy cohorts (QAE PBL; districtwide K–8 & Advanced Learning)
   - Special Education (Resource, Extended Resource, Focus) & SPP+ preschool
   - Low-income, McKinney-Vento, and Multilingual Learner (ELL) families
   - Working families relying on licensed on-site before/after-school childcare
5. **Break-Even Decision Frontiers:** Solves backward for the exact attrition %, Year 2 staffing floor, and PBL/teacher retention rates required for a merger to deliver net-positive outcomes over Status Quo.

---

## 5. Primary Public Data Portals (Verified)

- **OSPI Washington State Report Card (Bulk Open Data):** `https://data.wa.gov/` (search "ReportCard") & `https://ospi.k12.wa.us/student-success/support-programs/report-card/ospi-data-portal`
- **SPS Budget Development, Gold Book & Purple Book (WSS):** `https://www.seattleschools.org/departments/finance/budget/budget-development/`
- **SPS P223 Monthly Enrollment Reporting:** `https://www.seattleschools.org/departments/technical-services/data-reporting/enrollment-reporting-p223/`

---

_Updated: 2026-12-07 | v0.1.0_
