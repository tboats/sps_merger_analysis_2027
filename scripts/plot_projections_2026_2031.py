#!/usr/bin/env python3
"""
Generate a 2-panel 5-year K-5 enrollment projection chart (2026-27 to 2031-32)
comparing No Merger (Status Quo) vs. With Merger (effective 2027-28).

Anchored to actual 2026-27 SPS Dec 7 handout K-5 totals (JH: 216, QAE: 186, Combined: 402)
and calibrated WSS split-classroom return threshold (368 K-5, ~8.5% attrition)
from data/model-outputs.json.

Writes:
  - data/qae_johnhay_projections_2026_2031.csv
  - docs/assets/qae_johnhay_projections_2026_2031.png
"""

import csv
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_CSV = REPO_ROOT / "data" / "qae_johnhay_projections_2026_2031.csv"
OUT_PNG = REPO_ROOT / "docs" / "assets" / "qae_johnhay_projections_2026_2031.png"

YEARS = [2026, 2027, 2028, 2029, 2030, 2031]
SY_LABELS = [f"{y}–{str(y+1)[-2:]}" for y in YEARS]

BASE_JH = 216
BASE_QAE = 186
BASE_COMB = BASE_JH + BASE_QAE  # 402
SPLIT_THRESHOLD = 368           # WSS threshold (~8.5% attrition) where splits return


