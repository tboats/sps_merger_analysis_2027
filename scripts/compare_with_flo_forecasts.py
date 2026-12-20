#!/usr/bin/env python3
"""
Merge official SPS / FLO Analytics (April 2024) enrollment forecasts
(Table A-1, A-2, A-3, A-4 — preschool excluded) with our Cohort-Survival +
Birth-to-K projections for QAE & John Hay (2023-24 through 2033-34).

Answers two questions:
  1. Absolute accuracy: How did FLO's 2024 forecast track actual 2024-25 to 2026-27?
  2. Relative change (indexed to 2026-27 = 100): Does FLO's projected trajectory
     track our cohort-survival model?

Writes:
  - data/sps_flo_2024_forecasts.csv
  - docs/assets/qae_johnhay_vs_flo_forecasts.png
"""

import csv
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJ_CSV = REPO_ROOT / "data" / "qae_johnhay_projections_2026_2031.csv"
OUT_CSV = REPO_ROOT / "data" / "sps_flo_2024_forecasts.csv"
OUT_PNG = REPO_ROOT / "docs" / "assets" / "qae_johnhay_vs_flo_forecasts.png"

# Exact extracted values from Seattle-PS-2024-25-to-2033-34-enrollment-forecast-document.pdf (April 1, 2024)
# Preschool excluded.
FLO_SCHOOL_MIDDLE = {
    "John Hay": {2023: 269, 2024: 271, 2025: 269, 2026: 269, 2027: 273, 2028: 275, 2033: 285},
    "QAE":      {2023: 201, 2024: 195, 2025: 195, 2026: 192, 2027: 188, 2028: 186, 2033: 188},
}
FLO_DIST_K5 = {
    "low":  {2023: 23283, 2024: 22688, 2025: 22177, 2026: 21940, 2027: 21472, 2028: 21066,
             2029: 20927, 2030: 20843, 2031: 20831, 2032: 20937, 2033: 21114},
    "mid":  {2023: 23283, 2024: 22921, 2025: 22611, 2026: 22593, 2027: 22325, 2028: 22115,
             2029: 22185, 2030: 22227, 2031: 22324, 2032: 22511, 2033: 22781},
    "high": {2023: 23283, 2024: 23248, 2025: 23153, 2026: 23357, 2027: 23287, 2028: 23249,
             2029: 23448, 2030: 23540, 2031: 23691, 2032: 23917, 2033: 24240},
}
ACTUAL_JH = {2022: 272, 2023: 268, 2024: 258, 2025: 233, 2026: 216}
ACTUAL_QAE = {2022: 205, 2023: 203, 2024: 159, 2025: 168, 2026: 186}


