---
title: "Executive Summary & Verdict"
order: 1
---

# Executive Summary: Quantifying Seattle Public Schools' 2027–28 Proposed Mergers

<!-- ⚠️ SOURCE-VERIFIED — Cross-referenced with data/model-outputs.json, data/sps-schools-21.json, data/literature-parameters.json, and data/wss-formulas.json on 2026-12-07 -->

> **Version**: 0.3.0 | **Last reviewed**: 2026-12-17
> **Scope**: Flagship deep-dive on **Queen Anne Elementary (QAE) + John Hay Elementary** (with **John Hay** as the proposed receiving campus per Superintendent Ben Shuldiner's **Dec 16, 2026** School Board remarks) paired with a districtwide aggregate model built on the Oct. 2026 **10-grouping baseline (21 schools; 5,711 OSPI 2025–26 students; 4,604 directly modeled)** *(note: the official **Dec. 16, 2026** proposal narrowed to **9 closures / 11 receiving schools**—Decatur dropped, Cedar Park → Olympic Hills, Sand Point → View Ridge, South Shore K–8 added)*.

---

## Key Definitions & How to Read These Numbers

Before interpreting any chart or table, three core terms govern our entire model:

- **What is `SD/year` (Standard Deviations per Year)? Is it test scores?**
  **Yes — `SD/year` measures changes in standardized math and reading (ELA) test scores** (such as Washington's SBAC / Smarter Balanced exams or NWEA MAP). If you plot every student in a grade on a bell curve, **`1.0 SD`** (`1.0 σ`) is the spread from the **50th percentile (median) to the 84th percentile**. Researchers use `SD` instead of raw points so studies across different states and exams share one universal ruler:
  - `+0.10 SD` moves a median student from the **50th to the ~54th percentile** (`+4` percentile points).
  - `+0.035 SD` (our base annual split-class effect) moves a median student from the **50th to the ~51.4th percentile** (`+1.4` percentile points).
  - **Months of Learning conversion:** A typical K–5 student naturally gains **`0.81 SD` over a 9-month school year** (Hill, Bloom, Black & Lipsey 2008), so `0.09 SD ≈ 1.0 month` of typical learning (~20 school days).
  - **What test-score SD does *not* capture:** Standardized math/ELA scores do *not* measure student joy, PBL creativity, art/music quality, commute stress, childcare access, or community belonging—which is why **Ledger B** tracks those separately in native units.
- **What does "Steelmanned" mean?**
  **Steelmanning** is the opposite of strawmanning: instead of testing the weakest version of someone's argument, you build the **strongest, most generous evidence-backed version** of their case. Our **"Steelmanned Upper Bound"** gives Superintendent Shuldiner every favorable break supported by the research simultaneously—upper-end split-class gains (`+0.10 SD/yr`), upper-end teacher PLC gains (`+0.065 SD/yr`), and minimal transition shock (`-0.025 SD`)—to show the realistic ceiling of upside if everything goes right.
- **Superintendent Q&A & Dec 16 School Board Proposal Updates (v0.3.0):**
  1. **Dec 16 Board Proposal — QAE → John Hay:** Reversing the earlier QAE facility lean, Superintendent Shuldiner proposed merging **QAE into John Hay** in his Dec 16 remarks to the School Board. `Merge at John Hay` is now our primary reference scenario (with `Merge at QAE` retained for comparison).
  2. **No Teacher Layoffs (`8–10%/yr` Natural Attrition):** Excess positions will be absorbed via non-backfill rather than immediate layoffs—lowering abrupt staff trauma, though passive drift remains possible over 2–3 years without a written MOA protecting QAE's PBL program.
  3. **No Building Sales (Community / Library Leasing):** Retaining and leasing vacated buildings starting Year 2 (`~\$250K/yr` est. lease revenue) offsets most of the `\$300K/yr` holding cost, raising 5-year net fiscal savings to **`+\$4.32M` at John Hay** (`+\$3.62M` at QAE) and **`~+\$34.76M` under the official 9-closure plan** (`+\$37.88M` Oct. 2026 10-grouping baseline).

---

## 1. The Bottom Line

Superintendent Ben Shuldiner has framed Seattle Public Schools' (SPS) proposal (**9 closures / 11 receiving schools** as of Dec. 16, 2026; Oct. 2026 baseline modeled 10 groupings / 21 schools) around **educational outcomes**—specifically eliminating split-grade classrooms and "singleton" grades (one teacher per grade)—rather than budget balancing.

When we test this thesis using a **Dual-Ledger Quantitative Model** grounded in peer-reviewed causal education literature and live 2025–26 OSPI Report Card + SPS Weighted Staffing Standards (WSS) data, three decisive conclusions emerge:

1. **Under base causal literature, the educational-outcomes thesis does not hold—either for QAE/John Hay or districtwide.**
   - Across all 10 groupings (`4,604` modeled students at `10%` post-merger attrition), the 5-year cumulative academic net impact is **`-1.08 months of learning`** (`P10: -1.54 mo`, `P90: -0.63 mo`; **`0 of 10` groupings net-positive**).
   - For **QAE → John Hay** (Dec 16 proposal), an unprotected merger yields **`-1.09 months`** over 5 years (`P(Net > 0) = 1.4%`), improving to **`-0.57 months`** (`P(Net > 0) = 12.7%`) with binding PBL protections. (If housed at QAE instead, base impacts are `-1.35 mo` unprotected / `-0.75 mo` protected.)
   - **Steelmanned Upper Bound:** The superintendent's claim *only* turns strongly positive (`+2.29 to +2.63 months` for QAE/John Hay; `+1.17 months` and `10/10` groupings districtwide) if eliminating split classrooms delivers **~3x** the US urban causal consensus (`+0.10 SD/yr` vs. base `+0.035 SD/yr`) *and* closure displacement shock stays minimal (`-0.025 SD`).
   - **Skeptic's Audit of Negative Impacts (Where Does Merge-at-John-Hay Flip Positive?):** If you are skeptical that a planned Queen Anne merger with **zero teacher layoffs** will resemble Chicago's traumatic 2013 closures—and you also discount North Carolina's single-state SpEd size penalty while assuming a written MOA keeps 90% PBL continuity—the net impact at John Hay **flips modestly positive to `+0.61 to +0.70 months` over 5 years** (~2.5–3 school days/year). See the full **Skeptic's Assumption Ladder** in [QAE & John Hay Deep-Dive](./qae-john-hay-deep-dive.md).
   - **Important Non-Test-Score Benefits (Teacher Retention & Peer Flexibility):** Separate from standardized test scores, research supports the superintendent's intuition on **non-cognitive and organizational dimensions**: reducing singletons lowers **teacher isolation and burnout** and gives principals **annual classroom reassignment flexibility** (so students aren't locked into the exact same K–5 peer cohort for 6 years), while eliminating involuntary split classes relieves **double-curriculum prep stress** and avoids negative locus-of-control shifts ([Checchi & De Paola 2018](https://doi.org/10.1016/j.econedurev.2018.10.003)). (Note: *intentional* multi-age/PBL classes can have prosocial leadership benefits, unlike forced administrative splits.)
2. **Aggregate averages mask severe, concentrated harms to narrow vulnerable groups—and site choice flips who pays the price.**
   - **Special Education (`SpEd / IEP`)** students lose **`-2.33 months`** under QAE → John Hay (`-2.79 mo` at QAE; **`-2.49 mo`** districtwide), hit twice by transition disruption (`1.4x` multiplier) and Gershenson & Langbein's (2015) structural elementary grade-cohort size penalty (`-0.015 SD` per `+10` added grade-cohort pupils).
   - **Low-Income, McKinney-Vento & ELL families** experience a **2.02-month equity swing** depending on site choice in Queen Anne: **`-1.81 months`** if John Hay closes (displacing `3x` higher low-income/ELL shares, `9` unhoused students, `29` Pre-K SPP+ children, and on-site laundry/showers) vs. **`+0.21 months`** if the merged school is housed at John Hay.
   - **Option & K–8 Dissolution Hotspots:** Dissolving **Orca K–8** into MLK Jr. (K–5) + Mercer MS (6–8) produces the steepest districtwide harm (**`-2.08 months`** overall; **`-3.00 months`** for Orca K–8 students due to Schwerdt & West's `-0.14 SD` middle-school transition drop). Merging **Licton Springs K–8** (`56%` SpEd!) into 593-student Salmon Bay K–8 creates an extreme SpEd cohort-size shock.
3. **The fiscal return is clearly positive—which is the structural reality behind the mergers—but the WSS "Year 2 Cliff" quickly erodes the promised educational benefits.**
   - Even after Year 1 duplicate staffing (`\$850K`), capital retrofits (`\$1.1M–\$1.8M`), vacated holding costs (`\$300K/yr`), and `10%` attrition, the Oct. 2026 10-grouping baseline yields **`\$27.88M` (vacant)** to **`\$37.88M` (with leases)**—adjusted to **`~\$25.76M` / `~\$34.76M`** for the official Dec. 16 **9-closure** plan (dropping Decatur, flipping QAE → John Hay)— (`\$2.62M–\$3.62M` at QAE; `\$3.32M–\$4.32M` at John Hay).
   - However, under SPS's own WSS formulas, **just `7.0%` attrition** eliminates QAE/John Hay's `0.5 FTE` Assistant Principal in Year 2, and **just `8.5%` attrition** (less than half of SPS's historical `20%` closure attrition) **re-introduces split-grade classrooms in Year 2**, undoing the very rationale for merging.

![QAE + John Hay 5-Year Cumulative Academic Trajectory](./assets/qae-john-hay-academic-trajectories.png)

---

## 2. Headline Scorecard (QAE + John Hay vs. Districtwide at 10% Attrition)

| Metric (5-Year Horizon, 10% Attrition) | Status Quo | Merge at QAE (Unprotected) | Merge at QAE (Protected*) | Merge at John Hay (Protected*) | Districtwide (10 Groupings) |
| :-- | :--: | :--: | :--: | :--: | :--: |
| **Aggregate Academic Net (Base)** | `0.00 mo` | **`-1.35 mo`** | **`-0.75 mo`** | **`-0.57 mo`** | **`-1.08 mo`** |
| **Monte Carlo `P10` to `P90` Range** | `0.00 mo` | `-2.04` to `-0.69 mo` | `-1.35` to `-0.09 mo` | `-1.11` to `+0.06 mo` | `-1.54` to `-0.63 mo` |
| **Probability Net Academic > 0** | — | `0.4%` | `7.0%` | `12.7%` | `0/10` groupings |
| **Steelmanned Upper Bound** | `0.00 mo` | `+2.29 mo` | `+2.34 mo` | `+2.38 mo` | `+1.17 mo` (`10/10`) |
| **SpEd / IEP Cohort (Base)** | `0.00 mo` | **`-2.79 mo`** | **`-2.79 mo`** | **`-2.33 mo`** | **`-2.49 mo`** |
| **Low-Income / McKinney-Vento / ELL** | `0.00 mo` | **`-1.81 mo`** | `-0.88 mo` | **`+0.21 mo`** | `-0.93 mo` |
| **Option / PBL (or K–8) Cohort** | `0.00 mo` | `-0.22 mo` | **`+0.68 mo`** | `-0.70 mo` | `-2.10` to `-3.00 mo` (K–8/Opt) |
| **Year 2 Split Classes Returning** | `7` (5 JH + 2 QAE) | `1` (returns at `8.5%`) | `1` (returns at `8.5%`) | `1` (returns at `8.5%`) | `5` across 3 groupings |
| **Cafeteria Lunch Waves (Earliest)** | `2` waves | **`4` waves (10:50 AM)** (`5` at 0% = 10:15 AM) | **`4` waves (10:50 AM)** | **`3` waves (11:25 AM)** | Site-dependent |
| **Outdoor Play Space (sq ft/pupil)** | `>100` (JH) / `~118` (QAE) | **`56.3 sq ft`** (fails 100 benchmark) | `56.3 sq ft` | **`117.6 sq ft`** (passes) | Site-dependent |
| **Licensed Childcare Deficit (seats)** | Minimal | `41` seats (`53` at 0%) | `41` seats | `31` seats (`43` at 0%) | Unmodeled districtwide |
| **5-Year Net Fiscal Savings (Vacant / With Lease)** | `\$0` | `+\$2.62M` / **`+\$3.62M`** | `+\$2.62M` / **`+\$3.62M`** | `+\$3.32M` / **`+\$4.32M`** | `+\$27.88M` / **`+\$37.88M`** |

*\*Protected = binding School Board commitments achieving ≥95% PBL staffing/program fidelity + pre-funded capital retrofits for SPP+, sensory rooms, and wraparound services before opening.*

---

## 3. Concrete Conditions Required Before Any School Board Vote

Rather than a binary "pro-merger vs. anti-merger" stance, our break-even solver translates the model directly into **5 measurable, binding conditions** for the Queen Anne PTSAs and Seattle School Board ahead of the late-Feb / early-Mar 2027 vote:

1. **Multi-Year WSS Staffing Floor (Years 1–3 minimum):** Override the Year 2 WSS cliff so that `0.5 FTE` Assistant Principal (which otherwise vanishes at `7.0%` attrition), zero-split homeroom funding (which otherwise breaks at `8.5%` attrition), and `1.0+ FTE` Librarian/Music parity are locked in writing regardless of short-term enrollment dips.
2. **Written SEA MOA Protecting QAE's PBL Identity at John Hay:** Because QAE is now the displaced school (Dec 16 proposal), its Project-Based Learning (PBL) community faces the steepest transition risk (`-1.83 mo` unprotected). Lock `≥90%` PBL-trained teacher retention, dedicated PBL coaching, and curriculum governance in a written district–union MOA past Year 1.
3. **Targeted John Hay Refresh + Reuse of Vacated QAE Campus:** Fund the `~\$1.1M` accessibility/HVAC/classroom refresh at John Hay before September 2027 while preserving its `175`-seat lunchroom, scratch kitchen, SPP+ rooms, sensory rooms, and laundry/showers—and leverage SPS's plan to retain QAE's 2019 building for licensed childcare, pre-K, or community use.
4. **Dedicated SpEd Mitigation Offset:** Because doubling grade-cohort size creates a persistent `-0.042 SD` (`-2.33 mo` at John Hay; `-2.79 mo` at QAE) structural drag on IEP students, any merger requires dedicated co-teaching/paraeducator augmentation and protected self-contained Focus/Extended Resource spaces—not merely "preserving existing pathways on paper."
5. **Licensed Childcare Expansion Pre-Condition:** Merging campuses creates an immediate `31–43` seat licensed before/after-school childcare shortfall at John Hay (`41–53` at QAE) that directly accelerates working-family attrition (pushing enrollment over the `8.5%` split-return cliff).

---

_Navigation:_ Continue to [Context & Analytical Framework](./context-and-framework.md) → [Literature Meta-Analysis](./literature-meta-analysis.md) → [QAE & John Hay Deep-Dive](./qae-john-hay-deep-dive.md) → [Narrow-Group Equity & Break-Even Frontiers](./narrow-group-equity-and-breakeven.md) → [Districtwide 10-Grouping Model](./districtwide-aggregate-model.md).
