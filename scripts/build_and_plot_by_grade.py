#!/usr/bin/env python3
"""
Fetch OSPI Report Card grade-by-grade K-5 enrollment (2014-15 to 2025-26) for
John Hay Elementary and Queen Anne Elementary, combining 'Kindergarten' +
'Half-day Kindergarten' so 2014-15 and 2015-16 match All Grades exactly.

Writes:
  - Projects/seattle-school-mergers/data/qae_johnhay_by_grade_2014_2025.csv
  - Projects/seattle-school-mergers/docs/assets/qae_johnhay_by_grade_2014_2025.png
"""

import csv
import pathlib
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
OUT_CSV = BASE_DIR / "data" / "qae_johnhay_by_grade_2014_2025.csv"
OUT_PNG = BASE_DIR / "docs" / "assets" / "qae_johnhay_by_grade_2014_2025.png"

GRADES = ["K", "1", "2", "3", "4", "5"]
GRADE_MAP = {
    "Kindergarten": "K",
    "Half-day Kindergarten": "K",
    "1st Grade": "1",
    "2nd Grade": "2",
    "3rd Grade": "3",
    "4th Grade": "4",
    "5th Grade": "5",
}


def fetch_grade_data():
    url = "https://data.wa.gov/resource/rxjk-6ieq.json"
    r = requests.get(
        url,
        params={
            "$where": (
                "districtname = 'Seattle School District No. 1' "
                "AND schoolname in ('John Hay Elementary School', 'Queen Anne Elementary') "
                "AND gradelevel in ('Kindergarten', 'Half-day Kindergarten', '1st Grade', "
                "'2nd Grade', '3rd Grade', '4th Grade', '5th Grade')"
            ),
            "$limit": 500,
        },
        timeout=25,
    )
    r.raise_for_status()
    rows = r.json()

    data = {}  # (school_short, sy) -> {K..5}
    for row in rows:
        sn = "John Hay" if row["schoolname"] == "John Hay Elementary School" else "QAE"
        sy = row["schoolyear"]
        g = GRADE_MAP.get(row["gradelevel"])
        if g is None:
            continue
        val = int(row["all_students"]) if row.get("all_students") not in (None, "") else 0
        key = (sn, sy)
        data.setdefault(key, {k: 0 for k in GRADES})
        data[key][g] += val
    return data