def main():
    # Load our cohort-survival projections
    proj = {}
    with open(PROJ_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            proj[int(r["year"])] = r

    # Save merged FLO reference CSV
    all_yrs = sorted(FLO_DIST_K5["mid"].keys())
    rows = []
    for y in all_yrs:
        f_jh = FLO_SCHOOL_MIDDLE["John Hay"].get(y)
        f_qae = FLO_SCHOOL_MIDDLE["QAE"].get(y)
        f_comb = (f_jh + f_qae) if (f_jh is not None and f_qae is not None) else None
        a_jh = ACTUAL_JH.get(y)
        a_qae = ACTUAL_QAE.get(y)
        a_comb = (a_jh + a_qae) if (a_jh is not None and a_qae is not None) else None
        p = proj.get(y, {})
        rows.append({
            "year": y,
            "school_year": f"{y}–{str(y+1)[-2:]}",
            "actual_jh_k5": a_jh,
            "actual_qae_k5": a_qae,
            "actual_comb_k5": a_comb,
            "flo_mid_jh_k5": f_jh,
            "flo_mid_qae_k5": f_qae,
            "flo_mid_comb_k5": f_comb,
            "flo_dist_k5_low": FLO_DIST_K5["low"][y],
            "flo_dist_k5_mid": FLO_DIST_K5["mid"][y],
            "flo_dist_k5_high": FLO_DIST_K5["high"][y],
            "our_sq_recent_comb": int(p["sq_recent_combined"]) if p else None,
            "our_sq_stabilized_comb": int(p["sq_stabilized_combined"]) if p else None,
            "our_merged_rec_10pct": int(p["merged_recent_10pct"]) if p else None,
            "our_merged_stab_10pct": int(p["merged_stabilized_10pct"]) if p else None,
        })
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUT_CSV}")

    # Print comparison summary
    print("\n=== ACTUAL vs. FLO 2024 FORECAST (K-5, ex-PK) ===")
    for y in [2023, 2024, 2025, 2026]:
        fj, fq = FLO_SCHOOL_MIDDLE["John Hay"][y], FLO_SCHOOL_MIDDLE["QAE"][y]
        aj, aq = ACTUAL_JH[y], ACTUAL_QAE[y]
        fc, ac = fj + fq, aj + aq
        print(f"  {y}-{str(y+1)[-2:]}: JH {aj} vs FLO {fj} ({aj-fj:+d}, {100*(aj-fj)/fj:+.1f}%) | "
              f"QAE {aq} vs FLO {fq} ({aq-fq:+d}, {100*(aq-fq)/fq:+.1f}%) | "
              f"Comb {ac} vs FLO {fc} ({ac-fc:+d}, {100*(ac-fc)/fc:+.1f}%)")

    print("\n=== RELATIVE CHANGE FROM 2026-27 (INDEX = 100) ===")
    for y in [2026, 2027, 2028, 2031]:
        f_comb_idx = f"{100*(FLO_SCHOOL_MIDDLE['John Hay'][y]+FLO_SCHOOL_MIDDLE['QAE'][y])/461:.1f}" if y in FLO_SCHOOL_MIDDLE["John Hay"] else "  —"
        fm_idx = 100 * FLO_DIST_K5["mid"][y] / FLO_DIST_K5["mid"][2026]
        fl_idx = 100 * FLO_DIST_K5["low"][y] / FLO_DIST_K5["low"][2026]
        fh_idx = 100 * FLO_DIST_K5["high"][y] / FLO_DIST_K5["high"][2026]
        p = proj[y]
        osr = 100 * int(p["sq_recent_combined"]) / 402
        oss = 100 * int(p["sq_stabilized_combined"]) / 402
        om10 = 100 * int(p["merged_recent_10pct"]) / 402
        oms10 = 100 * int(p["merged_stabilized_10pct"]) / 402
        print(f"  {y}-{str(y+1)[-2:]}: FLO_QAE+JH={f_comb_idx:>5} | FLO_Dist L/M/H={fl_idx:.1f}/{fm_idx:.1f}/{fh_idx:.1f} | "
              f"Ours Rec={osr:.1f} Stab={oss:.1f} MgR10={om10:.1f} MgS10={oms10:.1f}")

    # Plot 2-panel comparison figure
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
    })

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 6.2), dpi=180, facecolor="white")
    fig.subplots_adjust(left=0.065, right=0.96, top=0.80, bottom=0.17, wspace=0.18)

    # ---- Panel A: Absolute Headcount ----
    ax1.set_facecolor("#FAFBFD")
    ax1.grid(True, axis="y", color="#E2E8F0", linewidth=0.8, zorder=0)
    ax1.grid(True, axis="x", color="#E2E8F0", linewidth=0.5, linestyle=":", zorder=0)

    act_y = [2022, 2023, 2024, 2025, 2026]
    act_c = [ACTUAL_JH[y] + ACTUAL_QAE[y] for y in act_y]
    flo_y = [2023, 2024, 2025, 2026, 2027, 2028]
    flo_c = [FLO_SCHOOL_MIDDLE["John Hay"][y] + FLO_SCHOOL_MIDDLE["QAE"][y] for y in flo_y]
    py = [2026, 2027, 2028, 2029, 2030, 2031]
    sq_r = [int(proj[y]["sq_recent_combined"]) for y in py]
    sq_s = [int(proj[y]["sq_stabilized_combined"]) for y in py]
    mg_r10 = [int(proj[y]["merged_recent_10pct"]) for y in py]

    ax1.plot(flo_y, flo_c, color="#7C3AED", linewidth=2.3, linestyle="--", marker="D", markersize=4.2,
             label="Official FLO 2024 Forecast (QAE+JH Mid)", zorder=4)
    # Connect 2028->2033 dotted endpoint
    ax1.plot([2028, 2033], [461, 473], color="#7C3AED", linewidth=1.3, linestyle=":", alpha=0.7, zorder=3)
    ax1.scatter([2033], [473], color="#7C3AED", marker="D", s=34, zorder=4)
    ax1.text(2032.8, 480, "473\n(33–34)", fontsize=6.9, color="#7C3AED", fontweight="bold", ha="center")

    ax1.plot(act_y, act_c, color="#0F172A", linewidth=2.5, marker="o", markersize=4.5,
             label="Actual Combined K–5 (2022–26)", zorder=5)
    ax1.plot(py, sq_s, color="#1D4E89", linewidth=2.1, linestyle="--", marker="s", markersize=3.5,
             label="Our Model: No Merger Stabilized (→408)", zorder=4)
    ax1.plot(py, sq_r, color="#2A9D8F", linewidth=2.1, marker="o", markersize=3.5,
             label="Our Model: No Merger Recent (→363)", zorder=4)
    ax1.plot(py, mg_r10, color="#B78A1F", linewidth=2.0, marker="^", markersize=3.7,
             label="Our Model: Merged 10% Loss, Rec (→353)", zorder=4)

    # Highlight 2026-27 gap (-59 students, -12.8%)
    ax1.annotate("", xy=(2026, 402), xytext=(2026, 461),
                 arrowprops=dict(arrowstyle="<->", color="#DC2626", lw=1.4))
    ax1.text(2025.62, 432, "−59 (−12.8%)\nJH: −53 | QAE: −6", fontsize=6.9,
             color="#DC2626", fontweight="bold", ha="right", va="center",
             bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#FCA5A5", alpha=0.95))

    ax1.axhline(368, color="#DC2626", linestyle=":", linewidth=1.1, alpha=0.8)
    ax1.text(2022.1, 365, "368: splits return", fontsize=6.9, color="#DC2626", va="top")

    ax1.set_xlim(2021.7, 2033.6)
    ax1.set_ylim(315, 510)
    ax1.set_xticks([2022, 2024, 2026, 2028, 2030, 2032])
    ax1.set_xticklabels([f"{y}–{str(y+1)[-2:]}" for y in [2022, 2024, 2026, 2028, 2030, 2032]], fontsize=8.2)
    ax1.set_ylabel("Combined K–5 Enrollment (Students)", fontsize=9.8, fontweight="bold", color="#1E293B")
    ax1.set_title("A. Absolute Levels: Actual vs. FLO 2024 vs. Our Model", fontsize=10.5, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax1.legend(loc="lower left", fontsize=7.1, frameon=True, facecolor="white", edgecolor="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # ---- Panel B: Relative Change (2026-27 = 100) ----
    ax2.set_facecolor("#FAFBFD")
    ax2.grid(True, axis="y", color="#E2E8F0", linewidth=0.8, zorder=0)
    ax2.grid(True, axis="x", color="#E2E8F0", linewidth=0.5, linestyle=":", zorder=0)
    ax2.axhline(100, color="#64748B", linewidth=1.0, linestyle=":", zorder=1)

    dy = [2026, 2027, 2028, 2029, 2030, 2031]
    fl_low_idx = [100 * FLO_DIST_K5["low"][y] / FLO_DIST_K5["low"][2026] for y in dy]
    fl_mid_idx = [100 * FLO_DIST_K5["mid"][y] / FLO_DIST_K5["mid"][2026] for y in dy]
    fl_high_idx = [100 * FLO_DIST_K5["high"][y] / FLO_DIST_K5["high"][2026] for y in dy]

    ax2.fill_between(dy, fl_low_idx, fl_high_idx, color="#94A3B8", alpha=0.18, zorder=1,
                     label="FLO District K–5 Low–High Band")
    ax2.plot(dy, fl_mid_idx, color="#475569", linewidth=2.0, linestyle="--",
             label="FLO District K–5 Middle (→98.8)", zorder=3)
    ax2.plot([2026, 2027, 2028], [100.0, 100.0, 100.0], color="#7C3AED", linewidth=2.5,
             marker="D", markersize=4.5, label="FLO QAE+JH Middle (100.0 → 100.0)", zorder=5)

    sq_s_idx = [100 * v / 402 for v in sq_s]
    sq_r_idx = [100 * v / 402 for v in sq_r]
    mg_s10_idx = [100 * int(proj[y]["merged_stabilized_10pct"]) / 402 for y in py]
    mg_r10_idx = [100 * v / 402 for v in mg_r10]

    ax2.plot(py, sq_s_idx, color="#1D4E89", linewidth=2.2, linestyle="-.", marker="s", markersize=3.8,
             label=f"Our Model: Stabilized Retention (→{sq_s_idx[-1]:.1f})", zorder=4)
    ax2.plot(py, mg_s10_idx, color="#3B82F6", linewidth=1.9, linestyle=":", marker="o", markersize=3.4,
             label=f"Our Model: Merged 10% + Stabilized (→{mg_s10_idx[-1]:.1f})", zorder=4)
    ax2.plot(py, sq_r_idx, color="#2A9D8F", linewidth=2.2, marker="o", markersize=3.8,
             label=f"Our Model: Recent Survival (→{sq_r_idx[-1]:.1f})", zorder=4)
    ax2.plot(py, mg_r10_idx, color="#B78A1F", linewidth=2.1, marker="^", markersize=3.8,
             label=f"Our Model: Merged 10% + Recent (→{mg_r10_idx[-1]:.1f})", zorder=4)

    # End labels
    ax2.text(2031.12, fl_high_idx[-1], f"{fl_high_idx[-1]:.1f}", fontsize=7.0, color="#64748B", va="center")
    ax2.text(2031.12, sq_s_idx[-1] + 0.5, f"{sq_s_idx[-1]:.1f}", fontsize=7.5, fontweight="bold", color="#1D4E89", va="center")
    ax2.text(2031.12, fl_mid_idx[-1] + 0.3, f"{fl_mid_idx[-1]:.1f}", fontsize=7.0, fontweight="bold", color="#475569", va="center")
    ax2.text(2031.12, mg_s10_idx[-1] - 0.8, f"{mg_s10_idx[-1]:.1f}", fontsize=7.5, fontweight="bold", color="#3B82F6", va="center")
    ax2.text(2031.12, fl_low_idx[-1], f"{fl_low_idx[-1]:.1f}", fontsize=7.0, color="#64748B", va="center")
    ax2.text(2031.12, sq_r_idx[-1] + 0.2, f"{sq_r_idx[-1]:.1f}", fontsize=7.5, fontweight="bold", color="#2A9D8F", va="center")
    ax2.text(2031.12, mg_r10_idx[-1] - 0.6, f"{mg_r10_idx[-1]:.1f}", fontsize=7.5, fontweight="bold", color="#B78A1F", va="center")

    ax2.set_xlim(2025.75, 2031.85)
    ax2.set_ylim(75, 106)
    ax2.set_xticks(py)
    ax2.set_xticklabels([f"{y}–{str(y+1)[-2:]}" for y in py], fontsize=8.2)
    ax2.set_ylabel("Index (2026–27 = 100)", fontsize=9.8, fontweight="bold", color="#1E293B")
    ax2.set_title("B. Relative Trajectory (2026–27 = 100): Does It Track?", fontsize=10.5, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax2.legend(loc="lower left", fontsize=6.8, frameon=True, facecolor="white", edgecolor="#CBD5E1", ncol=2)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle(
        "Official SPS / FLO Analytics Forecasts (2024) vs. Actuals & Our Cohort-Survival Model",
        fontsize=13.5, fontweight="bold", color="#0F172A", y=0.935,
    )
    fig.text(
        0.5, 0.878,
        "FLO Analytics excluded 2020–22 COVID survival ratios (flat QAE+JH forecast); actual 2023–26 fell 12.8% below FLO, led by John Hay (−53)",
        fontsize=8.9, color="#475569", ha="center",
    )
    fig.text(
        0.065, 0.022,
        "Sources: Seattle Public Schools 2024–25 to 2033–34 Enrollment Forecasts (FLO Analytics, April 1, 2024; Tables A-1 to A-4, preschool excluded);\n"
        "Actuals from WA OSPI rxjk-6ieq (2022–25 K–5) and SPS Dec 7, 2026 handout (2026–27 K–5 = 402). FLO school-level table provides annual values through 2028–29 plus 2033–34.",
        fontsize=7.3, color="#64748B", va="bottom",
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=180)
    print(f"\nSaved chart to {OUT_PNG}")


if __name__ == "__main__":
    main()
