#!/usr/bin/env python3
"""
Generate a 3-panel Pre-K-stripped historical enrollment chart (1990-91 through 2026-27):
  - John Hay Elementary School (K-5)
  - Queen Anne Elementary (QAE, K-5)
  - Combined (QAE + John Hay, K-5)
  - Seattle Public Schools (SPS) Overall (K-12, Pre-K stripped)

Reads:  Projects/seattle-school-mergers/data/qae_johnhay_sps_k5_enrollment_1990_2026.csv
Writes: Projects/seattle-school-mergers/docs/assets/qae_johnhay_sps_k5_enrollment_1990_2026.png
"""

import csv
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "qae_johnhay_sps_k5_enrollment_1990_2026.csv"
OUT_PNG = BASE_DIR / "docs" / "assets" / "qae_johnhay_sps_k5_enrollment_1990_2026.png"


def load_data():
    rows = []
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            def to_int(k):
                return int(r[k]) if r[k] not in ("", None) else None
            def to_flt(k):
                return float(r[k]) if r[k] not in ("", None) else None
            rows.append({
                "year": int(r["year"]),
                "sy": r["school_year"],
                "jh": to_int("john_hay_k5"),
                "qae": to_int("qae_k5"),
                "comb": to_int("qae_plus_jh_k5"),
                "sps": to_int("sps_k12"),
                "pct": to_flt("qae_jh_pct_of_sps"),
            })
    return rows


