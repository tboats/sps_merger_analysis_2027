---
title: "Literature Meta-Analysis: Testing the Educational Rationale"
order: 3
---

# Literature Meta-Analysis: Does Eliminating Split Classes & Singletons Outweigh Merger Disruption?

<!-- ⚠️ SOURCE-VERIFIED — Cross-referenced with data/literature-parameters.json and scripts/academic-model.py on 2026-12-07 -->

> **Version**: 0.2.0 | **Last reviewed**: 2026-12-07

---

## 1. Metric Definitions: `SD/year`, Test Scores & "Steelmanning"

Superintendent Shuldiner's core argument is pedagogical: combining small elementary schools eliminates **split-grade (combination) classrooms** and **singleton grades** (one teacher per grade, lacking same-grade peers for collaboration), thereby raising student achievement.

### What Is `SD/year`? (And How It Relates to Test Scores)
- **Yes — `SD/year` measures standardized math and reading (ELA) test-score gains or losses** (e.g., Washington SBAC, California CST, Chicago NWEA MAP).
- **How `1.0 SD` works:** On a grade-level bell curve of test scores, `1.0 SD` (`1.0 σ`) spans from the **50th percentile (median)** to the **84th percentile**. Dividing raw score differences by the test's standard deviation puts studies from different states, grades, and decades on a single comparable scale:
  - `+0.10 SD` ≈ moving from the **50th to the 54th percentile** (`+4` percentile points).
  - `+0.035 SD` ≈ moving from the **50th to the 51.4th percentile** (`+1.4` percentile points).
- **Converting `SD` to Months of Learning (Hill, Bloom, Black, & Lipsey 2008):**
  - **K–5 weighted mean annual growth:** `0.81 SD` per 9-month school year (`0.10 SD ≈ 1.11 months of learning`, or ~22 school days).
  - **Upper elementary (Grades 3–5) mean annual growth:** `0.60 SD` per 9-month school year (`0.10 SD ≈ 1.50 months of learning`).
  - Throughout this analysis we report conservative K–5 weighted months (`SD / 0.81 * 9.0`), noting that grades 3–5 impacts in months are ~35% larger for the same SD shift.