def main():
    # Historical tail (2022-23 to 2026-27) for visual context
    hist_years = [2022, 2023, 2024, 2025, 2026]
    hist_comb = [477, 471, 417, 401, 402]

    # Status Quo (No Merger): combined K-5 annual growth rates from 2026-27
    sq_flat = [round(BASE_COMB * ((1.00) ** t)) for t in range(len(YEARS))]
    sq_drift = [round(BASE_COMB * ((0.98) ** t)) for t in range(len(YEARS))]
    sq_rebound = [round(BASE_COMB * ((1.02) ** t)) for t in range(len(YEARS))]

    # With Merger (effective 2027-28): one-time transition attrition applied in 2027-28, then flat
    mg_0 = [BASE_COMB] + [round(BASE_COMB * 1.00)] * (len(YEARS) - 1)
    mg_10 = [BASE_COMB] + [round(BASE_COMB * 0.90)] * (len(YEARS) - 1)
    mg_20 = [BASE_COMB] + [round(BASE_COMB * 0.80)] * (len(YEARS) - 1)

    # Save CSV
    csv_rows = []
    for i, y in enumerate(YEARS):
        csv_rows.append({
            "year": y,
            "school_year": SY_LABELS[i],
            "status_quo_rebound_2pct": sq_rebound[i],
            "status_quo_flat_0pct": sq_flat[i],
            "status_quo_drift_neg2pct": sq_drift[i],
            "status_quo_jh_flat": BASE_JH,
            "status_quo_qae_flat": BASE_QAE,
            "status_quo_jh_drift_neg2pct": round(BASE_JH * (0.98 ** i)),
            "status_quo_qae_drift_neg2pct": round(BASE_QAE * (0.98 ** i)),
            "merged_0pct_attrition": mg_0[i],
            "merged_10pct_attrition": mg_10[i],
            "merged_20pct_attrition": mg_20[i],
            "wss_split_return_threshold": SPLIT_THRESHOLD,
        })
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)
    print(f"Wrote {len(csv_rows)} rows to {OUT_CSV}")

    # Plot
    C_HIST = "#1E293B"
    C_SQ = "#2A9D8F"       # teal for status quo
    C_MG0 = "#1D4E89"      # navy for 0% attrition merged
    C_MG10 = "#E9C46A"     # amber for 10% attrition merged
    C_MG10_LINE = "#B78A1F"
    C_MG20 = "#E76F51"     # coral for 20% attrition merged
    C_THRESH = "#DC2626"   # red threshold line

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
    })

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.9), dpi=180, sharey=True, facecolor="white")
    fig.subplots_adjust(left=0.065, right=0.96, top=0.80, bottom=0.16, wspace=0.10)

    for ax in (ax1, ax2):
        ax.set_facecolor("#FAFBFD")
        ax.grid(True, axis="y", color="#E2E8F0", linewidth=0.8, zorder=0)
        ax.grid(True, axis="x", color="#E2E8F0", linewidth=0.5, linestyle=":", zorder=0)
        ax.plot(hist_years, hist_comb, color=C_HIST, linewidth=2.3, marker="o", markersize=4.2,
                label="Actual Combined K–5 (2022–26)", zorder=4)
        ax.axvline(2026, color="#94A3B8", linestyle="--", linewidth=1.0, zorder=1)
        ax.text(2026.08, 492, "Projected →", fontsize=7.6, color="#64748B", va="top")

    # ---- Panel A: Without Merger (Status Quo) ----
    ax1.fill_between(YEARS, sq_drift, sq_rebound, color=C_SQ, alpha=0.14, zorder=1,
                     label="Status Quo band (-2% to +2%/yr)")
    ax1.plot(YEARS, sq_rebound, color=C_SQ, linewidth=1.7, linestyle="--", marker="^", markersize=3.5,
             label="Rebound (+2%/yr → 444)", zorder=3)
    ax1.plot(YEARS, sq_flat, color=C_SQ, linewidth=2.4, marker="s", markersize=3.8,
             label="Flat (0%/yr → 402)", zorder=4)
    ax1.plot(YEARS, sq_drift, color="#1F7A6F", linewidth=1.7, linestyle=":", marker="v", markersize=3.5,
             label="Modest drift (-2%/yr → 363)", zorder=3)

    ax1.text(2031.18, sq_rebound[-1], f"{sq_rebound[-1]}", fontsize=8.0, fontweight="bold", color=C_SQ, va="center")
    ax1.text(2031.18, sq_flat[-1], f"{sq_flat[-1]}", fontsize=8.0, fontweight="bold", color=C_SQ, va="center")
    ax1.text(2031.18, sq_drift[-1], f"{sq_drift[-1]}", fontsize=8.0, fontweight="bold", color="#1F7A6F", va="center")

    ax1.annotate("Splits persist at\nboth separate sites\n(JH: 5, QAE: 2)*",
                 xy=(2029, 345), xytext=(2028.9, 316), ha="center",
                 fontsize=7.6, color="#334155",
                 bbox=dict(boxstyle="round,pad=0.28", fc="white", ec="#CBD5E1", alpha=0.95))

    ax1.set_title("A. Without Merger (Status Quo: Combined K–5)", fontsize=10.8, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax1.set_ylabel("Combined K–5 Enrollment (Students)", fontsize=10, fontweight="bold", color="#1E293B")
    ax1.legend(loc="lower left", fontsize=7.6, frameon=True, facecolor="white", edgecolor="#CBD5E1")

    # ---- Panel B: With Merger (effective 2027-28) ----
    ax2.axhline(SPLIT_THRESHOLD, color=C_THRESH, linestyle="--", linewidth=1.3, zorder=2,
                label="WSS split-return threshold (~368 K–5)")
    ax2.fill_between(YEARS, mg_20, mg_0, color=C_MG20, alpha=0.09, zorder=1)
    ax2.plot(YEARS, mg_0, color=C_MG0, linewidth=2.4, marker="o", markersize=3.8,
             label="0% attrition (→ 402; 0 splits)", zorder=4)
    ax2.plot(YEARS, mg_10, color=C_MG10_LINE, linewidth=2.3, marker="s", markersize=3.8,
             label="10% attrition (→ 362; splits return)", zorder=4)
    ax2.plot(YEARS, mg_20, color=C_MG20, linewidth=2.3, marker="^", markersize=4.0,
             label="20% attrition (→ 322; 2+ splits)", zorder=4)

    ax2.text(2031.18, mg_0[-1], f"{mg_0[-1]}", fontsize=8.0, fontweight="bold", color=C_MG0, va="center")
    ax2.text(2031.18, mg_10[-1], f"{mg_10[-1]}", fontsize=8.0, fontweight="bold", color=C_MG10_LINE, va="center")
    ax2.text(2031.18, mg_20[-1], f"{mg_20[-1]}", fontsize=8.0, fontweight="bold", color=C_MG20, va="center")

    ax2.text(2022.15, SPLIT_THRESHOLD - 4, "368 K–5: splits likely return",
             fontsize=7.3, fontweight="bold", color=C_THRESH, va="top")

    ax2.set_title("B. With Merger (Effective 2027–28: Attrition Scenarios)", fontsize=10.8, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax2.legend(loc="lower left", fontsize=7.6, frameon=True, facecolor="white", edgecolor="#CBD5E1")

    for ax in (ax1, ax2):
        ax.set_xlim(2021.7, 2031.85)
        ax.set_ylim(285, 500)
        ax.set_xticks(range(2022, 2032, 2))
        ax.set_xticklabels([f"{y}–{str(y+1)[-2:]}" for y in range(2022, 2032, 2)], fontsize=8.4)
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.suptitle(
        "Five-Year Combined K–5 Enrollment Projections: Without vs. With Merger (2026–27 to 2031–32)",
        fontsize=13.4, fontweight="bold", color="#0F172A", y=0.93,
    )
    fig.text(
        0.5, 0.875,
        "Illustrative scenarios anchored to 2026–27 K–5 baseline (402 combined)  |  Historical 2022–26 shown for context",
        fontsize=9.0, color="#475569", ha="center",
    )
    fig.text(
        0.065, 0.022,
        "Note: 0%, 10%, and 20% reflect illustrative one-time merger transition attrition (20% = upper bound from prior SPS closures); "
        "post-transition growth held flat (0%/yr) for direct comparison.\n"
        "*WSS split-return threshold (~368 K–5, ~8.5% attrition) is modeled in operational-model.py / model-outputs.json. "
        "Separate schools in Panel A remain split-heavy even in the +2%/yr rebound case.",
        fontsize=7.3, color="#64748B", va="bottom",
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=180)
    print(f"Saved chart to {OUT_PNG}")


if __name__ == "__main__":
    main()
