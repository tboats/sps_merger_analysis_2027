#!/usr/bin/env python3
"""
Generate a 4-panel Classroom Structure graphic (2014-15 to 2025-26 OSPI data
+ 2026-27 actual SPS Dec 7 handout anchor):
  - Top Row (Heatmaps): Exact K-5 headcount per grade x year, colored by
    WSS-implied classroom regime (Multi-Class / Split-Trigger / Singleton).
  - Bottom Row (Timelines): WSS-implied count of Singleton Grades &
    Split-Trigger Grades per year, plus ACTUAL Dec 7, 2026 handout counts
    (John Hay: 0 singletons, 5 split classrooms; QAE: 4 singletons, 2 splits).

Note: OSPI does not publish actual historical split-classroom counts; the
historical regimes are rule-implied from K-5 headcounts using SPS's WSS
thresholds (operational-model.py: singleton <=26 K-3 / <=29 4-5).

Reads:  data/qae_johnhay_by_grade_2014_2025.csv
Writes: docs/assets/qae_johnhay_classroom_regimes_2014_2026.png
"""

import csv
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import ListedColormap

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = REPO_ROOT / "data" / "qae_johnhay_by_grade_2014_2025.csv"
OUT_PNG = REPO_ROOT / "docs" / "assets" / "qae_johnhay_classroom_regimes_2014_2026.png"

GRADE_COLS = ["K", "G1", "G2", "G3", "G4", "G5"]
GRADE_LABELS = ["K", "1st", "2nd", "3rd", "4th", "5th"]

# Regime codes:
#   0 = Healthy Multi-Class (2+ full classes, low split pressure)
#   1 = Split-Trigger / Fractional Band (awkward ~1.1-1.7x or ~2.1-2.5x class size)
#   2 = Singleton Grade (<= 1 classroom)
#   3 = VOPP Virtual-Pilot Outlier (QAE 2021-22)
def classify_regime(grade_col: str, n: int, is_vopp: bool = False) -> int:
    if is_vopp:
        return 3
    is_k3 = grade_col in ("K", "G1", "G2", "G3")
    if is_k3:
        if n <= 26:
            return 2  # Singleton
        if (27 <= n <= 40) or (51 <= n <= 62):
            return 1  # Split-trigger fractional band
        return 0      # Healthy multi-class (41-50 or >=63)
    else:
        if n <= 29:
            return 2  # Singleton
        if (30 <= n <= 46) or (57 <= n <= 70):
            return 1  # Split-trigger fractional band
        return 0      # Healthy multi-class (47-56 or >=71)


def load_data():
    out = {"John Hay": {}, "QAE": {}}
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sn = r["school"]
            sy = r["school_year"]
            out[sn][sy] = {g: int(r[g]) for g in GRADE_COLS}
    return out