def main():
    data = fetch_grade_data()
    school_years = sorted({sy for (_, sy) in data})

    # Write CSV
    csv_rows = []
    for sn in ["John Hay", "QAE"]:
        for sy in school_years:
            d = data[(sn, sy)]
            total = sum(d[g] for g in GRADES)
            csv_rows.append({
                "school": sn,
                "school_year": sy,
                "year": int(sy.split("-")[0]),
                "K": d["K"],
                "G1": d["1"],
                "G2": d["2"],
                "G3": d["3"],
                "G4": d["4"],
                "G5": d["5"],
                "total_k5": total,
            })

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)
    print(f"Wrote {len(csv_rows)} rows to {OUT_CSV}")

    # Plot side-by-side 2-panel chart
    years = np.array([int(sy.split("-")[0]) for sy in school_years])
    idx_2021 = int(np.where(years == 2021)[0][0])

    # Clean sequential palette from dark navy -> teal -> coral
    COLORS = {
        "K": "#1D3557",
        "1": "#2A6F97",
        "2": "#2A9D8F",
        "3": "#E9C46A",
        "4": "#F4A261",
        "5": "#E76F51",
    }
    LABELS = {
        "K": "Kindergarten",
        "1": "1st Grade",
        "2": "2nd Grade",
        "3": "3rd Grade",
        "4": "4th Grade",
        "5": "5th Grade",
    }

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
    })

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 6.2), dpi=180, sharey=True, facecolor="white")
    fig.subplots_adjust(left=0.06, right=0.97, top=0.80, bottom=0.17, wspace=0.08)

    for ax, sn, mask_vopp, title in [
        (ax1, "John Hay", False, "A. John Hay Elementary — Enrollment by Grade (K–5)"),
        (ax2, "QAE", True, "B. Queen Anne Elementary — Enrollment by Grade (K–5)"),
    ]:
        ax.set_facecolor("#FAFBFD")
        ax.grid(True, axis="y", color="#E2E8F0", linewidth=0.8, zorder=0)
        ax.grid(True, axis="x", color="#E2E8F0", linewidth=0.5, linestyle=":", zorder=0)
        ax.axvline(2020, color="#94A3B8", linestyle="--", linewidth=1.0, zorder=1)
        ax.text(2020.15, 114, "COVID-19", fontsize=7.6, color="#64748B", va="top")

        for g in GRADES:
            vals = np.array([data[(sn, sy)][g] for sy in school_years], dtype=float)
            if mask_vopp:
                vals_clean = vals.copy()
                vals_clean[idx_2021] = np.nan
                ax.plot(years, vals, color=COLORS[g], linewidth=0.9, linestyle=":", alpha=0.45, zorder=2)
                ax.plot(years, vals_clean, color=COLORS[g], linewidth=2.1, marker="o", markersize=3.4,
                        label=LABELS[g], zorder=3)
                ax.scatter([2021], [vals[idx_2021]], s=28, facecolors="white",
                           edgecolors=COLORS[g], linewidths=1.3, zorder=4)
            else:
                ax.plot(years, vals, color=COLORS[g], linewidth=2.1, marker="o", markersize=3.4,
                        label=LABELS[g], zorder=3)

        # Horizontal reference for ~1 classroom (22-24 students)
        ax.axhline(24, color="#64748B", linestyle="-.", linewidth=0.9, alpha=0.65, zorder=1)
        ax.text(2014.1, 25.5, "~1 classroom (24)", fontsize=7.2, color="#64748B", style="italic")

        # Annotate 2025-26 latest range
        latest = [data[(sn, school_years[-1])][g] for g in GRADES]
        ax.annotate(
            f"2025–26 range:\n{min(latest)}–{max(latest)} / grade",
            xy=(2025, np.mean(latest)), xytext=(2022.4, 102 if not mask_vopp else 102),
            fontsize=7.6, color="#1E293B", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#CBD5E1", alpha=0.95),
        )

        if mask_vopp:
            ax.annotate(
                "2021–22 VOPP\nvirtual pilot*",
                xy=(2021, 94), xytext=(2019.0, 102),
                fontsize=7.3, color="#475569", ha="center",
                arrowprops=dict(arrowstyle="->", color="#64748B", lw=0.8),
            )

        ax.set_title(title, fontsize=11.0, fontweight="bold", color="#0F172A", loc="left", pad=8)
        ax.set_xlim(2013.6, 2025.5)
        ax.set_ylim(0, 118)
        ax.set_xticks(range(2014, 2026, 2))
        ax.set_xticklabels([f"{y}-{str(y+1)[-2:]}" for y in range(2014, 2026, 2)], fontsize=8.4)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    ax1.set_ylabel("Students per Grade", fontsize=10, fontweight="bold", color="#1E293B")
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))

    # Shared legend centered beneath plots
    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=6, frameon=True,
               facecolor="white", edgecolor="#CBD5E1", fontsize=8.8, bbox_to_anchor=(0.515, 0.065))

    fig.suptitle(
        "John Hay & Queen Anne Elementary: Student Headcount by Grade (K–5), 2014–15 to 2025–26",
        fontsize=13.5, fontweight="bold", color="#0F172A", y=0.93,
    )
    fig.text(
        0.5, 0.875,
        "OSPI Report Card Enrollment (Final)  |  Pre-K excluded  |  2014–15 & 2015–16 combine full-day and half-day Kindergarten",
        fontsize=9.0, color="#475569", ha="center",
    )
    fig.text(
        0.06, 0.014,
        "Source: WA OSPI Report Card Enrollment rxjk-6ieq (2014-15 through 2025-26 Final). *2021-22 QAE hollow markers reflect SPS Virtual Option Pilot Program (VOPP) remote-learning students.",
        fontsize=7.4, color="#64748B", va="bottom",
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=180)
    print(f"Saved chart to {OUT_PNG}")


if __name__ == "__main__":
    main()
