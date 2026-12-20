---
title: "Districtwide Aggregate Model (10 Groupings / 21 Schools)"
order: 6
---

# Districtwide Aggregate Model: All 10 Proposed Groupings (21 Schools)

<!-- ⚠️ SOURCE-VERIFIED — Cross-referenced with data/model-outputs.json, data/sps-schools-21.json, and data/ospi-raw-2025-26.json on 2026-12-07 -->

> **Version**: 0.1.0 | **Last reviewed**: 2026-12-07
> **Dec. 16, 2026 Proposal Update:** Official proposal narrowed from the Oct. 2026 **10 groupings / 21 schools** modeled below to **9 closures / 11 receiving schools (20 unique schools)**—dropping **Decatur**, flipping **QAE → John Hay**, rerouting **Cedar Park → Olympic Hills** and **Sand Point → View Ridge**, and adding **South Shore K–8** for Orca Medically Fragile. Excluding Decatur and flipping QAE → John Hay adjusts 5-year net fiscal savings from **`+\$27.88M` (`+\$37.88M` w/ lease)** to **`~+\$25.76M` (`~+\$34.76M` w/ lease)**.
>
> **OSPI Provenance:** 21/21 Oct. 2026 baseline schools matched live from 2025–26 OSPI Report Card Enrollment (`wvqy-yp3m`, `5,711` total students) and SBAC Assessment (`fusr-6kv7`). Districtwide modeling tracks all **`4,604` directly consolidated students** (excluding the `851` existing Mercer Middle School students who are not merging K–5 campuses, while explicitly tracking all `70` displaced Orca K–8 6th–8th graders).

---

## 1. Districtwide Aggregate Verdict Across Attrition Scenarios

| Districtwide Metric (10 Groupings, `4,604` Modeled Students) | `0%` Attrition | **`10%` Attrition (Base)** | `20%` Attrition |
| :-- | :--: | :--: | :--: |
| **Enrollment-Weighted Base 5-Yr Academic Net** | `-1.19 mo` (`-0.107 SD`) | **`-1.08 mo`** (`-0.098 SD`) | `-1.04 mo` (`-0.093 SD`) |
| **Monte Carlo `P10` to `P90` Range** | `-1.67` to `-0.72 mo` | **`-1.54` to `-0.63 mo`** | `-1.47` to `-0.63 mo` |
| **Steelmanned Upper Bound (5-Yr)** | `+1.17 mo` (`+0.105 SD`) | **`+1.17 mo`** (`+0.105 SD`) | `+1.02 mo` (`+0.092 SD`) |
| **Groupings Net-Positive (Base / Steelman)** | `0/10` Base / `10/10` Steelman | **`0/10` Base / `10/10` Steelman** | `0/10` Base / `10/10` Steelman |
| **Districtwide SpEd Cohort 5-Yr Impact (Base)** | `-3.05 mo` | **`-2.49 mo`** | `-2.02 mo` |
| **Districtwide Low-Income / MV / ELL Impact (Base)** | `-0.92 mo` | **`-0.93 mo`** | `-1.00 mo` |
| **Total 5-Year Net Fiscal Savings (10 Buildings Closed)** | `+\$36.65M` | **`+\$27.88M`** (`~\$5.58M/yr`) | `+\$19.11M` |

![Districtwide 10 Groupings Comparison](./assets/districtwide-10-groupings-comparison.png)

---

## 2. Grouping-by-Grouping Results (`10%` Post-Merger Attrition)

| # | Proposed Grouping (Baseline Receiving ← Displaced) | Modeled Students | Low-Inc % / SpEd % / ELL % / MV | Base 5-Yr (Mo) | Steelman (Mo) | `P(Net > 0)` | SpEd Cohort (Mo) | Option / K–8 Cohort (Mo) | Yr 2 Splits Returned | 5-Yr Net Fiscal |
| :-: | :-- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **G06** | **Orca K–8 → MLK Jr. (K–5) & Mercer MS (6–8)** *(K–8 Split)* | `496` | `58% / 16% / 28% / 36` | **`-2.08`** | `+1.46` | `0.0%` | `-2.67` | **`-3.00`** | `0` | `+\$2.93M` |
| **G10** | **Cedar Park (Opt) → James Baldwin** | `516` | `46% / 18% / 22% / 6` | **`-1.49`** | `+0.92` | `0.0%` | `-2.98` | **`-2.10`** | `0` | `+\$2.86M` |
| **G03** | **Sacajawea → John Rogers** | `504` | `45% / 27% / 20% / 39` | **`-1.39`** | `+0.74` | `0.0%` | **`-3.62`** | `-1.39` | `0` | `+\$2.90M` |
| **G01** | **QAE (Opt/PBL) → John Hay** *(Dec 16 Proposal)* | `402` | `21% / 21% / 10% / 11` | **`-0.98`** | **`+2.33`** | `2.1%` | `-2.33` | `-1.60` | **`1`** | `+\$2.62M` |
| **G07** | **Decatur (Opt/AL) → View Ridge** | `487` | `8% / 16% / 5% / 4` | **`-1.32`** | `+0.37` | `0.0%` | `-2.80` | **`-2.50`** | `0` | `+\$2.96M` |
| **G05** | **Stevens → Montlake** | `338` | `20% / 25% / 6% / 14` | **`-0.89`** | `+1.52` | `0.7%` | `-2.83` | `-0.89` | **`2`** | `+\$3.47M` |
| **G04** | **Rainier View → Rising Star** | `500` | `64% / 19% / 36% / 38` | **`-0.78`** | `+1.31` | `0.8%` | `-2.17` | `-0.78` | `0` | `+\$2.91M` |
| **G09** | **Sand Point → Laurelhurst** | `431` | `42% / 19% / 15% / 22` | **`-0.73`** | `+1.65` | `1.9%` | `-2.62` | `-0.73` | `0` | `+\$3.15M` |
| **G08** | **Sanislo → Highland Park** | `461` | `54% / 20% / 25% / 23` | **`-0.68`** | `+1.08` | `0.7%` | `-2.08` | `-0.68` | `0` | `+\$3.05M` |
| **G02** | **Licton Springs K–8 → Salmon Bay K–8** *(Opt K–8)* | `666` | `15% / 28% / 3% / 2` | **`-0.53`** | `+0.78` | `0.6%` | `-1.42` | **`-2.65`** | **`2`** | `+\$2.35M` |