def main():
    rows = load_data()
    years = np.array([r["year"] for r in rows])
    jh = np.array([r["jh"] if r["jh"] is not None else np.nan for r in rows], dtype=float)
    qae = np.array([r["qae"] if r["qae"] is not None else np.nan for r in rows], dtype=float)
    comb = np.array([r["comb"] if r["comb"] is not None else np.nan for r in rows], dtype=float)
    sps = np.array([r["sps"] if r["sps"] is not None else np.nan for r in rows], dtype=float)
    pct = np.array([r["pct"] if r["pct"] is not None else np.nan for r in rows], dtype=float)

    # Mask the 2021-22 VOPP virtual-pilot outlier for clean trend lines
    idx_2021 = int(np.where(years == 2021)[0][0])
    qae_clean = qae.copy()
    qae_clean[idx_2021] = np.nan
    comb_clean = comb.copy()
    comb_clean[idx_2021] = np.nan
    pct_clean = pct.copy()
    pct_clean[idx_2021] = np.nan

    # Colors
    C_COMB = "#1D4E89"   # deep navy blue
    C_JH = "#2A9D8F"     # teal
    C_QAE = "#E76F51"    # coral/terracotta
    C_SPS = "#4A5568"    # slate gray
    C_GRID = "#E2E8F0"

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
    })

    fig = plt.figure(figsize=(13.6, 9.3), dpi=180, facecolor="white")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1.0], hspace=0.32, wspace=0.22,
                          left=0.07, right=0.92, top=0.87, bottom=0.10)

    ax1 = fig.add_subplot(gs[0, :])
    ax2 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])

    # ---- PANEL 1: Headcount + SPS overlay ----
    ax1.set_facecolor("#FAFBFD")
    ax1.grid(True, axis="y", color=C_GRID, linewidth=0.8, zorder=0)
    ax1.grid(True, axis="x", color=C_GRID, linewidth=0.5, linestyle=":", zorder=0)

    # Vertical event lines
    ax1.axvline(2010, color="#94A3B8", linestyle="--", linewidth=1.1, zorder=1)
    ax1.text(2010.25, 1020, "QAE opens\n(2010-11)", fontsize=8.0, color="#475569", va="top")
    ax1.axvline(2020, color="#94A3B8", linestyle="--", linewidth=1.1, zorder=1)
    ax1.text(2020.25, 1020, "COVID-19\n(2020-21)", fontsize=8.0, color="#475569", va="top")

    # Dotted bridge through 2021 VOPP outlier
    ax1.plot(years, comb, color=C_COMB, linewidth=1.1, linestyle=":", alpha=0.55, zorder=2)
    ax1.plot(years, qae, color=C_QAE, linewidth=1.1, linestyle=":", alpha=0.55, zorder=2)

    # Clean lines
    l_comb, = ax1.plot(years, comb_clean, color=C_COMB, linewidth=2.6, marker="o", markersize=3.8,
                       label="QAE + John Hay Combined K-5 (left axis)", zorder=4)
    l_jh, = ax1.plot(years, jh, color=C_JH, linewidth=2.0, marker="s", markersize=3.2,
                     label="John Hay Elementary K-5 (left axis)", zorder=3)
    l_qae, = ax1.plot(years, qae_clean, color=C_QAE, linewidth=2.0, marker="^", markersize=3.5,
                      label="Queen Anne Elementary K-5 (left axis)", zorder=3)

    # Hollow outlier markers for 2021-22 VOPP
    ax1.scatter([2021], [qae[idx_2021]], s=55, facecolors="white", edgecolors=C_QAE, linewidths=2.0, zorder=5)
    ax1.scatter([2021], [comb[idx_2021]], s=55, facecolors="white", edgecolors=C_COMB, linewidths=2.0, zorder=5)
    ax1.annotate(
        f"2021-22 VOPP virtual pilot\n(QAE: {int(qae[idx_2021])}*, Comb: {int(comb[idx_2021])}*)",
        xy=(2021, comb[idx_2021]), xytext=(2022.0, 835),
        fontsize=7.6, color="#334155",
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#CBD5E1", alpha=0.95),
        arrowprops=dict(arrowstyle="->", color="#64748B", lw=0.9),
    )

    # Highlight 2026-27 handout points with slightly larger diamond markers
    ax1.scatter([2026], [comb[-1]], s=46, marker="D", color=C_COMB, edgecolors="white", linewidths=0.8, zorder=6)
    ax1.scatter([2026], [jh[-1]], s=38, marker="D", color=C_JH, edgecolors="white", linewidths=0.8, zorder=6)
    ax1.scatter([2026], [qae[-1]], s=38, marker="D", color=C_QAE, edgecolors="white", linewidths=0.8, zorder=6)

    # Peak & latest callouts
    idx_peak = int(np.nanargmax(comb_clean))
    ax1.annotate(
        f"Peak: {int(comb_clean[idx_peak])}\n({rows[idx_peak]['sy']})",
        xy=(years[idx_peak], comb_clean[idx_peak]), xytext=(years[idx_peak], 955),
        fontsize=8.0, fontweight="bold", color=C_COMB, ha="center",
    )
    ax1.annotate(
        f"{int(comb[-1])}\n(2026-27)",
        xy=(2026, comb[-1]), xytext=(2026.55, comb[-1] + 45),
        fontsize=7.8, fontweight="bold", color=C_COMB, ha="left",
    )
    ax1.annotate(
        f"{int(jh[-1])}",
        xy=(2026, jh[-1]), xytext=(2026.55, jh[-1] + 6),
        fontsize=7.6, fontweight="bold", color=C_JH, va="center",
    )
    ax1.annotate(
        f"{int(qae[-1])}",
        xy=(2026, qae[-1]), xytext=(2026.55, qae[-1] - 10),
        fontsize=7.6, fontweight="bold", color=C_QAE, va="center",
    )

    ax1.set_ylabel("School K-5 Headcount (Students)", fontsize=10, fontweight="bold", color="#1E293B")
    ax1.set_ylim(0, 1060)
    ax1.set_xlim(1989.2, 2028.7)
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax1.set_xticks(range(1990, 2027, 5))
    ax1.set_xticklabels([f"{y}-{str(y+1)[-2:]}" for y in range(1990, 2027, 5)], fontsize=8.8)

    # Secondary Y-axis: SPS K-12 total
    ax1r = ax1.twinx()
    l_sps, = ax1r.plot(years[:-1], sps[:-1], color=C_SPS, linewidth=2.2, linestyle="--", alpha=0.88,
                       label="SPS District K-12 Total (right axis)", zorder=2)
    # Dashed extension to approx 2026-27 SPS (~49,500)
    ax1r.plot(years[-2:], sps[-2:], color=C_SPS, linewidth=1.8, linestyle=":", alpha=0.8, zorder=2)
    ax1r.scatter([2026], [sps[-1]], s=34, facecolors="white", edgecolors=C_SPS, linewidths=1.5, zorder=5)

    ax1r.set_ylabel("SPS District K-12 Enrollment (Students)", fontsize=10, fontweight="bold", color=C_SPS)
    ax1r.set_ylim(32000, 62000)
    ax1r.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax1r.tick_params(axis="y", colors=C_SPS)
    ax1r.spines["top"].set_visible(False)
    ax1.spines["top"].set_visible(False)

    idx_sps_peak = int(np.nanargmax(sps))
    ax1r.annotate(
        f"SPS peak:\n{int(sps[idx_sps_peak]):,} ({rows[idx_sps_peak]['sy']})",
        xy=(years[idx_sps_peak], sps[idx_sps_peak]), xytext=(2018.2, 58800),
        fontsize=7.6, color=C_SPS, fontweight="bold", ha="center",
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#E2E8F0", alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=C_SPS, lw=0.8),
    )

    handles = [l_comb, l_jh, l_qae, l_sps]
    labels = [h.get_label() for h in handles]
    ax1.legend(handles, labels, loc="upper left", ncol=2, frameon=True,
               facecolor="white", edgecolor="#CBD5E1", fontsize=8.3)
    ax1.set_title("A. Annual Headcount (Pre-K Excluded): John Hay K-5, QAE K-5, Combined vs. SPS K-12",
                  fontsize=10.8, fontweight="bold", color="#0F172A", loc="left", pad=8)

    # ---- PANEL 2: Indexed Trend (1990-91 = 100) ----
    comb_idx = 100.0 * comb_clean / comb[0]
    sps_idx = 100.0 * sps / sps[0]

    ax2.set_facecolor("#FAFBFD")
    ax2.grid(True, color=C_GRID, linewidth=0.7, zorder=0)
    ax2.axhline(100, color="#64748B", linewidth=1.0, linestyle=":", zorder=1)
    ax2.axvline(2010, color="#94A3B8", linestyle="--", linewidth=0.9, zorder=1)
    ax2.axvline(2020, color="#94A3B8", linestyle="--", linewidth=0.9, zorder=1)

    ax2.plot(years, 100.0 * comb / comb[0], color=C_COMB, linewidth=1.0, linestyle=":", alpha=0.5, zorder=2)
    ax2.plot(years, comb_idx, color=C_COMB, linewidth=2.4, label="QAE + John Hay Combined (K-5)", zorder=4)
    ax2.plot(years[:-1], sps_idx[:-1], color=C_SPS, linewidth=2.1, linestyle="--", label="SPS District Overall (K-12)", zorder=3)
    ax2.plot(years[-2:], sps_idx[-2:], color=C_SPS, linewidth=1.6, linestyle=":", zorder=3)
    ax2.scatter([2021], [100.0 * comb[idx_2021] / comb[0]], s=40, facecolors="white",
                edgecolors=C_COMB, linewidths=1.6, zorder=5)
    ax2.scatter([2026], [comb_idx[-1]], s=34, marker="D", color=C_COMB, edgecolors="white", linewidths=0.7, zorder=6)
    ax2.scatter([2026], [sps_idx[-1]], s=28, facecolors="white", edgecolors=C_SPS, linewidths=1.4, zorder=6)

    ax2.text(2026.5, comb_idx[-1], f"{comb_idx[-1]:.0f}", fontsize=8.2, fontweight="bold",
             color=C_COMB, va="center")
    ax2.text(2026.5, sps_idx[-1], f"{sps_idx[-1]:.0f}", fontsize=8.2, fontweight="bold",
             color=C_SPS, va="center")

    ax2.set_title("B. Indexed Enrollment Growth (1990-91 = 100)",
                  fontsize=10.5, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax2.set_ylabel("Index (1990-91 = 100)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax2.set_ylim(75, 225)
    ax2.set_xlim(1989.2, 2029.0)
    ax2.set_xticks(range(1990, 2027, 5))
    ax2.set_xticklabels([f"{y}" for y in range(1990, 2027, 5)], fontsize=8.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.2)

    # ---- PANEL 3: Combined Share of SPS Total ----
    ax3.set_facecolor("#FAFBFD")
    ax3.grid(True, color=C_GRID, linewidth=0.7, zorder=0)
    ax3.axvline(2010, color="#94A3B8", linestyle="--", linewidth=0.9, zorder=1)
    ax3.axvline(2020, color="#94A3B8", linestyle="--", linewidth=0.9, zorder=1)

    ax3.plot(years, pct, color=C_COMB, linewidth=1.0, linestyle=":", alpha=0.5, zorder=2)
    ax3.plot(years, pct_clean, color=C_COMB, linewidth=2.4, zorder=4)
    ax3.fill_between(years, 0, np.where(np.isnan(pct_clean), np.nan, pct_clean),
                     color=C_COMB, alpha=0.10, zorder=1)
    ax3.scatter([2021], [pct[idx_2021]], s=40, facecolors="white",
                edgecolors=C_COMB, linewidths=1.6, zorder=5)
    ax3.scatter([2026], [pct[-1]], s=34, marker="D", color=C_COMB, edgecolors="white", linewidths=0.7, zorder=6)

    idx_pct_peak = int(np.nanargmax(pct_clean))
    ax3.annotate(
        f"Peak: {pct_clean[idx_pct_peak]:.2f}%\n({rows[idx_pct_peak]['sy']})",
        xy=(years[idx_pct_peak], pct_clean[idx_pct_peak]), xytext=(years[idx_pct_peak] - 2.0, 1.90),
        fontsize=7.9, fontweight="bold", color=C_COMB, ha="center",
    )
    ax3.annotate(
        f"{pct[-1]:.2f}%\n(2026-27)",
        xy=(2026, pct[-1]), xytext=(2023.7, 0.58),
        fontsize=7.9, fontweight="bold", color=C_COMB, ha="center",
        arrowprops=dict(arrowstyle="->", color=C_COMB, lw=0.8),
    )

    ax3.set_title("C. QAE + John Hay (K-5) Share of SPS K-12 (%)",
                  fontsize=10.5, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax3.set_ylabel("Share of SPS K-12 (%)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax3.set_ylim(0.5, 2.12)
    ax3.set_xlim(1989.2, 2027.8)
    ax3.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.2f%%"))
    ax3.set_xticks(range(1990, 2027, 5))
    ax3.set_xticklabels([f"{y}" for y in range(1990, 2027, 5)], fontsize=8.5)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    # Super title & footer note
    fig.suptitle(
        "QAE & John Hay (K-5) vs. Seattle Public Schools (K-12), Pre-K Excluded (1990-91 to 2026-27)",
        fontsize=13.8, fontweight="bold", color="#0F172A", y=0.955,
    )
    fig.text(
        0.5, 0.916,
        "Pre-K stripped across all years  |  2026-27 diamonds = SPS Dec 7, 2026 merger handout (Shuldiner)  |  2021-22 spike = VOPP virtual pilot",
        fontsize=9.1, color="#475569", ha="center",
    )
    fig.text(
        0.07, 0.015,
        "Sources: NCES CCD via Urban Institute API ex-PK (1990-91 to 2013-14); WA OSPI Report Card rxjk-6ieq ex-PK (2014-15 to 2025-26 Final);\n"
        "SPS Dec 7, 2026 merger handout for 2026-27 K-5 (John Hay: 216, QAE: 186, Combined: 402; SPS ~49,500 approx. district context, hollow marker).\n"
        "*2021-22 hollow markers include SPS Virtual Option Pilot Program (VOPP) remote-learning students assigned to QAE.",
        fontsize=7.4, color="#64748B", va="bottom",
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=180)
    print(f"Saved chart to {OUT_PNG}")


if __name__ == "__main__":
    main()