- **What Test-Score `SD` Does *Not* Capture:** Standardized math/ELA exams do not directly measure student well-being, project-based creativity (QAE's PBL pedagogy), specialist enrichment (art, music, library), commute/walk-zone safety, or family childcare stability—all tracked separately in **Ledger B**.

### What Does "Steelmanned" Mean?
**Steelmanning** is the opposite of strawmanning: constructing the **strongest, most generous evidence-backed version** of an argument rather than attacking its weakest form. Our **Steelmanned Upper Bound** simultaneously assigns upper-end causal split-class gains (`+0.10 SD/yr`), upper-end PLC collaboration gains (`+0.065 SD/yr`), and minimal transition/dilution losses (`-0.025 SD` displaced, `-0.005 SD` receiving/PBL/SpEd) so readers can see the realistic ceiling of academic upside if everything breaks in SPS's favor.

---

## 2. Mechanism-by-Mechanism Causal Evidence

### A. Positive Claim #1: Eliminating Split-Grade (Combination) Classrooms

| Study | Setting & Method | Key Empirical Finding |
| :-- | :-- | :-- |
| **Veenman (1995, 1996)** (*Rev. Educ. Res.*) | International meta-analysis (mostly observational) | `~0.00 SD` overall cognitive difference (slight positive in lower grades, slight negative in upper grades). |
| **Mason & Burns (1996, 1997)** (*Rev. Educ. Res.*) | Selection-bias & classroom-composition critique | Showed principals systematically sort higher-achieving, more independent students (and strong teachers) into split classes—meaning raw `0.00 SD` **masks a small true negative causal effect**. |
| **Sims (2008)** (*J. Policy Analysis & Mgmt.*) | Causal IV exploiting California K–3 Class Size Reduction (CSR) caps | Measurable negative causal effect of combination classes (`~ -0.05 to -0.10 SD`), partially offsetting CSR small-class gains. |
| **Mariano & Kirby (2009)** (RAND / IES) | Longitudinal FE & matching across **380,000+ LAUSD students** (Grades 3–5) | Consistently small negative point estimates (`~ -0.01 to -0.04 SD`), mostly statistically indistinguishable from zero once student and teacher sorting are controlled. |
| **Checchi & De Paola (2018)** (*Econ. Educ. Rev.*) | RD/IV exploiting Italian minimum class-size rules (5th-grade census) | Small/insignificant literacy penalty, but large numeracy penalty (`~ -0.50 SD`) in rural multi-year multigrade settings (an important upper-bound caveat, though not directly comparable to urban US single-year adjacent-grade splits). |

**Model Parameterization (US Urban Elementary):**
- **Low:** `0.00 SD/yr` | **Base:** `+0.035 SD/yr` | **High:** `+0.08 SD/yr` | **Steelman:** `+0.10 SD/yr`.
- **Crucial Exposure Constraint:** Only the **share of students actually assigned to a split class** receives this gain (`53.2%` at John Hay's 5 splits; `24.7%` at QAE's 2 splits; `40.1%` combined across 402 students)—and the gain vanishes in Year 2+ whenever post-merger attrition forces split classes back onto the schedule.

---

### B. Positive Claim #2: Eliminating Singleton Grades (Teacher PLCs & Peer Spillovers)

| Study | Setting & Method | Key Empirical Finding |
| :-- | :-- | :-- |
| **Jackson & Bruegmann (2009)** (*AEJ: Applied Econ.*) | North Carolina longitudinal elementary teacher-peer VAM panel | `+1 SD` higher same-grade peer teacher quality raises a teacher's own student achievement by **`+0.03 to +0.04 SD`** (largest for novice teachers). |
| **Ronfeldt, Farmer, McQueen, & Grissom (2015)** (*AERJ*) | Miami-Dade instructional team collaboration survey + panel | `+1 SD` stronger instructional team collaboration quality predicts **`+0.09 SD`** larger math gains. |
| **Sun, Loeb, & Grissom (2017)** (*EEPA*) | Teacher transfer & peer spillover dynamics | Spillovers depend heavily on low staff churn and team stability; benefits materialize gradually rather than on Day 1. |

**Model Parameterization:**
- **Low:** `+0.005 SD/yr` | **Base:** `+0.025 SD/yr` | **High:** `+0.055 SD/yr` | **Steelman:** `+0.065 SD/yr`.
- **Ramp-Up Schedule:** `[25%, 70%, 100%, 100%, 100%]` across Years 1–5 (Year 1 transition logistics delay full PLC functioning), applied strictly to students in formerly singleton grades (`66.7%` at QAE's 4 singletons; `0%` at John Hay; `30.8%` combined).

---

### C. Negative Countervailing Effects (Omitted from SPS Handouts)

#### 1. Forced Building Closure & Displacement Shock + Receiving-School Spillover
- **Gordon et al. (2018, UChicago Consortium):** Tracking ~12,000 students from 49 closed Chicago elementary schools, displaced students fell **~1.5 months behind in reading** and **~2.0 months behind in math** (`~ -0.09 to -0.14 SD`) during transition; reading rebounded in ~2 years, but **math lags persisted ~4 years**. Students already at "welcoming" (receiving) schools also experienced a Year 1 dip before rebounding.
- **Engberg et al. (2012, *J. Urban Econ.*)** & **Brummet (2014, *J. Public Econ.*):** Initial dips for displaced students (`-0.05 to -0.10 SD`) plus modest negative spillovers on receiving peers. Crucially, long-run gains in Engberg and Brummet occurred **only when students moved from low-performing schools to substantially higher value-added schools**. In SPS—where mergers pair comparable or already high-performing schools (e.g., QAE `78.5%` math & John Hay `53.4%` math; Decatur `>97.9%` & View Ridge `77.7%`)—that accountability offset is largely absent.
- **Bifulco & Schwegman (2020, *Educ. Finance & Policy*):** Actively enrolled students at closure—especially lower-performing and disadvantaged students—suffered concentrated transition losses even when later cohorts benefited.
- **Model Parameters:** Displaced Year 1 peak `-0.075 SD` (`-0.03` to `-0.13`, Steelman `-0.025`), decaying `[1.0, 0.60, 0.35, 0.15, 0.0]`; Receiving spillover Year 1 peak `-0.025 SD` (`0.00` to `-0.055`, Steelman `-0.005`), decaying `[1.0, 0.30, 0, 0, 0]`. Subgroup disruption multipliers: `1.40x` for SpEd, `1.35x` for Low-Income/McKinney-Vento/ELL.

#### 2. Elementary Grade-Cohort Size Penalty on Students with Disabilities (SpEd)
- **Gershenson & Langbein (2015, *EEPA*):** Using North Carolina longitudinal 4th–5th grade administrative data with fixed effects, average elementary school size has **zero main effect on general-education students**, *but* causes a large, persistent negative effect on **students with learning disabilities: `-0.015 SD` in math and reading per `+10` added students in grade-cohort size**.
- **Direct SPS Implication:** Merging two ~200-student schools doubles grade-cohort size from `~33` to `~60–67` students (`+27 to +34` pupils per grade), imposing a structural **`-0.041 to -0.051 SD/yr` drag specifically on SpEd students**—and an even larger shock for Licton Springs K–8 (`56%` SpEd!) merging into 593-student Salmon Bay K–8.

#### 3. K–8 Dissolution & Option/PBL Pedagogy Dilution
- **Schwerdt & West (2013, *J. Public Econ.*)** & **Rockoff & Lockwood (2010, *EFP*):** Moving students from a K–8 school into a traditional 6–8 middle school causes a **sharp, persistent `-0.14 to -0.15 SD` drop** in both math and reading. This directly hits Grouping #6 (**Orca K–8's 70 6th–8th graders** shifted into Mercer Middle School).
- **Option / PBL Dilution (`Schwartz, Stiefel & Wiswall 2013` + SEA CBA seniority mechanics):** Merging a self-selected option program (QAE PBL, Decatur Advanced Learning, Cedar Park) into a neighborhood governance structure risks diluting pedagogy below critical mass after Year 1 SEA displacement (`-0.045 SD/yr` unprotected, scaled by `1 - pbl_retention_rate`).

---

## 3. Non-Test-Score Effects (Teacher Retention, Peer Flexibility & Multi-Age Nuances)

Standardized math and reading scores do not capture several real organizational and social-emotional mechanisms cited by educators and researchers:

### A. Benefits of Fewer Singletons (2–3 Teachers/Grade vs. 1)
1. **Teacher Isolation, Burnout & Retention:** In the traditional "egg-crate" elementary structure, singleton teachers lack a job-alike peer down the hall to share lesson prep, common formative assessments, or behavioral problem-solving. Research on Professional Learning Communities (PLCs) shows strong collaborative teams buffer against emotional exhaustion and early-career teacher turnover.
2. **Annual Classroom Reassignment Flexibility & Peer Diversity:** With 2–3 classrooms per grade instead of 1, principals can remix rosters each fall to separate peer conflicts or bullying, avoid concentrating behavioral needs in one room, and match student learning styles to teachers—whereas a singleton grade keeps the exact same ~22–26 children together in one room from Kindergarten through 5th grade.

### B. Reducing Involuntary Splits vs. Intentional Multi-Age Classrooms
1. **Teacher Workload & Stress Relief (Reducing Forced Splits):** Even [Veenman (1995)](https://doi.org/10.3102/00346543065004319) and Miller (1991)—who found ~0 raw test-score difference—emphasized that teaching two distinct grade-level curricula simultaneously imposes substantially higher prep workload, transition friction, and teacher stress. Eliminating involuntary administrative splits directly relieves that burden.
2. **Non-Cognitive Locus of Control:** [Checchi & De Paola (2018)](https://doi.org/10.1016/j.econedurev.2018.10.003) found that students in involuntary multigrade classrooms shifted toward a more external locus of control (feeling less agency over their learning) alongside numeracy losses.
3. **Intentional Multi-Age Nuance:** Research distinguishes **involuntary administrative splits** (driven by enrollment shortfalls) from **intentional multi-age / family-grouped classrooms** (e.g., Montessori or PBL loops). In well-supported, deliberate multi-age rooms, [Veenman (1995)](https://doi.org/10.3102/00346543065004319) documents positive **prosocial, leadership, and independence** gains (younger peers get cognitive scaffolding; older peers reinforce mastery by mentoring). Those affective gains erode when teachers are overloaded by two rigid grade curricula without dedicated support.

---

## 4. Why the Arithmetic Favors Caution

Look at the fundamental asymmetry in **exposure vs. timing** for the Dec 16 `QAE → John Hay` proposal (`10%` attrition, unprotected):

| Effect Direction | Who Receives It? | Base 5-Yr Magnitude (QAE → John Hay, 10% Attr.) |
| :-- | :-- | :--: |
| **+ Split Elimination** | Only `40.1%` of students (loses `14.3%` in Yr 2+ when splits return) | `+0.062 SD` (`+0.69 mo`) |
| **+ Anti-Singleton PLCs** | Only `30.8%` of students (ramped over Years 1–3) | `+0.030 SD` (`+0.34 mo`) |
| **Subtotal Gross Gains** | | **`+0.093 SD` (`+1.03 mo`)** |
| **− Closure Displacement** | `46.3%` displaced (QAE moving to John Hay), boosted by SpEd/LI vulnerability | `-0.080 SD` (`-0.89 mo`) |
| **− Option PBL Dilution** | `46.3%` QAE PBL cohort × `(1 - 0.45)` unprotected dilution | `-0.052 SD` (`-0.57 mo`) |
| **− SpEd Cohort-Size Drag** | `21.2%` SpEd cohort × `+27.8` grade-cohort expansion | `-0.042 SD` (`-0.46 mo`) |
| **− Receiving Spillover** | `53.7%` receiving John Hay campus (Years 1–2) | `-0.017 SD` (`-0.19 mo`) |
| **− Wraparound Disruption** | Preserved at John Hay (SPP+, sensory, laundry/showers intact) | `0.000 SD` (`0.00 mo`) |
| **Subtotal Countervailing Harms** | | **`-0.191 SD` (`-2.12 mo`)** |
| **Net 5-Year Impact (Unprotected at John Hay)** | All 402 modeled K–5 students | **`-0.098 SD` (`-1.09 mo`)** |

Even before adding operational harms (childcare deficit, Year 2 Librarian drop), **displacement shock (`-0.080 SD`) plus unprotected PBL dilution (`-0.052 SD`) exceed the entire 5-year combined benefit of eliminating both split classrooms and singleton grades (`+0.093 SD`)** under base causal literature.

---

_Source files:_ `data/literature-parameters.json`, `scripts/academic-model.py`, `data/model-outputs.json`.
