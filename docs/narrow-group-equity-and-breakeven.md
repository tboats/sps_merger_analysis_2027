---
title: "Narrow-Group Equity & Break-Even Decision Frontiers"
order: 5
---

# Narrow-Group Equity Audit & Break-Even Policy Thresholds

<!-- ⚠️ SOURCE-VERIFIED — Cross-referenced with data/model-outputs.json, scripts/breakeven-solver.py, and data/literature-parameters.json on 2026-12-07 -->

> **Version**: 0.1.0 | **Last reviewed**: 2026-12-07

---

## 1. Why Aggregate Averages Mislead: The 5-Cohort Equity Matrix

A central risk in school consolidation debates is treating an enrollment-weighted average as representative of every student. Disaggregating QAE + John Hay impacts across **5 distinct cohorts** at `10%` attrition reveals sharp distributional winners and losers—and shows how **campus site choice flips which families bear the loss**:

![Narrow-Group Equity Matrix](./assets/narrow-group-equity-matrix.png)

| Narrow Cohort | Merge at QAE (Unprotected) | Merge at QAE (Protected*) | Merge at John Hay (Unprotected) | Merge at John Hay (Protected*) | Primary Driver of Harm / Gain |
| :-- | :--: | :--: | :--: | :--: | :-- |
| **1. Receiving-Campus Gen-Ed** | **`+0.80 mo`** | **`+0.80 mo`** | **`+0.56 mo`** | **`+0.56 mo`** | Captures split/PLC gains with only brief Year 1 spillover |
| **2. Displaced-Campus Gen-Ed** | `-0.83 mo` | `-0.83 mo` | `-0.59 mo` | `-0.59 mo` | Bears full Year 1–4 building-closure mobility shock |
| **3. Option / PBL Cohort (QAE)** | `-0.22 mo` | **`+0.68 mo`** | **`-1.83 mo`** | `-0.70 mo` | Site choice + SEA seniority PBL dilution (`1 - retention`) |
| **4. Low-Income, McKinney-Vento & ELL** | **`-1.81 mo`** | `-0.88 mo` | **`+0.21 mo`** | **`+0.21 mo`** | **2.02-month site flip:** closing John Hay displaces `3x` higher LI/ELL & on-site wraparound facilities |
| **5. Special Education (IEP) & SPP+** | **`-2.79 mo`** | **`-2.79 mo`** | **`-2.33 mo`** | **`-2.33 mo`** | **Worst hit in every scenario:** `1.4x` transition multiplier + Gershenson & Langbein (2015) grade-cohort size drag |
| **5b. Working Families (Childcare, Ledger B)** | `41–53` seat deficit | `41–53` seat deficit | `31–43` seat deficit | `31–43` seat deficit | State square-footage caps freeze licensed seats as headcount doubles |

### Three Distributional Takeaways for QAE & John Hay Families

1. **Receiving-campus general-education students are the ONLY consistent academic winners (`+0.56 to +0.80 mo`).** For a general-ed student whose building stays open (and whose PBL program is protected), merging genuinely looks modestly positive.
2. **Special Education students lose `-2.33 to -2.79 months` regardless of site choice.** Even if John Hay stays open (preserving Focus/Extended Resource rooms and SPP+ preschool), doubling grade-cohort size from `~36` to `~60–67` students triggers Gershenson & Langbein's persistent `-0.015 SD` per `+10` added grade-cohort students penalty—meaning SpEd requires dedicated co-teaching/paraeducator offsets, not status-quo ratios.
3. **The Queen Anne Site Dilemma is a direct trade-off between QAE's PBL Option Cohort and John Hay's Low-Income / McKinney-Vento / ELL Cohort:**
   - **Merge at QAE (Protected)** yields `+0.68 mo` for QAE PBL students, but imposes `-0.88 mo` (`-1.81 mo` unprotected) on Low-Income/McKinney-Vento/ELL students, forces 4–5 lunch waves starting at 10:15–10:50 AM, cuts play space to `51–56 sq ft/pupil`, and costs `\$700K` more in capital retrofits.
   - **Merge at John Hay (Protected)** flips Low-Income/McKinney-Vento/ELL to **`+0.21 mo`**, cuts SpEd loss by `0.46 mo`, keeps 3 normal lunch waves (11:25 AM) and `107–118 sq ft/pupil` play space, and saves `\$700K` more—*but* inflicts `-0.70 mo` (`-1.83 mo` unprotected) on QAE's PBL families because QAE becomes the displaced campus.

