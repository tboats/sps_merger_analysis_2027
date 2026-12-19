#!/usr/bin/env python3
"""
Cohort-Survival + Birth-to-Kindergarten Enrollment Projection Model
for John Hay Elementary, Queen Anne Elementary (QAE), and Combined K-5
(2026-27 through 2031-32).

Inputs (all verified, documented):
  1. data/qae_johnhay_by_grade_2014_2025.csv (WA OSPI rxjk-6ieq, ex-PK)
  2. WA DOH Center for Health Statistics King County live births (2009-2024;
     2025-2026 held flat at 2024 = 22,601 pending final release)
  3. SPS Dec 7, 2026 handout K-5 totals (JH: 216, QAE: 186, Combined: 402)
  4. SPS district-wide Seattle birth-to-K capture rates (seattleschools.org):
     2012-13 peak ~72%, 2020-21: 54.4%, 2021-22: 52.5%, 2022-23: 53.1%,
     2023-24: 53.3%, 2024-25: 53.5%.
  5. WSS split/singleton thresholds (operational-model.py / model-outputs.json):
     singleton <=26 K-3 / <=29 4-5; split-return threshold ~368 K-5.

Outputs:
  - data/qae_johnhay_projections_2026_2031.csv
  - data/qae_johnhay_projection_grades_2026_2031.csv
  - data/qae_johnhay_cohort_params.json
  - docs/assets/qae_johnhay_projections_2026_2031.png
"""

import csv
import json
import pathlib
import statistics
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
GRADE_CSV = REPO_ROOT / "data" / "qae_johnhay_by_grade_2014_2025.csv"
OUT_CSV = REPO_ROOT / "data" / "qae_johnhay_projections_2026_2031.csv"
OUT_GRADES_CSV = REPO_ROOT / "data" / "qae_johnhay_projection_grades_2026_2031.csv"
OUT_PARAMS = REPO_ROOT / "data" / "qae_johnhay_cohort_params.json"
OUT_PNG = REPO_ROOT / "docs" / "assets" / "qae_johnhay_projections_2026_2031.png"

GRADES = ["K", "G1", "G2", "G3", "G4", "G5"]
TRANS = [("K", "G1"), ("G1", "G2"), ("G2", "G3"), ("G3", "G4"), ("G4", "G5")]
PROJ_YEARS = [2026, 2027, 2028, 2029, 2030, 2031]

# WA DOH Center for Health Statistics: King County resident live births
KC_BIRTHS = {
    2009: 24514, 2010: 24630, 2011: 25032, 2012: 24910, 2013: 25348, 2014: 25487,
    2015: 25131, 2016: 25677, 2017: 24909, 2018: 24005, 2019: 23756, 2020: 23319,
    2021: 23100, 2022: 22669, 2023: 22127, 2024: 22601,
    # 2025 & 2026 held flat at latest published 2024 level (pending WA DOH release)
    2025: 22601, 2026: 22601,
}

# Actual SPS Dec 7, 2026 K-5 handout totals
ACTUAL_2026_JH = 216
ACTUAL_2026_QAE = 186
SPLIT_THRESHOLD = 368


def load_ospi_grades():
    out = {"John Hay": {}, "QAE": {}}
    with open(GRADE_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["school"]][int(r["year"])] = {g: float(r[g]) for g in GRADES}
    return out


def compute_survival(school_dict, start_years):
    return {
        f"{g1}->{g2}": statistics.mean([school_dict[y + 1][g2] / school_dict[y][g1] for y in start_years])
        for g1, g2 in TRANS
    }


def step_forward(vec, k_next, survival, shock=1.0):
    """Propagate a grade vector 1 year forward with optional one-time transition shock."""
    nxt = {"K": k_next * shock}
    for g1, g2 in TRANS:
        nxt[g2] = vec[g1] * survival[f"{g1}->{g2}"] * shock
    return nxt


def scale_to_total(vec, target):
    s = sum(vec.values())
    return {g: vec[g] * (target / s) for g in GRADES}


