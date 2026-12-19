---
title: "K–12 School Closures & Consolidations: Empirical Literature Review"
order: 3.5
---

<!-- ⚠️ SOURCE-VERIFIED — Every numeric estimate traces to primary PDFs or explicitly flagged abstracts/secondary summaries. Never interpolate missing SEs. -->

# K–12 School Closures & Consolidations: Empirical Literature Review

> **Purpose:** Synthesize peer-reviewed and quasi-experimental evidence on K–12 school closures and consolidations across U.S. districts and Chile—testing how consistent estimated impacts are, separating **short-run test scores** from **receiving-school spillovers, attendance/discipline, and long-run attainment/earnings**, and stress-testing the displacement-shock parameters used in our **SPS 2027–28 merger model (QAE → John Hay)**.
>
> **Companion Data & Code:** [`data/literature_studies.csv`](../data/literature_studies.csv) · [`scripts/plot_literature_review.py`](../scripts/plot_literature_review.py) · Updated December 2026.

---

## Executive Takeaway

Across nine core quasi-experimental studies spanning Chicago, Texas, Michigan, Ohio, Philadelphia, New York City, New Orleans/Baton Rouge, and Chile—plus a 2026 Stanford fiscal study of California—the literature does **not** support a single universal "closure effect" (Cochran's `Q = 194.6`, `df = 7`, `I² = 96.4%` across the 8 verified-SE short-run displaced estimates). Instead, outcomes pivot sharply on **why a school closes** and **where students land**:

- **Short-run displaced test-score dips of ~−0.03 to −0.11 SD are common** when closures are driven by declining enrollment, fiscal stress, or lack clear quality upgrades (Texas: `−0.033***` math / `−0.034***` reading; Chicago NWEA Y1 math: `−0.096*`, ISAT math/reading: `−0.105**` / `−0.085**`).
- **Positive displaced gains appear mainly in accountability-driven closures** that move students out of severely low-performing schools into substantially higher-growth schools (Ohio Big Eight `+0.26 SD Δgrowth` → `+0.065***` / `+0.073***` by Y3; New Orleans elementary `ΔVAM +0.20–0.28 SD` → `+0.352*** SD`).
- **Beyond test scores, behavioral and long-run penalties are real and persistent:** Texas documents rising disciplinary days through Year 4 (`+0.634***` days, +26%) plus age 25–27 attainment and earnings losses (`−1.0 pp**` HS graduation, `−1.2 pp***` college enrollment, `−\$793***`/yr earnings). Chile records `+1.8 to +2.5 pp` higher dropout and `+3.9 to +4.4 pp` 5th-grade retention.
- **Implication for SPS (QAE → John Hay):** Our base-case displaced shock (`−0.075 SD`, Year 1 peak) sits squarely **between** Texas's declining-enrollment average (`−0.033 to −0.044 SD`) and Chicago's acute peak (`−0.096 to −0.105 SD`). Crucially, our **Steelmanned case (`−0.025 SD`) is *more* favorable to SPS than even the statewide Texas average**, leaving the policy verdict unchanged.

---

## 1. Study-by-Study Evidence Table (Verified Grounding Flags)

> **Strict Grounding Rule:** Only verified numbers from primary PDFs, published abstracts, or attributed secondary reviews appear below. Missing standard errors, CIs, or paywalled regression coefficients are explicitly flagged as `not reported / directional` or `SE not pub.`—never invented or interpolated.
>
> **Two Citation Corrections vs. Prior Drafts:** (1) **Bifulco & Schwegman (2020)** was published in the *Journal of Policy Analysis and Management* (Vol. 39, No. 1, pp. 96–130, DOI `10.1002/pam.22140`), not *Education Finance and Policy*. (2) **Gordon et al. (2018)** analyzes **47 closed elementary schools** in the Chapter 4 impact-evaluation sample (49 total closed/consolidated citywide including 2 other programs) and **48 welcoming schools**.

| Study & Venue | Setting & Sample | Design & Driver | Short-Run Displaced (SD) | Receiving Spillover | Attendance / Discipline | Long-Run / Mobility | Grounding Flag |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **[Gordon et al. (2018)](https://consortium.uchicago.edu/sites/default/files/2018-10/School%20Closings%20in%20Chicago-May2018-Consortium.pdf)**<br>UChicago Consortium | Chicago 2013 mass closures; 47 closed elem., 48 welcoming; 10,708 displaced K–7, 13,218 welcoming (95% Free or Reduced-Price Lunch [FRPL], 88% Black) | Student FE DiD vs. 49 unclosed watchlist schools · *Enrollment / fiscal* | **Y0 (2012–13):** ISAT `−0.107***` M / `−0.067**` R; NWEA Spring−Fall `−0.123**` M / `−0.109**` R.<br>**Y1:** ISAT `−0.105**` M / `−0.085**` R; NWEA `−0.096*` M / `−0.038` ns R.<br>**Y4:** NWEA `−0.108*` M / `−0.045` ns R. | **Y1 ISAT:** `−0.085**` R / `−0.063` ns M.<br>**Y1 NWEA:** `−0.011` ns R / `+0.006` ns M. | Absences `+0.05` ns (Y1); Suspensions `−0.02` ns (Y1). Core GPA Y3 `−0.088*`, Y4 `−0.114**`. | Welcoming transfer Fall '13: `+4.7* pp` overall (`+12*** pp` if relocated, `+3 pp` ns if stayed). Attainment not studied. | `exact_no_se` (Table B.9/B.10; stars only, SEs omitted in report) |
| **[Kim (2024)](https://edworkingpapers.com/sites/default/files/ai24-963.pdf)**<br>EdWorkingPaper 24-963 (rev. *AEJ:EP*) | Texas 1998–2015; 470 closed schools (324 SR-only, 146 SR+LR); 61,151 test / 122,911 behavior / 24,221 closed LR students (63% FRPL) | Nearest-neighbor matched DiD; cross-cohort DiD for LR · *90% demo/fiscal, 3% low-perf.* | **Y1–2 (Table 1):** Math **`−0.033***` (`0.010`)**, Reading **`−0.034***` (`0.007`)**.<br>**Y3–4:** Math `+0.011` (`0.011`, ns), Rdg `−0.003` (`0.009`, ns).<br>*(Excl. address-reuse coding closures: >`−0.05 SD` at Y1.)* | **Table A.2 raw pre-post** (no control): Math `−0.028` (`p<0.001`), Rdg `−0.018` (`p=0.002`). | Absence Y1–2 `+0.132*` (`0.077`) d; Y3–4 `+0.079` ns.<br>Discipline Y1–2 **`+0.362***` (`0.091`) d**, Y3–4 **`+0.634***` (`0.114`) d** (+26%). | **Ages 25–27 (N=155,660):** HS grad `−1.0 pp**` (`0.4 pp`), College enroll `−1.2 pp***` (`0.4 pp`), BA `−0.7 pp***` (`0.3 pp`), Emp. `−0.7 pp*` (`0.4 pp`), **Earnings `−\$793***` (`\$205`)**. | `exact_verified` (Tables 1–2); Fig. 2 `figure_labeled_point_est`; Table A.2 `descriptive_pre_post` |
| **[Brummet (2014)](https://doi.org/10.1016/j.jpubeco.2014.06.010)**<br>*J. Public Economics* 119:108–124 | Michigan statewide; 200+ school closures; sample N not reported in abstract | DiD / matched comparison · *Mixed (enrollment & perf.)* | *Not reported / directional:* No persistent harm on average; gains when displaced from low-performing schools. | *Not reported / directional:* Modest negative spillover on receiving-school peers. | Not studied. | Not studied. | `not_reported_directional` (PDF paywalled) |
| **[Engberg et al. (2012)](https://doi.org/10.1016/j.jue.2011.10.001)**<br>*J. Urban Economics* 71(2):189–203 | Anonymous shrinking U.S. urban district; exact counts paywalled | Residential IV + longitudinal FE · *Declining enrollment* | *Not reported / directional:* Adverse short-run academic effects unless moved to higher-VAM schools. | *Not reported / directional:* Null (no adverse academic/attendance spillover). | *Not reported / directional:* Initial attendance drop fades after Year 1. | Not studied. | `not_reported_directional` (PDF paywalled) |
| **[Carlson & Lavertu (2015)](http://edex.s3-us-west-2.amazonaws.com/publication/pdfs/School%20Closures%20and%20Student%20Achievement%20Report%20website%20final.pdf)**<br>Fordham Report + **[2016 *JUE*](https://doi.org/10.1016/j.jue.2016.07.001)** | Ohio urban (2006–12); 120 Big 8 district (`~17k` displaced, 92% econ. disadv.) & 78 charter (`~5.2k`, 74% econ. disadv.) | Student FE DiD (2015); Statutory RDD (2016) · *Mixed / Accountability* | **Big 8 Y1 (Table A1):** Math **`+0.025***` (`0.004`)**, Rdg **`+0.039***` (`0.004`)**; Y3 `+0.065***` / `+0.073***`.<br>**Charter Y1:** Math **`+0.079***` (`0.009`)**, Rdg **`+0.052***` (`0.010`)**; Y3 `+0.087***` / `+0.003` ns.<br>**2016 RDD:** cum. **`+0.2 to +0.3 SD`**. | Not studied. | Not studied. | Non-Big 8 (Table A3, range by baseline): Y1 Math `−0.035*` to `0.000`, Rdg `−0.018*` to `+0.006*`. | `exact_verified` (2015 Table A1); 2016 `range_abstract_only` |
| **[Steinberg & MacDonald (2019)](https://www.sciencedirect.com/science/article/pii/S0272775718302693)**<br>*Econ. of Education Review* 69:25–60 | Philadelphia 2011–13; 20 closed schools, 3,800+ displaced (gr. 3–8) | DiD / event study · *Mixed (low-perf. & under-enrolled)* | *Directional:* Null average displaced effect; gains only when moved to higher-performing schools w/ low displaced share. | **Y2 (via Fordham 2019):** Math **`−0.04 SD`**, ELA **`−0.06 SD`** (SE not pub. in summary). | Absences & OSS rose with distance (**`+5%` OSS days per extra mile**); worst at high-concentration receiving schools. | Not studied. | `secondary_summary_no_se` (PDF paywalled; Fordham 2019 summary) |
| **[Bifulco & Schwegman (2020)](https://doi.org/10.1002/pam.22140)**<br>*J. Policy Analysis & Mgmt.* 39(1):96–130 | NYC accountability-driven middle school closures; exact counts paywalled | DiD / matched comparison · *Low-perf. accountability* | *Not reported / directional:* Enrolled low-performing cohorts harmed; future / high-performing incoming cohorts gained (esp. math). | *Not reported / directional:* Null (no receiving-school harm). | Not studied. | Future cohorts redirected to higher-performing schools benefit. | `not_reported_directional` (PDF paywalled; venue corrected from EFP) |
| **[Bross, Harris & Liu (2016)](https://educationresearchalliancenola.org/files/publications/Bross-Harris-Liu-The-Effects-of-Performance-Based-School-Closure-and-Charter-Takeover-on-Student-Performance.pdf)**<br>ERA NOLA (rev. 2023 *EER*) | Louisiana; 16 NOLA elem. (92% FRPL, 96% Black), 7–10 NOLA HS, 5 BR HS | Matched DiD (Test Match preferred) · *Low-perf. accountability* | **NOLA Elem. Math Y2:** **`+0.352***` (`0.060`)** (pure closure `+0.449***`, `0.155`).<br>**BR HS Math Y2:** **`−0.279*` (`0.139`)**.<br>**NOLA HS Math:** `+0.327` (`0.261`, ns). | Not studied. | Not studied. | **BR HS Grad:** **`−10.9 pp**` (`4.5 pp`)**.<br>**NOLA HS Grad:** `+23.8 pp***` TM (`+4.2 pp` ns NT). Phase-outs > abrupt closures (directional, p. 29). | `exact_verified` (Tables 4–5); phase-out comparison `not_reported_directional` |
| **[Grau, Hojman & Mizala (2018)](https://doi.org/10.1016/j.econedurev.2018.05.003)**<br>*Econ. of Education Review* 65:1–17 | Chile market-based voucher system (2002–11); exact counts paywalled | Matching / DiD / IV · *Market-driven exit* | Not studied. | Not studied. | Not studied. | **HS dropout:** **`+1.8 to +2.5 pp`** (`+49% to +68%`).<br>**5th-gr retention:** **`+3.9 to +4.4 pp`**. | `range_abstract_only` (PDF paywalled; SEs not reported) |

> **Fiscal Context Callout — [Pearman (May 2026)](https://gettingdowntofacts.com/reports/fiscal-consequences-school-closures-california-evidence-statewide-synthetic-difference-differences-design), Stanford *Getting Down to Facts III*** *(widely covered via Education Week, June 2026):*
> Using a synthetic difference-in-differences (SDID) design across **all California public school districts (2011–2019; ~796 districts/yr, `N = 7,164` district-years)**, Pearman finds **no statistically significant improvement in fiscal balance** from entering a school-closure regime:
> - **Per-pupil expenditures:** `−\$447.30` (SE `\$387.86`, ns) vs. **per-pupil revenue:** `−\$432.70` (SE `\$443.78`, ns) → **funding deficit change:** `−\$70.46` (SE `\$204.62`, ns); **balanced-budget probability:** `+0.03` (SE `0.05`, ns).
> - **Urban district subgroup (`N = 1,026`):** larger spending cut (`−\$1,224.10*`, SE `\$489.55`), mostly erased by revenue drop (`−\$844.88***`, SE `\$251.88`) → net deficit change `−\$386.84` (ns).
> - **Mechanism (Table 4):** Closure regimes triggered an average loss of **`−287.67*` students (SE `137.27`)** while leaving **teachers (`+0.78`, SE `9.87`), principals (`+1.90`, SE `1.41`), and total staff (`+22.15`, SE `18.40`)** statistically unchanged.
> - **Relevance to SPS:** Because SPS proposes **no teacher layoffs** (relying on 8–10%/yr natural attrition to trim FTEs), California's flat-staffing trap is the exact fiscal risk SPS must manage—if student exits outpace non-backfill attrition, net savings shrink sharply (as modeled in our Year 2 Cliff visualizer).

---

## 2. Visual Synthesis (4 Reproducible Figures)

### Figure L1 — Short-Run Displaced Student Test Scores (Forest Plot)

![Short-Run Displaced Student Test Scores Forest Plot](./assets/lit-forest-short-run-sd.png)

**How to read:** Verified primary-PDF estimates only, ordered from most negative to most positive and coded by closure driver. Filled markers with bars show exact published 95% CIs; hollow markers (`†`) indicate exact primary-report estimates where standard errors were omitted (Gordon et al. 2018). The yellow band marks our SPS model's Year 1 displaced assumption range (`−0.075 SD` Base to `−0.025 SD` Steelman). Across the 12 estimates: **6 significantly negative, 1 null, 5 significantly positive**, with extreme heterogeneity (`I² = 96.4%`, `Q = 194.6`, `df = 7`) driven by closure context and destination-school quality—meaning pooling them into one grand average would be misleading.

---

### Figure L2 — Fade-Out vs. Persistence (Multi-Year Event-Study Overlay)

![Multi-Year Event-Study Overlay](./assets/lit-event-study-overlay.png)

**How to read:** Normalized timeline aligns the final/announcement year at `t = −1` and the first post-closure year at `t = 0`. Note the critical methodological difference: **Kim (2024)** and **Carlson & Lavertu (2015)** normalize `t = −1` to `0.000` (omitted reference), whereas **Gordon et al. (2018)** measures the **2012–13 Spring−Fall announcement-year drop directly** (`−0.123** SD` math, `−0.109** SD` reading). Texas dips modestly (`−0.044` math / `−0.029` reading at `t = 0`) and **recovers to null by Year 3 (`t = +2`)**; Chicago's **math lag persists four years later (`−0.108* SD`)** while reading rebounds to null; Ohio Big Eight (moving into `+0.26 SD` higher-growth schools) rises steadily to `+0.065***` / `+0.073***` by Year 3.

---

### Figure L3 — Multi-Outcome Consistency Matrix (9 Core Studies × 8 Domains)

![Multi-Outcome Consistency Matrix](./assets/lit-multi-outcome-matrix.png)

**How to read:** Short-run test scores are only one column of the policy ledger. Studies that track **receiving-school spillovers, attendance, discipline, attrition, or long-run attainment/earnings** frequently uncover costs even when displaced test scores look muted or recover (e.g., Texas's persistent `+0.634***` disciplinary days and `−\$793***`/yr earnings penalty; Philadelphia's `−0.04` / `−0.06 SD` receiving-school dip and `+5%` OSS per mile traveled; Chicago's `+4.7* pp` welcoming-school attrition, jumping to `+12*** pp` when welcoming students relocated buildings).

---

### Figure L4 — Where Does QAE → John Hay Sit?

![QAE to John Hay Contextualization Panel](./assets/lit-qae-hay-context-panel.png)

**How to read:** Panel A compares displaced-school poverty rates (FRPL %) and destination-minus-origin quality gaps (`Δ quality`, SD units where published). Every study reporting **net positive** displaced gains moved high-poverty students (63–95% FRPL) into **higher-growth / higher-scoring schools** (`+0.04 to +0.79 SD`). By contrast, **QAE → John Hay** displaces a far lower-poverty cohort (`10.1%` FRPL; `~21%` combined) into a campus with **−25.1 pp lower raw SBAC math proficiency** (`78.5% → 53.4%`; note WA OSPI does not publish SES-adjusted school VAM, so the y-position is strictly illustrative). Panel B summarizes five moderators side by side: QAE → John Hay enjoys favorable **poverty, distance (`~0.6 mi`), and cohort intactness**, mixed **staffing stability / announcement-year risk**, and **no measured receiving-school "upgrade" offset**.

---

## 3. Balanced Synthesis: Agreements, Divergences & SPS Model Calibration

### Where the Literature Agrees
1. **Modest, detectable short-run disruption (~−0.03 to −0.11 SD) is common** in the first 1–2 years whenever displaced students do not receive a substantial upgrade in school quality.
2. **Announcement-year disruption is real:** Gordon et al. (2018) detects a `−0.067**` to `−0.123** SD` drop *before* students even change buildings—directly relevant to SPS's Dec 2026 → Feb 2027 → Sept 2027 timeline.
3. **Destination-school quality is the dominant moderator for any upside:** Every statistically positive study (Ohio Big Eight `+0.26 SD Δgrowth`, Ohio charters `+0.79 SD`, NOLA elementary `+0.20–0.28 SD ΔVAM`, plus directional Michigan/Philadelphia/NYC findings) hinges on displaced students moving to *substantially better* schools.
4. **Non-test-score and older-student risks are consistently negative:** Across Texas, Philadelphia, Baton Rouge, and Chile, older cohorts (middle/high school), economically disadvantaged students, and students facing longer commutes or abrupt transitions suffer the sharpest behavioral, graduation, and earnings penalties.
5. **Fiscal savings are fragile when enrollment leaves faster than staffing:** Pearman (2026) shows zero average net fiscal improvement in California when districts lose ~287 students without commensurate teacher/principal reductions.

### Where the Literature Diverges
1. **Fade-out vs. persistence:** Texas's statewide demographic closures (`90%` enrollment/fiscal/reform) fully fade out on test scores by Year 3 (`+0.010` math, `+0.006` reading), whereas Chicago's 2013 mass elementary closures show a **persistent 4-year math lag (`−0.108* SD`)** alongside rebounded reading (`−0.045 ns`).
2. **Receiving-school spillovers:** Negative in **Philadelphia** (`−0.04` math / `−0.06` ELA at Y2; secondary summary) and **Chicago ISAT reading** (`−0.085**` at Y1, though NWEA was null), directional negative in **Michigan**, yet **null** in **NYC** and **Engberg et al. (2012)**. Influx concentration (e.g., 25% share in Philadelphia; ~45% incoming QAE share at John Hay!) appears to amplify strain.
3. **Overall sign of displaced test scores:** Strongly positive in **Ohio / NOLA elementary** (accountability upgrades from severely failing schools) vs. sharply negative in **Chicago / Baton Rouge HS** (distressed urban displacement or poor destination quality).

### What This Means for Our SPS 2027–28 Model Parameters

| Parameter | Current SPS Model (`literature-parameters.json`) | Verified Literature Benchmark | Calibration Assessment |
| :--- | :--- | :--- | :--- |
| **Displaced Y1 Peak** | **Base `−0.075 SD`**<br>Low `−0.030` · High `−0.130`<br>**Steelman `−0.025 SD`** | TX declining-enrollment: **`−0.033 to −0.044 SD`** (>`−0.05` excl. coding closures)<br>Chicago acute: **`−0.096 to −0.105 SD`** (Y0 `−0.123`) | **Keep Base at `−0.075 SD` as conservative midpoint, *not* because every closure equals Chicago, but because QAE → John Hay has no "upgrade" offset and merges ~45% displaced share.** Note clearly that a **Texas-calibrated sensitivity (`−0.040 SD`, fading Y3)** narrows the Base loss toward neutral—**while our existing Steelman (`−0.025 SD`) already beats even Texas.** |
| **5-Year Decay Path** | `[1.00, 0.60, 0.35, 0.15, 0.00]` | TX: `[1.0, 0.7, 0.0, 0.0]` (full fade Y3)<br>Chicago Math: `[1.0, 0.56, 1.2, 1.1]` (persists Y4) | **Well-bracketed.** Our decay sits midway between Texas's 2-year fade-out and Chicago's 4-year math persistence. |
| **Receiving Spillover** | **Base `−0.025 SD`**<br>Low `0.00` · High `−0.055`<br>**Steelman `−0.005 SD`** | Phila Y2: **`−0.04` M / `−0.06` ELA**<br>Chicago Y1: **`−0.085**` ISAT R** (NWEA ns)<br>TX raw: `−0.028` · NYC/Engberg: **Null** | **Conservative / slightly understated for John Hay's ~45% influx share**, which exceeds Philadelphia's ~25% high-concentration tier. |

**Bottom line on parameter adjustment:** We do **not** alter our published headline numbers (`model-outputs.json`) silently, because the broader literature confirms our existing **Base-to-Steelman band (`−0.075 SD` to `−0.025 SD`) already spans Chicago-like disruption down to *better-than-Texas* smooth consolidation**. Even if SPS executes as smoothly as the best declining-enrollment empirical benchmark (Texas, fading by Year 3) with zero PBL loss, **5-year academic gains remain modest (~+0.6 to +0.7 months, ~2.5–3 school days/year)**—making **operational conditions** (PBL MOA, field/facility funding, staffing floor, attrition retention) far more decisive than squeezing another `0.01 SD` out of the displacement assumption.
