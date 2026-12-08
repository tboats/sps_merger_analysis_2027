---
title: "QAE & John Hay Deep-Dive: 3-Scenario Comparison"
order: 4
---

# Queen Anne Elementary (QAE) & John Hay Deep-Dive

<!-- ⚠️ SOURCE-VERIFIED — Cross-referenced with data/model-outputs.json, data/baseline-dec7-sps.json, data/sps-schools-21.json, and scripts/operational-model.py on 2026-12-07 -->

> **Version**: 0.2.0 | **Last reviewed**: 2026-12-07
> **Q&A Site Update:** Per the Superintendent Q&A, **QAE** is the likely receiving campus for the merger, **no teachers will lose jobs** (excess absorbed via `8–10%/yr` natural attrition / non-backfill), and **John Hay will not be sold** (potential community or Seattle Public Library lease). We therefore treat **Merge at QAE** as the primary reference scenario while retaining **Merge at John Hay** as the facility/equity counterfactual.

---

## 1. The Demographic & Structural Asymmetry (Live OSPI 2025–26 + Dec 7 SPS Handouts)

Before comparing merger sites, official 2025–26 OSPI Report Card data reveals a stark asymmetry between the two Queen Anne schools that is absent from SPS's Dec 7 handout:

| Dimension | John Hay Elementary | Queen Anne Elementary (QAE) | Asymmetry Ratio (JH / QAE) |
| :-- | :--: | :--: | :--: |
| **OSPI 2025–26 Total Enrollment** | `262` (`233` K–5 + `29` Pre-K SPP+) | `168` (`168` K–5, `0` Pre-K) | `1.56x` |
| **Dec 7, 2026 Handout K–5 Count** | `216` | `186` | `1.16x` |
| **Low-Income Share** | **`30.2%`** (`79` students) | `10.1%` (`17` students) | **`3.0x`** |
| **Special Education (IEP) Share** | **`24.0%`** (`63` students; Resource, Ext. Resource, Focus) | `17.9%` (`30` students; Resource only) | **`2.1x`** headcount |
| **Multilingual Learners (ELL)** | **`14.1%`** (`37` students) | `4.8%` (`8` students) | **`2.9x`** share |
| **McKinney-Vento (Unhoused)** | **`9` students** | `2` students | **`4.5x`** |
| **2025–26 SBAC Math Proficiency** | `53.4%` | `78.5%` | `0.68x` |
| **Split Classes / Singleton Grades (Dec 7)** | `5` splits / `0` singletons | `2` splits / `4` singletons | Different problems! |
| **Facility Specs** | Built 1989 (`51,362 sq ft`), `175`-seat lunchroom, full kitchen, `~46,000 sq ft` play area, SPP+, sensory, laundry/showers | Remodeled 2019 (`65,661 sq ft`), `100`-seat lunchroom, warming kitchen, `~22,000 sq ft` play area | Newer shell vs. fuller ecosystem |

Notice that QAE and John Hay have **opposite classroom problems**: John Hay has **zero singletons** but **5 split classes** (sitting in the awkward ~36-student/grade band), whereas QAE has **4 singletons** and **2 splits** (~31 students/grade).

---

## 2. Ledger A: 5-Year Academic Outcomes Across All Scenarios & Attrition Levels

| Scenario | Attrition | Year 2 K–5 | Base 5-Yr (Months) | Base 5-Yr (SD) | Monte Carlo `P10`–`P90` (Mo) | `P(Net > 0)` | Steelman (Mo) |
| :-- | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| **Status Quo** | `0%` | `402` | `0.00` | `0.0000` | `0.00` | — | `0.00` |
| **Merge at QAE (Unprotected)** | `0%` | `401` | `-1.38` | `-0.1238` | `-2.07` to `-0.71` | `0.6%` | `+2.50` |
| **Merge at QAE (Unprotected)** | `10%` | `362` | **`-1.35`** | `-0.1212` | **`-2.04` to `-0.69`** | **`0.4%`** | **`+2.29`** |
| **Merge at QAE (Unprotected)** | `20%` | `321` | `-1.32` | `-0.1185` | `-1.99` to `-0.67` | `0.2%` | `+2.08` |
| **Merge at QAE (Protected*)** | `10%` | `362` | **`-0.75`** | `-0.0674` | **`-1.35` to `-0.09`** | **`7.0%`** | **`+2.34`** |
| **Merge at John Hay (Unprotected)** | `10%` | `362` | **`-1.09`** | `-0.0979` | **`-1.73` to `-0.44`** | **`1.4%`** | **`+2.32`** |
| **Merge at John Hay (Protected*)** | `0%` | `401` | `-0.60` | `-0.0537` | `-1.14` to `+0.03` | `13.8%` | `+2.59` |
| **Merge at John Hay (Protected*)** | `10%` | `362` | **`-0.57`** | `-0.0511` | **`-1.11` to `+0.06`** | **`12.7%`** | **`+2.38`** |
| **Merge at John Hay (Protected*)** | `20%` | `321` | `-0.54` | `-0.0484` | `-1.07` to `+0.07` | `11.6%` | `+2.16` |