---

## 2. Break-Even Decision Frontiers (Solving Backward)

Instead of arguing solely over point estimates, our break-even solver (`scripts/breakeven-solver.py`) asks: **"What exact conditions must be true for a merger to break even (`0.0 months`) against Status Quo?"**

![Break-Even Decision Frontiers](./assets/breakeven-decision-frontiers.png)

| Break-Even Question | Merge at QAE | Merge at John Hay | Policy Interpretation |
| :-- | :--: | :--: | :-- |
| **Attrition % where AP drops `0.5 → 0.0 FTE`** | **`7.0%`** | **`7.0%`** | Less than half of SPS's historical `20%` closure attrition eliminates the AP in Year 2. |
| **Attrition % where Split Classes RETURN (Yr 2)** | **`8.5%`** | **`8.5%`** | Once ~35 families leave, SPS's own WSS formula re-introduces split classes—defeating the stated goal. |
| **Split-Class Gain Required to Break Even (`0%` attr., unprotected)** | **`+0.097 SD/yr`** | **`+0.081 SD/yr`** | Requires `2.3x–2.8x` the US urban causal base (`+0.035 SD/yr`). |
| **Split-Class Gain Required to Break Even (`10%` attr., unprotected)** | **`+0.103 SD/yr`** | **`+0.085 SD/yr`** | Exceeds the entire US urban causal high bound (`+0.080 SD/yr`) at both sites! |
| **Split-Class Gain Required if PBL & Wraparound Protected (`10%` attr.)** | **`+0.082 SD/yr`** | **`+0.064 SD/yr`** | Still near the top of US causal estimates (`Sims 2008` upper end). |
| **Min PBL Retention Rate for QAE Option Cohort to Break Even** | **`62.2%`** (`0%`) / **`64.6%`** (`10%`) | **Unreachable** (`>100%`) | At QAE, binding SEA protection of ≥65% PBL staffing makes QAE cohort break even; at John Hay, displacement shock exceeds split/PLC gains even at 100% PBL retention. |
| **5-Year Fiscal Break-Even Attrition %** | **`>35%`** (always positive) | **`>35%`** (always positive) | Fiscal savings remain positive even under severe attrition—confirming the merger's core return is fiscal, not academic. |

---

## 3. Translating the Math into Binding PTSA / School Board Guardrails

If the Seattle School Board votes to merge QAE and John Hay in February/March 2027, the math identifies **five non-negotiable written commitments** needed to move the merger close to academic break-even and prevent severe narrow-group harm:

1. **3-Year WSS Override Floor:** Lock in `0` split classrooms, `0.5+ FTE` Assistant Principal, `1.0+ FTE` Librarian, and `1.0 FTE` Music through at least **2029–30 (Years 1–3)** regardless of enrollment dips up to `15%`.
2. **Targeted John Hay Refresh + Reuse of Vacated QAE Campus:** Under the Dec 16 `QAE → John Hay` proposal, fund the `~\$1.1M` HVAC/accessibility/classroom refresh at John Hay before Day 1 while preserving its 175-seat lunchroom, scratch kitchen, SPP+ rooms, sensory rooms, and laundry/showers (and consider leasing vacated QAE space for childcare/community use).
3. **Written SEA Memorandum of Agreement (MOA) for PBL:** Guarantee `≥90%` PBL-trained teacher retention and PBL curriculum governance past Year 1, exempting core PBL positions from standard SEA seniority displacement and natural non-backfill drift.
4. **SpEd Cohort-Size Offset Package:** Fund additional co-teaching / instructional assistant FTE scaled directly to grade-cohort expansion to counter the Gershenson & Langbein (2015) SpEd drag.
5. **Expanded On-Site Licensed Childcare Contract:** Secure DCYF-licensed space for `+31 to +43` additional before/after-school seats at John Hay (or `+40 to +55` across QAE/John Hay) before open-enrollment priority deadlines (spring 2027) to prevent working-parent attrition from triggering the `8.5%` Year 2 split-class cliff.

---

_Source files:_ `data/model-outputs.json`, `scripts/breakeven-solver.py`, `docs/assets/narrow-group-equity-matrix.png`, `docs/assets/breakeven-decision-frontiers.png`.