def count_wss_regimes(vec):
    """Estimate singleton grades and split-trigger grades from a grade vector."""
    singletons = 0
    split_triggers = 0
    for g in GRADES:
        n = round(vec[g])
        is_k3 = g in ("K", "G1", "G2", "G3")
        if is_k3:
            if n <= 26:
                singletons += 1
            elif (27 <= n <= 40) or (51 <= n <= 62):
                split_triggers += 1
        else:
            if n <= 29:
                singletons += 1
            elif (30 <= n <= 46) or (57 <= n <= 70):
                split_triggers += 1
    return singletons, split_triggers


def propagate_scenario(init_vec, k_series, survival, transition_year=None, transition_attrition=0.0):
    out = {2026: dict(init_vec)}
    for y in PROJ_YEARS[1:]:
        shock = (1.0 - transition_attrition) if (transition_year == y) else 1.0
        out[y] = step_forward(out[y - 1], k_series[y], survival, shock=shock)
    return out


def main():
    ospi = load_ospi_grades()

    # 1. Empirical cohort survival ratios
    # Recent stabilized window: transitions 2022->2023, 2023->2024, 2024->2025
    jh_surv_rec = compute_survival(ospi["John Hay"], [2022, 2023, 2024])
    qae_surv_rec = compute_survival(ospi["QAE"], [2022, 2023, 2024])
    # Pre-COVID JH benchmark (2014->2019 transitions): high-retention benchmark
    jh_surv_precovid = compute_survival(ospi["John Hay"], [2014, 2015, 2016, 2017, 2018])
    qae_surv_precovid = compute_survival(ospi["QAE"], [2014, 2015, 2016, 2017, 2018])

    # Enrollment-weighted combined survival (recent)
    comb_surv_rec = {
        k: (ACTUAL_2026_JH * jh_surv_rec[k] + ACTUAL_2026_QAE * qae_surv_rec[k]) / (ACTUAL_2026_JH + ACTUAL_2026_QAE)
        for k in jh_surv_rec
    }
    # Improved / stabilized retention benchmark (capped at 1.000 to avoid artificial inflation)
    surv_stabilized = {k: min(1.000, v) for k, v in jh_surv_precovid.items()}

    # 2. Birth-to-K capture rates (recent 3-year mean: 2023-24, 2024-25, 2025-26)
    jh_k_rate = statistics.mean([ospi["John Hay"][y]["K"] / KC_BIRTHS[y - 5] for y in [2023, 2024, 2025]])
    qae_k_rate = statistics.mean([ospi["QAE"][y]["K"] / KC_BIRTHS[y - 5] for y in [2023, 2024, 2025]])
    comb_k_rate = jh_k_rate + qae_k_rate

    # Incoming K series driven by WA DOH King County births lagged 5 years
    k_jh_base = {y: jh_k_rate * KC_BIRTHS[y - 5] for y in PROJ_YEARS}
    k_qae_base = {y: qae_k_rate * KC_BIRTHS[y - 5] for y in PROJ_YEARS}
    k_comb_base = {y: comb_k_rate * KC_BIRTHS[y - 5] for y in PROJ_YEARS}

    # Out-of-sample 1-year validation (2025-26 -> 2026-27) before scaling to Dec 7 handout
    jh_pred_26 = step_forward(ospi["John Hay"][2025], k_jh_base[2026], jh_surv_rec)
    qae_pred_26 = step_forward(ospi["QAE"][2025], k_qae_base[2026], qae_surv_rec)
    pred_26_jh_tot = sum(jh_pred_26.values())
    pred_26_qae_tot = sum(qae_pred_26.values())

    # Calibrate 2026-27 grade vectors proportionally to exact Dec 7 handout totals (216, 186)
    jh_2026 = scale_to_total(jh_pred_26, ACTUAL_2026_JH)
    qae_2026 = scale_to_total(qae_pred_26, ACTUAL_2026_QAE)
    comb_2026 = {g: jh_2026[g] + qae_2026[g] for g in GRADES}

    # 3. Propagate all scenarios (2026-27 -> 2031-32)
    sq_rec_jh = propagate_scenario(jh_2026, k_jh_base, jh_surv_rec)
    sq_rec_qae = propagate_scenario(qae_2026, k_qae_base, qae_surv_rec)

    sq_stab_jh = propagate_scenario(jh_2026, k_jh_base, surv_stabilized)
    sq_stab_qae = propagate_scenario(qae_2026, k_qae_base, surv_stabilized)

    mg_rec_0 = propagate_scenario(comb_2026, k_comb_base, comb_surv_rec, transition_year=2027, transition_attrition=0.00)
    mg_rec_10 = propagate_scenario(comb_2026, k_comb_base, comb_surv_rec, transition_year=2027, transition_attrition=0.10)
    mg_rec_20 = propagate_scenario(comb_2026, k_comb_base, comb_surv_rec, transition_year=2027, transition_attrition=0.20)
    mg_stab_0 = propagate_scenario(comb_2026, k_comb_base, surv_stabilized, transition_year=2027, transition_attrition=0.00)
    mg_stab_10 = propagate_scenario(comb_2026, k_comb_base, surv_stabilized, transition_year=2027, transition_attrition=0.10)

    # 4. Save parameters JSON
    params = {
        "model": "Cohort-Survival + WA DOH King County Birth-to-K Capture",
        "backtest_2026_27_unadjusted": {
            "john_hay_pred": round(pred_26_jh_tot, 1),
            "john_hay_actual": ACTUAL_2026_JH,
            "qae_pred": round(pred_26_qae_tot, 1),
            "qae_actual": ACTUAL_2026_QAE,
            "combined_pred": round(pred_26_jh_tot + pred_26_qae_tot, 1),
            "combined_actual": ACTUAL_2026_JH + ACTUAL_2026_QAE,
        },
        "birth_to_k_per_1000_kc_births_2023_25_mean": {
            "john_hay": round(jh_k_rate * 1000, 3),
            "qae": round(qae_k_rate * 1000, 3),
            "combined": round(comb_k_rate * 1000, 3),
        },
        "survival_ratios": {
            "john_hay_recent_2022_25": {k: round(v, 4) for k, v in jh_surv_rec.items()},
            "qae_recent_2022_25": {k: round(v, 4) for k, v in qae_surv_rec.items()},
            "combined_recent_2022_25": {k: round(v, 4) for k, v in comb_surv_rec.items()},
            "john_hay_precovid_2014_19": {k: round(v, 4) for k, v in jh_surv_precovid.items()},
            "qae_precovid_2014_19": {k: round(v, 4) for k, v in qae_surv_precovid.items()},
            "stabilized_cap100": {k: round(v, 4) for k, v in surv_stabilized.items()},
        },
        "sps_seattle_birth_to_k_capture_published": {
            "2012-13_peak": 0.720,
            "2020-21": 0.544,
            "2021-22": 0.525,
            "2022-23": 0.531,
            "2023-24": 0.533,
            "2024-25": 0.535,
        },
        "kc_births_wa_doh": KC_BIRTHS,
    }
    OUT_PARAMS.write_text(json.dumps(params, indent=2), encoding="utf-8")

    # 5. Save summary CSV
    sum_rows = []
    for y in PROJ_YEARS:
        sy = f"{y}–{str(y+1)[-2:]}"
        sq_r_jh_t = round(sum(sq_rec_jh[y].values()))
        sq_r_qae_t = round(sum(sq_rec_qae[y].values()))
        sq_s_jh_t = round(sum(sq_stab_jh[y].values()))
        sq_s_qae_t = round(sum(sq_stab_qae[y].values()))
        sum_rows.append({
            "year": y,
            "school_year": sy,
            "kc_births_lag5": KC_BIRTHS[y - 5],
            "proj_k_combined": round(k_comb_base[y]),
            "sq_recent_jh": sq_r_jh_t,
            "sq_recent_qae": sq_r_qae_t,
            "sq_recent_combined": sq_r_jh_t + sq_r_qae_t,
            "sq_stabilized_jh": sq_s_jh_t,
            "sq_stabilized_qae": sq_s_qae_t,
            "sq_stabilized_combined": sq_s_jh_t + sq_s_qae_t,
            "merged_recent_0pct": round(sum(mg_rec_0[y].values())),
            "merged_recent_10pct": round(sum(mg_rec_10[y].values())),
            "merged_recent_20pct": round(sum(mg_rec_20[y].values())),
            "merged_stabilized_0pct": round(sum(mg_stab_0[y].values())),
            "merged_stabilized_10pct": round(sum(mg_stab_10[y].values())),
            "wss_split_return_threshold": SPLIT_THRESHOLD,
        })
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sum_rows[0].keys()))
        w.writeheader()
        w.writerows(sum_rows)

    # 6. Save grade-by-grade CSV
    g_rows = []
    for label, d in [
        ("SQ_Recent_JH", sq_rec_jh),
        ("SQ_Recent_QAE", sq_rec_qae),
        ("SQ_Stabilized_JH", sq_stab_jh),
        ("SQ_Stabilized_QAE", sq_stab_qae),
        ("Merged_Recent_0pct", mg_rec_0),
        ("Merged_Recent_10pct", mg_rec_10),
        ("Merged_Recent_20pct", mg_rec_20),
        ("Merged_Stabilized_0pct", mg_stab_0),
        ("Merged_Stabilized_10pct", mg_stab_10),
    ]:
        for y in PROJ_YEARS:
            sg, sp = count_wss_regimes(d[y])
            g_rows.append({
                "scenario": label,
                "school_year": f"{y}–{str(y+1)[-2:]}",
                "K": round(d[y]["K"]),
                "G1": round(d[y]["G1"]),
                "G2": round(d[y]["G2"]),
                "G3": round(d[y]["G3"]),
                "G4": round(d[y]["G4"]),
                "G5": round(d[y]["G5"]),
                "total_k5": round(sum(d[y].values())),
                "wss_singleton_grades": sg,
                "wss_split_trigger_grades": sp,
            })
    with open(OUT_GRADES_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(g_rows[0].keys()))
        w.writeheader()
        w.writerows(g_rows)

    # Print summary to console
    print("=== OUT-OF-SAMPLE BACKTEST (2025-26 -> 2026-27) ===")
    print(f"  John Hay: pred={pred_26_jh_tot:.1f} vs actual={ACTUAL_2026_JH}")
    print(f"  QAE:      pred={pred_26_qae_tot:.1f} vs actual={ACTUAL_2026_QAE}")
    print(f"  Combined: pred={pred_26_jh_tot+pred_26_qae_tot:.1f} vs actual={ACTUAL_2026_JH+ACTUAL_2026_QAE} ({100*(pred_26_jh_tot+pred_26_qae_tot-402)/402:+.1f}%)")
    print("\n=== BIRTH-TO-K (per 1,000 King County births, 2023-25 mean) ===")
    print(f"  JH={jh_k_rate*1000:.2f}  QAE={qae_k_rate*1000:.2f}  Combined={comb_k_rate*1000:.2f}")
    print("\n=== SUMMARY TABLE (2026-27 to 2031-32) ===")
    print(f"{'SY':<8} {'KC_b-5':>7} {'K_comb':>6} | {'SQ_Rec':>6} {'SQ_Stab':>7} | {'MgR_0':>5} {'MgR_10':>6} {'MgR_20':>6} | {'MgS_0':>5} {'MgS_10':>6}")
    for r in sum_rows:
        print(f"{r['school_year']:<8} {r['kc_births_lag5']:>7,} {r['proj_k_combined']:>6} | "
              f"{r['sq_recent_combined']:>6} {r['sq_stabilized_combined']:>7} | "
              f"{r['merged_recent_0pct']:>5} {r['merged_recent_10pct']:>6} {r['merged_recent_20pct']:>6} | "
              f"{r['merged_stabilized_0pct']:>5} {r['merged_stabilized_10pct']:>6}")

    # 7. Generate 3-panel graphic
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
    })

    fig = plt.figure(figsize=(13.8, 9.5), dpi=180, facecolor="white")
    gs = fig.add_gridspec(2, 2, height_ratios=[0.95, 1.32], hspace=0.36, wspace=0.20,
                          left=0.065, right=0.96, top=0.87, bottom=0.10)

    ax_b = fig.add_subplot(gs[0, 0])   # Top-left: KC births lagged 5 yrs + SPS capture
    ax_r = fig.add_subplot(gs[0, 1])   # Top-right: Cohort survival ratios
    ax_p = fig.add_subplot(gs[1, :])   # Bottom full: 5-year projections

    # ---- Panel A: King County Births (lagged 5 yrs -> K entry year) ----
    b_k_years = list(range(2014, 2032))
    b_vals = [KC_BIRTHS[ky - 5] for ky in b_k_years]
    ax_b.set_facecolor("#FAFBFD")
    ax_b.grid(True, axis="y", color="#E2E8F0", linewidth=0.7, zorder=0)
    bar_colors = ["#94A3B8" if ky <= 2025 else ("#2A9D8F" if ky <= 2029 else "#CBD5E1") for ky in b_k_years]
    ax_b.bar(b_k_years, b_vals, color=bar_colors, width=0.74, edgecolor="white", linewidth=0.5, zorder=3)
    ax_b.set_ylim(19500, 27200)
    ax_b.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax_b.set_xticks(range(2014, 2032, 3))
    ax_b.set_xticklabels([f"{y}–{str(y+1)[-2:]}" for y in range(2014, 2032, 3)], fontsize=8.0)
    ax_b.axvline(2025.5, color="#475569", linestyle="--", linewidth=1.0, zorder=4)
    ax_b.text(2025.7, 26850, "2026–29\nknown\nbirths", fontsize=6.9, color="#1F7A6F", fontweight="bold", va="top")
    ax_b.annotate("Trough:\n22,127\n(b.2023)", xy=(2028, 22127), xytext=(2027.3, 24350),
                  fontsize=6.8, color="#0F172A", ha="center",
                  arrowprops=dict(arrowstyle="->", color="#475569", lw=0.7))
    ax_b.annotate("SPS capture:\n72% (2012) →\n53.5% (2024–25)", xy=(2024, 23756), xytext=(2019.0, 26500),
                  fontsize=7.0, color="#334155", va="top",
                  bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#CBD5E1", alpha=0.95))
    ax_b.set_ylabel("King County Births (5 yrs prior)", fontsize=9.0, fontweight="bold", color="#1E293B")
    ax_b.set_title("A. Incoming K Driver: WA DOH King County Births (Lagged 5 Yrs)",
                   fontsize=10.1, fontweight="bold", color="#0F172A", loc="left", pad=7)
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)

    # ---- Panel B: Empirical Grade-to-Grade Cohort Survival Ratios ----
    t_labels = ["K→1st", "1st→2nd", "2nd→3rd", "3rd→4th", "4th→5th"]
    tx = np.arange(len(t_labels))
    w = 0.25
    v_jh_pre = [jh_surv_precovid[k] for k in ["K->G1", "G1->G2", "G2->G3", "G3->G4", "G4->G5"]]
    v_jh_rec = [jh_surv_rec[k] for k in ["K->G1", "G1->G2", "G2->G3", "G3->G4", "G4->G5"]]
    v_qae_rec = [qae_surv_rec[k] for k in ["K->G1", "G1->G2", "G2->G3", "G3->G4", "G4->G5"]]

    ax_r.set_facecolor("#FAFBFD")
    ax_r.grid(True, axis="y", color="#E2E8F0", linewidth=0.7, zorder=0)
    ax_r.axhline(1.0, color="#475569", linestyle="--", linewidth=0.9, zorder=1)
    ax_r.bar(tx - w, v_jh_pre, width=w, color="#1D4E89", label="JH Pre-COVID (2014–19, avg 0.981)", zorder=3)
    ax_r.bar(tx, v_jh_rec, width=w, color="#2A9D8F", label="JH Recent (2022–25, avg 0.927)", zorder=3)
    ax_r.bar(tx + w, v_qae_rec, width=w, color="#E76F51", label="QAE Recent (2022–25, avg 0.918)", zorder=3)
    ax_r.set_xticks(tx)
    ax_r.set_xticklabels(t_labels, fontsize=8.6, fontweight="bold")
    ax_r.set_ylim(0.71, 1.07)
    ax_r.set_ylabel("Retention Ratio (Next / Prior)", fontsize=9.0, fontweight="bold", color="#1E293B")
    ax_r.set_title("B. Empirical Cohort Survival Ratios (OSPI Grade-to-Grade)",
                   fontsize=10.1, fontweight="bold", color="#0F172A", loc="left", pad=7)
    ax_r.legend(loc="lower center", ncol=1, fontsize=7.0, frameon=True, facecolor="white", edgecolor="#CBD5E1")
    ax_r.spines["top"].set_visible(False)
    ax_r.spines["right"].set_visible(False)

    # ---- Panel C: Cohort-Survival Combined K-5 Projections ----
    hist_y = [2019, 2020, 2022, 2023, 2024, 2025, 2026]
    hist_c = [719, 609, 477, 471, 417, 401, 402]

    ax_p.set_facecolor("#FAFBFD")
    ax_p.grid(True, axis="y", color="#E2E8F0", linewidth=0.8, zorder=0)
    ax_p.grid(True, axis="x", color="#E2E8F0", linewidth=0.5, linestyle=":", zorder=0)
    ax_p.axvline(2026, color="#64748B", linestyle="--", linewidth=1.1, zorder=1)
    ax_p.text(2026.12, 710, "Cohort-Survival Projections →\n(2026–27 = 402 K–5 actual)", fontsize=8.0, color="#475569", va="top")

    # Actual historical (with dotted skip across 2021 VOPP)
    ax_p.plot([2019, 2020], [719, 609], color="#0F172A", linewidth=2.4, marker="o", markersize=4.0, zorder=5)
    ax_p.plot([2020, 2022], [609, 477], color="#0F172A", linewidth=1.2, linestyle=":", alpha=0.6, zorder=4)
    ax_p.plot([2022, 2023, 2024, 2025, 2026], [477, 471, 417, 401, 402],
              color="#0F172A", linewidth=2.4, marker="o", markersize=4.0, label="Actual Combined K–5 (2021–22 VOPP omitted)", zorder=5)

    # Split-return threshold
    ax_p.axhline(SPLIT_THRESHOLD, color="#DC2626", linestyle="--", linewidth=1.2, zorder=2,
                 label="WSS split-return threshold (~368 K–5)")

    py = PROJ_YEARS
    sq_r = [r["sq_recent_combined"] for r in sum_rows]
    sq_s = [r["sq_stabilized_combined"] for r in sum_rows]
    m_r0 = [r["merged_recent_0pct"] for r in sum_rows]
    m_r10 = [r["merged_recent_10pct"] for r in sum_rows]
    m_r20 = [r["merged_recent_20pct"] for r in sum_rows]
    m_s10 = [r["merged_stabilized_10pct"] for r in sum_rows]

    ax_p.plot(py, sq_s, color="#1D4E89", linewidth=2.3, linestyle="--", marker="s", markersize=4.0,
              label=f"No Merger — Stabilized Retention (pre-COVID avg ~0.981) → {sq_s[-1]}", zorder=4)
    ax_p.plot(py, m_s10, color="#3B82F6", linewidth=2.1, linestyle="-.", marker="D", markersize=3.6,
              label=f"Merged — Stabilized Retention + 10% Transition Loss → {m_s10[-1]}", zorder=4)
    ax_p.plot(py, sq_r, color="#2A9D8F", linewidth=2.3, marker="o", markersize=3.8,
              label=f"No Merger / Merged 0% — Recent Survival (avg ~0.924) → {sq_r[-1]}", zorder=4)
    ax_p.plot(py, m_r10, color="#B78A1F", linewidth=2.2, marker="^", markersize=4.0,
              label=f"Merged — Recent Survival + 10% Transition Loss → {m_r10[-1]}", zorder=4)
    ax_p.plot(py, m_r20, color="#E76F51", linewidth=2.2, marker="v", markersize=4.0,
              label=f"Merged — Recent Survival + 20% Transition Loss → {m_r20[-1]}", zorder=4)

    # End labels (explicitly nudged to eliminate any vertical overlap)
    ax_p.text(2031.18, sq_s[-1] + 5, f"{sq_s[-1]}", fontsize=8.1, fontweight="bold", color="#1D4E89", va="center")
    ax_p.text(2031.18, m_s10[-1] - 4, f"{m_s10[-1]}", fontsize=8.1, fontweight="bold", color="#3B82F6", va="center")
    ax_p.text(2031.18, sq_r[-1] + 7, f"{sq_r[-1]}", fontsize=8.1, fontweight="bold", color="#2A9D8F", va="center",
              bbox=dict(boxstyle="square,pad=0.05", fc="white", ec="none", alpha=0.85))
    ax_p.text(2031.18, m_r10[-1] - 2, f"{m_r10[-1]}", fontsize=8.1, fontweight="bold", color="#B78A1F", va="center")
    ax_p.text(2031.18, m_r20[-1] - 11, f"{m_r20[-1]}", fontsize=8.1, fontweight="bold", color="#E76F51", va="center")

    ax_p.text(2019.05, SPLIT_THRESHOLD + 7, "~368 K–5: splits likely return",
              fontsize=7.6, fontweight="bold", color="#DC2626", va="bottom")

    ax_p.set_xlim(2018.6, 2032.1)
    ax_p.set_ylim(200, 750)
    ax_p.set_xticks(range(2019, 2032, 1))
    ax_p.set_xticklabels([f"{y}–{str(y+1)[-2:]}" for y in range(2019, 2032, 1)], fontsize=8.0, rotation=25, ha="right")
    ax_p.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax_p.set_ylabel("Combined K–5 Enrollment (Students)", fontsize=10.0, fontweight="bold", color="#1E293B")
    ax_p.set_title("C. Cohort-Survival K–5 Projections: Ongoing Retention vs. One-Time Merger Attrition (2019–20 to 2031–32)",
                   fontsize=10.7, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax_p.legend(loc="lower left", fontsize=7.3, frameon=True, facecolor="white", edgecolor="#CBD5E1", ncol=2)
    ax_p.spines["top"].set_visible(False)
    ax_p.spines["right"].set_visible(False)

    fig.suptitle(
        "Cohort-Survival & Birth-to-K Projections: QAE + John Hay Combined K–5 (2026–27 to 2031–32)",
        fontsize=13.5, fontweight="bold", color="#0F172A", y=0.955,
    )
    fig.text(
        0.5, 0.916,
        "Grade-by-grade propagation from actual 2025–26 OSPI cohorts (calibrated to 2026–27 = 402 K–5) + WA DOH King County live births",
        fontsize=9.1, color="#475569", ha="center",
    )
    bt_tot = pred_26_jh_tot + pred_26_qae_tot
    bt_pct = 100.0 * (bt_tot - 402.0) / 402.0
    fig.text(
        0.065, 0.015,
        "Sources: WA OSPI rxjk-6ieq grade-level history (2014–15 to 2025–26 ex-PK); WA DOH King County resident live births (2009–2024; 2025–26 held flat at 22,601);\n"
        "SPS published Seattle birth-to-K capture rates (2012–13 peak ~72%, 2024–25: 53.5%); SPS Dec 7, 2026 handout (402 K–5). "
        f"1-yr unadjusted backtest (2025–26→2026–27): {bt_tot:.0f} predicted vs. 402 actual ({bt_pct:+.1f}%).",
        fontsize=7.3, color="#64748B", va="bottom",
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=180)
    print(f"\nSaved chart to {OUT_PNG}")


if __name__ == "__main__":
    main()