def main():
    data = load_data()
    school_years = sorted(data["John Hay"].keys())
    sy_short = [f"{sy[2:4]}–{sy[5:7]}" for sy in school_years]
    n_yrs = len(school_years)
    n_gr = len(GRADE_COLS)

    # Colors: soft, colorblind-friendly, high-contrast for text readability
    C_MULTI = "#2A9D8F"      # teal/green (healthy multi-class)
    C_SPLIT = "#F4C95D"      # warm amber (split-trigger band)
    C_SINGLE = "#E76F51"     # coral/red (singleton <=1 class)
    C_VOPP = "#CBD5E1"       # neutral gray (VOPP outlier)
    cmap = ListedColormap([C_MULTI, C_SPLIT, C_SINGLE, C_VOPP])

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
    })

    fig = plt.figure(figsize=(14.0, 8.8), dpi=180, facecolor="white")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], hspace=0.36, wspace=0.14,
                          left=0.06, right=0.97, top=0.815, bottom=0.145)

    ax_hm_jh = fig.add_subplot(gs[0, 0])
    ax_hm_qae = fig.add_subplot(gs[0, 1])
    ax_ts_jh = fig.add_subplot(gs[1, 0])
    ax_ts_qae = fig.add_subplot(gs[1, 1], sharey=ax_ts_jh)

    actual_handout = {
        "John Hay": {"singletons": 0, "splits": 5},
        "QAE": {"singletons": 4, "splits": 2},
    }

    for ax_hm, ax_ts, sn, is_qae, title_top, title_bot in [
        (
            ax_hm_jh, ax_ts_jh, "John Hay", False,
            "A. John Hay Elementary — Grade Size & WSS Classroom Regime",
            "C. John Hay — WSS-Implied Regimes vs. Actual 2026–27 Handout",
        ),
        (
            ax_hm_qae, ax_ts_qae, "QAE", True,
            "B. Queen Anne Elementary — Grade Size & WSS Classroom Regime",
            "D. QAE — WSS-Implied Regimes vs. Actual 2026–27 Handout",
        ),
    ]:
        counts = np.zeros((n_gr, n_yrs), dtype=int)
        regimes = np.zeros((n_gr, n_yrs), dtype=int)
        sing_by_yr = []
        split_by_yr = []

        for j, sy in enumerate(school_years):
            is_vopp = is_qae and (sy == "2021-22")
            n_sing = 0
            n_split = 0
            for i, g in enumerate(GRADE_COLS):
                val = data[sn][sy][g]
                reg = classify_regime(g, val, is_vopp=is_vopp)
                counts[i, j] = val
                regimes[i, j] = reg
                if reg == 2:
                    n_sing += 1
                elif reg == 1:
                    n_split += 1
            sing_by_yr.append(np.nan if is_vopp else n_sing)
            split_by_yr.append(np.nan if is_vopp else n_split)

        # ---- Heatmap ----
        ax_hm.imshow(regimes, cmap=cmap, vmin=0, vmax=3, aspect="auto", interpolation="nearest")

        # Subtle white gridlines between cells
        ax_hm.set_xticks(np.arange(-0.5, n_yrs, 1), minor=True)
        ax_hm.set_yticks(np.arange(-0.5, n_gr, 1), minor=True)
        ax_hm.grid(which="minor", color="white", linestyle="-", linewidth=1.8)
        ax_hm.tick_params(which="minor", bottom=False, left=False)

        # Cell text + hatch for VOPP column
        for i in range(n_gr):
            for j in range(n_yrs):
                reg = regimes[i, j]
                val = counts[i, j]
                if reg == 3:
                    rect = mpatches.Rectangle((j - 0.5, i - 0.5), 1, 1,
                                              fill=False, hatch="///", edgecolor="#64748B", linewidth=0.5)
                    ax_hm.add_patch(rect)
                    ax_hm.text(j, i, f"{val}*", ha="center", va="center",
                               fontsize=7.6, fontweight="bold", color="#334155")
                else:
                    txt_color = "white" if reg in (0, 2) else "#1E293B"
                    ax_hm.text(j, i, f"{val}", ha="center", va="center",
                               fontsize=8.2, fontweight="bold", color=txt_color)

        ax_hm.set_xticks(range(n_yrs))
        ax_hm.set_xticklabels(sy_short, fontsize=8.0, rotation=35, ha="right")
        ax_hm.set_yticks(range(n_gr))
        ax_hm.set_yticklabels(GRADE_LABELS, fontsize=9.0, fontweight="bold")
        ax_hm.set_title(title_top, fontsize=10.6, fontweight="bold", color="#0F172A", loc="left", pad=8)

        # ---- Timeline bars + 2026-27 actual handout ----
        ax_ts.set_facecolor("#FAFBFD")
        ax_ts.grid(True, axis="y", color="#E2E8F0", linewidth=0.8, zorder=0)

        x = np.arange(n_yrs)
        w = 0.36
        sing_arr = np.array(sing_by_yr, dtype=float)
        split_arr = np.array(split_by_yr, dtype=float)

        ax_ts.bar(x - w / 2, np.nan_to_num(split_arr, nan=0.0), width=w,
                  color=C_SPLIT, edgecolor="#B78A1F", linewidth=0.6,
                  label="WSS-implied split-trigger grades (2014–25)", zorder=3)
        ax_ts.bar(x + w / 2, np.nan_to_num(sing_arr, nan=0.0), width=w,
                  color=C_SINGLE, edgecolor="#B64930", linewidth=0.6,
                  label="WSS-implied singleton grades (2014–25)", zorder=3)

        # Mark VOPP blank column for QAE 2021-22
        if is_qae:
            idx_vopp = school_years.index("2021-22")
            ax_ts.text(idx_vopp, 0.35, "VOPP\n*", ha="center", va="bottom",
                       fontsize=6.8, color="#64748B", fontweight="bold")

        # Shaded 2026-27 ACTUAL handout column
        x_act = n_yrs + 0.25
        ax_ts.axvspan(n_yrs - 0.35, x_act + 0.65, color="#E2E8F0", alpha=0.45, zorder=1)
        ax_ts.axvline(n_yrs - 0.35, color="#64748B", linestyle="--", linewidth=1.0, zorder=2)

        act_sp = actual_handout[sn]["splits"]
        act_sg = actual_handout[sn]["singletons"]
        ax_ts.bar([x_act - w / 2], [act_sp], width=w, color="#D99B16",
                  edgecolor="#1E293B", linewidth=1.1, hatch="//", zorder=4,
                  label="Actual split classrooms (Dec 2026 handout)")
        ax_ts.bar([x_act + w / 2], [act_sg], width=w, color="#C8462A",
                  edgecolor="#1E293B", linewidth=1.1, hatch="//", zorder=4,
                  label="Actual singleton grades (Dec 2026 handout)")

        # Value labels on actual handout bars
        ax_ts.text(x_act - w / 2, act_sp + 0.14, f"{act_sp}", ha="center", va="bottom",
                   fontsize=8.2, fontweight="bold", color="#7C5604")
        ax_ts.text(x_act + w / 2, act_sg + 0.14, f"{act_sg}", ha="center", va="bottom",
                   fontsize=8.2, fontweight="bold", color="#8B2E1A")
        ax_ts.text(x_act, 6.28, "ACTUAL\n26–27", ha="center", va="top",
                   fontsize=6.8, fontweight="bold", color="#334155")

        all_ticks = list(x) + [x_act]
        all_labels = sy_short + ["26–27\nHandout"]
        ax_ts.set_xticks(all_ticks)
        ax_ts.set_xticklabels(all_labels, fontsize=7.6, rotation=35, ha="right")
        ax_ts.set_ylim(0, 6.5)
        ax_ts.set_yticks(range(0, 7))
        ax_ts.set_xlim(-0.6, x_act + 0.72)
        ax_ts.set_title(title_bot, fontsize=10.3, fontweight="bold", color="#0F172A", loc="left", pad=8)
        ax_ts.spines["top"].set_visible(False)
        ax_ts.spines["right"].set_visible(False)

    ax_ts_jh.set_ylabel("Count (Grades or Split Classes)", fontsize=9.5, fontweight="bold", color="#1E293B")

    # Shared top legend for heatmap regimes
    hm_patches = [
        mpatches.Patch(facecolor=C_MULTI, edgecolor="#1F7A6F", label="Healthy Multi-Class (K–3: 41–50 or 63+;  4–5: 47–56 or 71+)"),
        mpatches.Patch(facecolor=C_SPLIT, edgecolor="#B78A1F", label="Split-Trigger Band (K–3: 27–40 or 51–62;  4–5: 30–46 or 57–70)"),
        mpatches.Patch(facecolor=C_SINGLE, edgecolor="#B64930", label="Singleton Grade ≤1 Class (K–3: ≤26;  4–5: ≤29)"),
        mpatches.Patch(facecolor=C_VOPP, hatch="///", edgecolor="#64748B", label="*2021–22 QAE VOPP Virtual Pilot"),
    ]
    fig.legend(handles=hm_patches, loc="upper center", ncol=2, frameon=True,
               facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.0, bbox_to_anchor=(0.515, 0.922))

    # Bottom shared legend for bar chart
    h_ts, l_ts = ax_ts_jh.get_legend_handles_labels()
    fig.legend(h_ts, l_ts, loc="lower center", ncol=2, frameon=True,
               facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.0, bbox_to_anchor=(0.515, 0.014))

    fig.suptitle(
        "Evolution of Classroom Structure: Multi-Class, Split-Trigger & Singleton Grades (2014–15 to 2026–27)",
        fontsize=13.5, fontweight="bold", color="#0F172A", y=0.968,
    )
    fig.text(
        0.06, 0.014,
        "Sources: WA OSPI rxjk-6ieq (2014–15 to 2025–26 K–5 headcounts);\n"
        "SPS Dec 7, 2026 handout (actual 2026–27 splits & singletons).\n"
        "OSPI does not publish historical split-class rosters.",
        fontsize=6.9, color="#64748B", va="bottom",
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=180)
    print(f"Saved chart to {OUT_PNG}")


if __name__ == "__main__":
    main()