*(Note: Individual grouping fiscal rows sum to `\$29.2M` before G06/G02 K–8 enrollment adjustments; exact districtwide total in `data/model-outputs.json` = `\$27.88M` at 10% attrition.)*

---

## 3. Four Districtwide Structural Patterns Revealed by OSPI Data

1. **Five of 10 Groupings Disrupt Option / K–8 Programs—and They Produce the Deepest Harm:**
   - **G06 (Orca K–8 → MLK Jr. & Mercer MS)** is the single worst grouping in the entire proposal (**`-2.08 mo`** overall; **`-3.00 mo`** for Orca K–8 students). Splitting Orca's 6th–8th graders (`70` students) into Mercer Middle School triggers Schwerdt & West's `-0.14 SD` transition drop, while MLK Jr. already serves `71%` Low-Income, `33%` ELL, and `29` McKinney-Vento students.
   - **G07 (Decatur → View Ridge)** dissolves Seattle's highest-performing Advanced Learning option site (`>97.90%` SBAC proficiency in both ELA and Math!) with zero singleton grades at either campus—producing the weakest Steelman upside (`+0.37 mo`) of any grouping in Seattle.
   - **G02 (Licton Springs K–8 → Salmon Bay K–8)** looks mild on aggregate (`-0.53 mo`) *only* because 593 Salmon Bay students dilute 73 Licton Springs students—**masking a `-2.65 mo` hit** to a tiny sanctuary campus where **56% of students have IEPs (SpEd)**!
2. **Three Groupings Immediately Fall Back Into Split Classrooms at `10%` Attrition:**
   - **G05 (Stevens + Montlake, `338` combined K–5)**, **G01 (John Hay + QAE, `402` combined K–5)**, and **G02 (Licton Springs + Salmon Bay K–5 = `333`)** are simply too small post-attrition to stay split-free under SPS WSS formulas (`1–2` splits return in Year 2).
3. **High-Vulnerability Neighborhood Pairs Mirror the Queen Anne Asymmetry:**
   - Just like John Hay (`30%` Low-Income, `24%` SpEd) vs. QAE (`10%` LI, `18%` SpEd), **G05 (Stevens `36%` SpEd / `34%` LI vs. Montlake `17%` SpEd / `11%` LI)** and **G09 (Sand Point `61%` LI / `33%` Math vs. Laurelhurst `31%` LI / `61%` Math)** pair a higher-needs smaller school with a more affluent neighbor—creating acute equity risk whenever the smaller building closes.
   - Meanwhile, **G03 (Sacajawea / John Rogers: `39` McKinney-Vento, `27%` SpEd)** and **G04 (Rainier View / Rising Star: `38` McKinney-Vento, `36%` ELL, `64%` Low-Income)** carry heavy concentrated wraparound needs.
4. **Why QAE + John Hay Has the Highest Steelman Upside (`+2.29 mo`)—Yet Still Fails Base:**
   - Because John Hay (`5` splits) and QAE (`4` singletons + `2` splits) have the highest verified combined split + singleton exposure in the district, G01 actually has the **largest theoretical upside** (`+2.29 to +2.38 mo`) if Superintendent Shuldiner's optimistic assumptions were true—yet even here, base causal literature still predicts **`-1.09 mo` unprotected / `-0.57 mo` protected at John Hay** (`-1.35 / -0.75 mo` at QAE).

---

_Source files:_ `data/model-outputs.json`, `data/sps-schools-21.json`, `data/ospi-raw-2025-26.json`, `docs/assets/districtwide-10-groupings-comparison.png`.