*\*Protected = binding ≥95% PBL staffing/program fidelity + pre-funded wraparound/SPP+/sensory capital retrofits before September 2027.*

**Key Insight:** Across every attrition rate (`0%–20%`), **Merge at John Hay outperforms Merge at QAE** on aggregate academic outcomes (`-0.57 mo` vs. `-0.75 mo` protected; `-1.09 mo` vs. `-1.35 mo` unprotected) because displacing the smaller, lower-vulnerability campus (`186` K–5 at QAE) inflicts less total displacement and wraparound trauma than closing John Hay (`216` K–5 + `29` Pre-K SPP+). However, **neither site achieves positive expected academic value under base causal literature** (`P(Net > 0)` peaks at `16.5%` at 5% attrition).

---

## 2.5. Skeptic's Audit: Exactly What Drives the Negative Impacts?

If you are skeptical of the `-1.35 months` Base Case for **Merge at QAE (`10%` attrition)**, you *should* inspect each negative term individually—because **not all five negative mechanisms have the same empirical certainty**, and the Superintendent Q&A directly weakens two of them!

![Merge at QAE: Component Drivers and Skeptic's Assumption Ladder](./assets/qae-negative-drivers-and-assumption-ladder.png)

### Exact Component-by-Component Decomposition (Merge at QAE, 10% Attrition)

| Component (5-Year Cumulative) | Base Impact (SD / Months) | Share of Negatives | Empirical Confidence | Valid Skeptic's Critique (Why It Could Be Smaller in Queen Anne) |
| :-- | :--: | :--: | :--: | :-- |
| **+ Split-Class Elimination** | `+0.062 SD` (`+0.69 mo`) | *(Gain)* | **High** (US urban causal: Sims 2008; Mariano & Kirby 2009) | Only affects the `40.1%` of students actually in split classes (`5` at JH, `2` at QAE), and loses `14.3%` in Year 2+ when 1 split returns at `10%` attrition. |
| **+ Anti-Singleton PLCs** | `+0.030 SD` (`+0.34 mo`) | *(Gain)* | **High** (Jackson & Bruegmann 2009; Ronfeldt et al. 2015) | Only applies to QAE's `4` singleton grades (`30.8%` of combined students), ramping `25% → 70% → 100%` over Years 1–3. |
| **1. Closure Displacement Shock** | **`-0.099 SD` (`-1.09 mo`)** | **`46%`** | **High in distressed closures; Moderate transferability to Queen Anne** | Anchored to Gordon et al. (2018, Chicago 49 closures: `-1.5` to `-2.0` mo) & Engberg (2012). **Skeptic's point:** Chicago closed deeply distressed schools with staff turmoil; moving John Hay 0.6 miles to QAE with **zero teacher layoffs** and co-principals could plausibly cut this shock by 60–70% (to `-0.025 SD`). |
| **2. Option / PBL Dilution** | **`-0.042 SD` (`-0.47 mo`)** | **`20%`** | **Low–Moderate (Institutional assumption)** | Assumes `45%` PBL dilution without binding protections. **Q&A update:** Because the merger is **at QAE** with **no teacher layoffs**, QAE's PBL staff stay in their building (pushing retention toward `~90%` initially, though natural `8–10%/yr` non-backfill can still cause slow drift). Also, PBL's advantage is mostly engagement/fit rather than proven SBAC test-score gains. |
| **3. SpEd Grade-Cohort Size Drag** | **`-0.042 SD` (`-0.46 mo`)** | **`19%`** | **Moderate (Single-state causal study)** | From Gershenson & Langbein (2015, *EEPA*, North Carolina grades 4–5: `-0.015 SD` per `+10` grade-cohort pupils). **Skeptic's point:** Natural school-size variation in NC didn't involve pooling SpEd Focus + Extended Resource teams under one roof, which might offset part or all of the size penalty. |
| **4. Wraparound Disruption** | **`-0.016 SD` (`-0.18 mo`)** | **`8%`** | **Conditional (Policy choice)** | Applies only if John Hay's SPP+, sensory rooms, and laundry/showers close without pre-funded replacement at QAE (or retention in a leased John Hay building). Drops to **`0.00`** if funded. |
| **5. Receiving Spillover** | **`-0.015 SD` (`-0.17 mo`)** | **`7%`** | **Moderate (Brummet 2014; Gordon 2018)** | Brief Year 1–2 dip on receiving students; likely small in a planned transition with Year 1 co-principals. |

### The Skeptic's Assumption Ladder (Where Does Merge-at-QAE Flip Positive?)

Relaxing each contested negative assumption step-by-step (holding student attrition at `10%` and keeping US urban base split/PLC gains):

| Ladder Step (Cumulative Relaxations) | Net 5-Yr Impact (Months / SD) | SpEd Cohort | Low-Inc / MV / ELL | QAE PBL Cohort | Verdict |
| :-- | :--: | :--: | :--: | :--: | :-- |
| **0. Base Case (Unprotected)** | **`-1.35 mo`** (`-0.121 SD`) | `-2.79 mo` | `-1.81 mo` | `-0.22 mo` | Clearly negative |
| **1. + Q&A No-Layoffs / QAE Site** (`90%` PBL retention + funded wraparound retrofits) | **`-0.80 mo`** (`-0.072 SD`) | `-2.79 mo` | `-0.88 mo` | **`+0.57 mo`** | QAE PBL flips positive; aggregate still negative |
| **2. + Skeptical of NC SpEd Size Penalty** (`sped_size_slope = 0`) | **`-0.34 mo`** (`-0.030 SD`) | `-0.61 mo` | `-0.88 mo` | `+0.57 mo` | Near zero / slightly negative |
| **3. + Smooth Queen Anne Transition** (`disp_shock = -0.025 SD`, `recv = -0.005 SD`, `1.05x` subgroup mult) | **`+0.57 mo`** (`+0.051 SD`) | **`+0.63 mo`** | **`+0.54 mo`** | **`+0.86 mo`** | **Flips Net Positive across ALL cohorts** |
| **4. + Binding Year 2 WSS Floor** (`0` splits return in Year 2) | **`+0.66 mo`** (`+0.059 SD`) | `+0.71 mo` | `+0.63 mo` | `+0.92 mo` | Modestly positive (~2.5 school days/yr) |
| **5. Full Steelman** (Upper-bound split `+0.10 SD/yr` & PLC `+0.065 SD/yr`) | **`+2.59 mo`** (`+0.233 SD`) | `+1.97 mo` | `+2.62 mo` | `+3.19 mo` | Strong positive ceiling |

**Honest Synthesis for a Skeptical Parent:**
- Whether Merge-at-QAE ends up **`-0.80 months`** or **`+0.66 months`** hinges overwhelmingly on **two empirical judgments**: (1) whether a planned Queen Anne merger with zero teacher layoffs avoids Chicago-style displacement trauma, and (2) whether pooling SpEd pathways offsets Gershenson & Langbein's elementary cohort-size penalty.
- Even when you grant **every** skeptical relaxation (Step 4, smooth transition + zero SpEd size drag + zero PBL/wraparound loss + WSS floor), the expected test-score gain is still modest (**`+0.66 months` over 5 years**, or ~2.5 school days/year)—meaning **non-test operational trade-offs** (lunch waves at 10:15–10:50 AM, half the outdoor play space, childcare deficit, and Year 2 librarian dilution) remain decisive!

---

## 3. Ledger B: Operational, Staffing & Fiscal Reality

### A. Per-Pupil Specialist Ratios (Raw FTE Illusion vs. Year 2 WSS Cliff)

SPS's Dec 7 handout highlights raw combined FTEs (e.g., Librarian `0.9 → 1.4`, Art `0.5 → 1.0`). Normalizing by headcount—and projecting forward to **Year 2 when duplicate staffing expires under WSS**—reveals sharp per-pupil dilution:

| Specialist Role | QAE Baseline (`186`) | John Hay Baseline (`216`) | SPS Year 1 Handout (`402` @ 0% attr.) | **Year 2 WSS Realized (`401` @ 0% attr.)** | **Year 2 WSS Realized (`362` @ 10% attr.)** |
| :-- | :--: | :--: | :--: | :--: | :--: |
| **Librarian** | **1 : 207** (`0.9 FTE`) | 1 : 432 (`0.5 FTE`) | 1 : 287 (`1.4 FTE`) | **1 : 401** (`1.0 FTE`) | **1 : 453** (`0.8 FTE`) |
| **Music** | Unlisted (`0.0 FTE`) | **1 : 432** (`0.5 FTE`) | **1 : 804** (`0.5 FTE`) | 1 : 501 (`0.8 FTE`) | 1 : 453 (`0.8 FTE`) |
| **Art** | 1 : 372 (`0.5 FTE`) | 1 : 432 (`0.5 FTE`) | 1 : 402 (`1.0 FTE`) | 1 : 401 (`1.0 FTE`) | **1 : 453** (`0.8 FTE`) |
| **Social Worker** | 1 : 372 (`0.5 FTE`) | 1 : 432 (`0.5 FTE`) | 1 : 402 (`1.0 FTE`) | 1 : 401 (`1.0 FTE`) | **1 : 453** (`0.8 FTE`) |
| **PE** | 1 : 186 (`1.0 FTE`) | 1 : 216 (`1.0 FTE`) | 1 : 201 (`2.0 FTE`) | 1 : 201 (`2.0 FTE`) | 1 : 181 (`2.0 FTE`) |

- **For QAE families**, Librarian access degrades from **`1:207` → `1:287` in Year 1 → `1:453` in Year 2 (at 10% attrition)**—more than **halving** per-pupil librarian support.
- **For John Hay families**, Music access is immediately **cut in half** in Year 1 (`1:432` → `1:804`).
- **Omitted Roles:** SPS's Dec 7 handout omits **School Nurses, Counselors, and Multilingual (ELL) specialists** altogether—roles where doubling headcount at a single site without proportional FTE increases creates acute clinical and compliance bottlenecks.

### B. The WSS "Year 2 Attrition Cliff"

![Year 2 Attrition Cliff and 5-Year Net Fiscal Sensitivity](./assets/year2-attrition-cliff-sensitivity.png)

Historical SPS closures (2007 and 2009) experienced up to **`20%` attrition**. Our WSS simulator reveals two razor-thin Year 2 cliffs for QAE + John Hay:

- **At `7.0%` attrition (`~374` K–5 students):** Certificated teacher FTE drops below SPS's `25.5 FTE` WSS threshold, **eliminating the `0.5 FTE` Assistant Principal entirely (`0.5 → 0.0 FTE`)**.
- **At `8.5%` attrition (`~367` K–5 students):** Funded homerooms step down enough to **re-introduce `1` split-grade classroom in Year 2** (escalating to **`2` split classrooms at `20%` attrition / `321` students**).

### C. Facility Bottlenecks, Childcare & 5-Year Fiscal Comparison

| Operational / Fiscal Metric | Merge at QAE (`0%` / `10%` Attr.) | Merge at John Hay (`0%` / `10%` Attr.) | Advantage |
| :-- | :--: | :--: | :--: |
| **Lunchroom Seats & Lunch Waves** | `100` seats → **`5` waves (10:15 AM)** / **`4` waves (10:50 AM)** | `175` seats → **`3` waves (11:25 AM)** / `3` waves (11:25 AM) | **John Hay** (avoids pre-11 AM lunch) |
| **Commercial Kitchen** | No (warming only) | Yes (full fresh-meal kitchen) | **John Hay** |
| **Outdoor Play Space (`sq ft/pupil`)** | **`51.2`** / **`56.3 sq ft`** (fails 100 benchmark) | **`107.0`** / **`117.6 sq ft`** (passes) | **John Hay** (`>2x` space) |
| **Existing SPP+, Sensory, Laundry** | None (must be built via capital retrofit) | All currently built & operating | **John Hay** |
| **Childcare Unmet Seat Deficit** | `53` seats / `41` seats | `43` seats / `31` seats | **Both severe** (John Hay slightly better) |
| **Est. Capital Retrofit Cost** | `\$1.80M` (range `\$0.6M–\$3.5M`) | `\$1.10M` (range `\$0.4M–\$2.2M`) | **John Hay** (`\$700K` lower) |
| **5-Year Net Fiscal Savings (Building Vacant)** | `\$3.35M` (`0%`) / **`\$2.62M`** (`10%`) / `\$1.89M` (`20%`) | `\$4.05M` (`0%`) / **`\$3.32M`** (`10%`) / `\$2.59M` (`20%`) | **John Hay** (`+\$700K` net) |
| **5-Year Net Fiscal Savings (With Community / Library Lease, Yr 2–5)** | `\$4.35M` (`0%`) / **`\$3.62M`** (`10%`) / `\$2.89M` (`20%`) | `\$5.05M` (`0%`) / **`\$4.32M`** (`10%`) / `\$3.59M` (`20%`) | **John Hay** (`+\$700K` net) |

**Fiscal & Q&A Takeaway:** Even at `20%` attrition (where `55%` of attriting families leave SPS entirely, costing the district `\$12,200/pupil` gross in Year 1 and `\$5,200/pupil/yr` net in Years 2–5), closing either building generates **`\$1.89M–\$2.59M` vacant** or **`\$2.89M–\$3.59M` with community/library leasing** (`\$3.62M` at QAE / `\$4.32M` at John Hay at `10%` attrition). Furthermore, SPS's Q&A statement that **John Hay will not be sold and may be leased to community partners or Seattle Public Library** creates a constructive compromise opportunity: leasing part of the John Hay building to a licensed before/after-school childcare provider or SPP+ preschool partner could directly solve the `41–53` seat Queen Anne childcare deficit!

---

_Source files:_ `data/model-outputs.json`, `scripts/operational-model.py`, `data/baseline-dec7-sps.json`.
