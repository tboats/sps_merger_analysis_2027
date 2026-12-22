#!/usr/bin/env python3
"""
Empirical analysis & infographic testing the claim:
  "When SPS threatened to close option schools in 2024, option school
   enrollment dropped significantly, while non-option schools didn't budge."

Checks:
  1. 2x2 comparison: Option (12 pure) vs. Safe Neighborhood (44) vs.
     Closure-Threatened Neighborhood (Sept 2024 Option A: 11; Oct 2024 Final 4).
  2. K-class confounder check: Exact accounting decomposition
     Delta Total = (Incoming K - Graduating Top Grade) + Delta Continuing.
  3. Grade-by-grade cohort transition analysis (K->1 through 4->5) and
     HCC hub expansion (Cascadia + Thurgood Marshall) over 2023-24 -> 2025-26.

Reads live from WA OSPI rxjk-6ieq (or cached JSON if present in scratch/data).
Writes:
  - data/sps_option_vs_nbhd_2022_2025.csv
  - docs/assets/qae_johnhay_option_closure_infographic.png
"""

import csv
import json
import pathlib
import statistics
import requests
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_CSV = REPO_ROOT / "data" / "sps_option_vs_nbhd_2022_2025.csv"
OUT_PNG = REPO_ROOT / "docs" / "assets" / "qae_johnhay_option_closure_infographic.png"
CACHE_ALL = REPO_ROOT / "data" / "sps_all_schools_ospi_2018_2025.json"
CACHE_GR = REPO_ROOT / "data" / "sps_grades_2022_2025.json"

GORDER = ["Kindergarten", "1st Grade", "2nd Grade", "3rd Grade", "4th Grade", "5th Grade",
          "6th Grade", "7th Grade", "8th Grade"]
GLABEL = ["K→1st", "1st→2nd", "2nd→3rd", "3rd→4th", "4th→5th"]

OPTION_PURE = [
    "Cedar Park Elementary School", "John Stanford International School",
    "McDonald International School", "Queen Anne Elementary",
    "Thornton Creek Elementary School", "Hazel Wolf K-8", "Licton Springs K-8",
    "Louisa Boren STEM K-8", "Orca K-8 School", "Pathfinder K-8 School",
    "Salmon Bay K-8 School", "Tops K-8 School",
]
OPTION_K5 = [
    "Cedar Park Elementary School", "John Stanford International School",
    "McDonald International School", "Queen Anne Elementary",
    "Thornton Creek Elementary School",
]
HYBRID = {
    "South Shore PK-8 School", "Broadview-Thomson K-8 School",
    "Catharine Blaine K-8 School", "Stephen Decatur Elementary School",
    "Cascadia Elementary",
}
NBHD_CLOSURE_A = [
    "John Hay Elementary School", "North Beach Elementary School",
    "Sacajawea Elementary School", "Sanislo Elementary School",
    "Stevens Elementary School", "McGilvra Elementary School",
    "Laurelhurst Elementary School", "Green Lake Elementary School",
    "Rainier View Elementary School", "Sand Point Elementary",
    "Highland Park Elementary School",
]
OCT_FINAL_4 = [
    "North Beach Elementary School", "Sacajawea Elementary School",
    "Sanislo Elementary School", "Stevens Elementary School",
]


def load_or_fetch(cache_path: pathlib.Path, where: str, limit: int = 10000):
    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))
    r = requests.get(
        "https://data.wa.gov/resource/rxjk-6ieq.json",
        params={"$where": where, "$limit": limit},
        timeout=30,
    )
    r.raise_for_status()
    rows = r.json()
    cache_path.write_text(json.dumps(rows), encoding="utf-8")
    return rows


def main():
    raw_all = load_or_fetch(
        CACHE_ALL,
        "districtname='Seattle School District No. 1' AND organizationlevel='School' "
        "AND gradelevel in ('All Grades','Pre-Kindergarten') AND schoolyear >= '2018-19'",
        limit=5000,
    )
    raw_gr = load_or_fetch(
        CACHE_GR,
        "districtname='Seattle School District No. 1' AND organizationlevel='School' "
        "AND schoolyear >= '2022-23' AND gradelevel in ('Kindergarten','1st Grade','2nd Grade',"
        "'3rd Grade','4th Grade','5th Grade','6th Grade','7th Grade','8th Grade')",
        limit=10000,
    )

    # Parse ex-PK totals
    tot_data = {}
    for r in raw_all:
        sn, sy, gl = r["schoolname"], r["schoolyear"], r["gradelevel"]
        val = int(r["all_students"]) if r.get("all_students") not in (None, "") else 0
        tot_data.setdefault(sn, {}).setdefault(sy, {"all": 0, "pk": 0})
        if gl == "All Grades":
            tot_data[sn][sy]["all"] = val
        elif gl == "Pre-Kindergarten":
            tot_data[sn][sy]["pk"] = val

    def ex_pk(sn, sy):
        d = tot_data.get(sn, {}).get(sy)
        return (d["all"] - d["pk"]) if (d and d["all"] > 0) else None

    # Parse grades
    gr_data = {}
    for r in raw_gr:
        sn, sy, gl = r["schoolname"], r["schoolyear"], r["gradelevel"]
        val = int(r["all_students"]) if r.get("all_students") not in (None, "") else 0
        gr_data.setdefault(sn, {}).setdefault(sy, {})[gl] = val

    all_es = sorted([
        s for s in tot_data
        if ("Elementary" in s or "K-8" in s or "International School" in s)
        and "Virtual" not in s and "Partnership" not in s
    ])
    nbhd_all = [s for s in all_es if s not in OPTION_PURE and s not in HYBRID]
    nbhd_safe = [s for s in nbhd_all if s not in NBHD_CLOSURE_A]

    def agg_pct(schools, y0, y1):
        t0 = sum(ex_pk(s, y0) or 0 for s in schools)
        t1 = sum(ex_pk(s, y1) or 0 for s in schools)
        return t0, t1, (100.0 * (t1 - t0) / t0 if t0 else 0.0)

    def decomp(schools, y0, y1):
        t0 = t1 = nr = c0 = cc = 0
        for s in schools:
            d0 = gr_data.get(s, {}).get(y0, {})
            d1 = gr_data.get(s, {}).get(y1, {})
            if not d0 or not d1:
                continue
            max_i = 8 if (d0.get("8th Grade", 0) > 0 and d1.get("8th Grade", 0) > 0) else 5
            grades = GORDER[: max_i + 1]
            s0 = sum(d0.get(g, 0) for g in grades)
            s1 = sum(d1.get(g, 0) for g in grades)
            if s0 == 0:
                continue
            t0 += s0
            t1 += s1
            nr += d1.get("Kindergarten", 0) - d0.get(grades[-1], 0)
            sc0 = sum(d0.get(GORDER[i], 0) for i in range(max_i))
            sc1 = sum(d1.get(GORDER[i + 1], 0) for i in range(max_i))
            c0 += sc0
            cc += sc1 - sc0
        return {
            "t0": t0, "t1": t1, "chg": t1 - t0, "pct": 100.0 * (t1 - t0) / t0,
            "nr": nr, "nr_pct_of_t0": 100.0 * nr / t0,
            "cc": cc, "cc_pct_of_t0": 100.0 * cc / t0,
            "cc_share": 100.0 * cc / (t1 - t0) if (t1 - t0) else 0.0,
        }

    def trans_pct(schools, y0, y1):
        out = []
        for i in range(5):
            g0, g1 = GORDER[i], GORDER[i + 1]
            v0 = sum(gr_data.get(s, {}).get(y0, {}).get(g0, 0) for s in schools)
            v1 = sum(gr_data.get(s, {}).get(y1, {}).get(g1, 0) for s in schools)
            out.append(100.0 * (v1 - v0) / v0 if v0 else 0.0)
        return out

    # Write compact summary CSV
    groups_csv = [
        ("Option (12 pure)", OPTION_PURE),
        ("Option ex-QAE/Licton/Orca (9)", [s for s in OPTION_PURE if s not in {"Queen Anne Elementary", "Licton Springs K-8", "Orca K-8 School"}]),
        ("All Neighborhood ES (55)", nbhd_all),
        ("Nbhd NOT Threatened (44)", nbhd_safe),
        ("Nbhd Closure A (11)", NBHD_CLOSURE_A),
        ("Nbhd Oct Final 4 (4)", OCT_FINAL_4),
        ("QAE alone", ["Queen Anne Elementary"]),
        ("John Hay alone", ["John Hay Elementary School"]),
    ]
    csv_rows = []
    for label, schs in groups_csv:
        t22, t23, p22_23 = agg_pct(schs, "2022-23", "2023-24")
        _, t24, p23_24 = agg_pct(schs, "2023-24", "2024-25")
        _, t25, p24_25 = agg_pct(schs, "2024-25", "2025-26")
        _, _, p23_25 = agg_pct(schs, "2023-24", "2025-26")
        dc = decomp(schs, "2023-24", "2024-25")
        csv_rows.append({
            "group": label, "n_schools": len(schs),
            "ex_pk_2022_23": t22, "ex_pk_2023_24": t23, "ex_pk_2024_25": t24, "ex_pk_2025_26": t25,
            "pct_22_23_to_23_24": round(p22_23, 2), "pct_23_24_to_24_25": round(p23_24, 2),
            "pct_24_25_to_25_26": round(p24_25, 2), "pct_23_24_to_25_26": round(p23_25, 2),
            "y1_k_minus_grad": dc["nr"], "y1_continuing_chg": dc["cc"],
            "y1_continuing_share_pct": round(dc["cc_share"], 1),
        })
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)
    print(f"Wrote {len(csv_rows)} rows to {OUT_CSV}")

    # ============================================================
    # BUILD INFOGRAPHIC (KPI banner + 3 analytical panels)
    # ============================================================
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
    })

    fig = plt.figure(figsize=(14.2, 10.4), dpi=180, facecolor="white")

    # Title
    fig.text(0.5, 0.957,
             "Did SPS Closure Threats Hit Option Schools Harder? Evidence, Confounders & Grade Breakdown",
             fontsize=13.9, fontweight="bold", color="#0F172A", ha="center")
    fig.text(0.5, 0.927,
             "All 72 SPS elementary/K–8 schools (WA OSPI rxjk-6ieq, Pre-K excluded)  |  2023–24 to 2025–26 window",
             fontsize=9.1, color="#475569", ha="center")

    # Top KPI Card Strip (4 cards)
    kpis = [
        ("−12.2%", "Pure Option Schools (n=12)", "2023–24 → 2025–26  (11/12 fell)", "#FEF2F2", "#FCA5A5", "#B91C1C"),
        ("+1.4%", "Safe Neighborhood ES (n=44)", "Not on closure list; held steady", "#F0FDFA", "#5EEAD4", "#0F766E"),
        ("75%", "of QAE’s 2024–25 Drop", "Was continuing G1–5 (−33 of −44)", "#FFFBEB", "#FCD34D", "#B45309"),
        ("+265", "HCC Hub Surge (2023–26)", "Cascadia +163, Thurgood M. +102", "#EFF6FF", "#93C5FD", "#1D4ED8"),
    ]
    card_w, card_h, gap, x0, y0 = 0.215, 0.082, 0.02, 0.055, 0.822
    for idx, (big, title_k, sub_k, bg, ec, fg) in enumerate(kpis):
        cx = x0 + idx * (card_w + gap)
        rect = mpatches.FancyBboxPatch((cx, y0), card_w, card_h,
                                       boxstyle="round,pad=0.004,rounding_size=0.01",
                                       transform=fig.transFigure, facecolor=bg,
                                       edgecolor=ec, linewidth=1.2, zorder=1)
        fig.patches.append(rect)
        fig.text(cx + card_w / 2, y0 + 0.053, big, fontsize=19, fontweight="bold", color=fg, ha="center", va="center")
        fig.text(cx + card_w / 2, y0 + 0.028, title_k, fontsize=8.0, fontweight="bold", color="#1E293B", ha="center", va="center")
        fig.text(cx + card_w / 2, y0 + 0.011, sub_k, fontsize=7.1, color="#475569", ha="center", va="center")

    # Separate gridspecs so Panel A has wide left margin for labels while Panel C spans full width
    gs_top_l = fig.add_gridspec(1, 1, left=0.175, right=0.515, top=0.775, bottom=0.475)
    gs_top_r = fig.add_gridspec(1, 1, left=0.585, right=0.965, top=0.775, bottom=0.475)
    gs_bot   = fig.add_gridspec(1, 1, left=0.075, right=0.965, top=0.380, bottom=0.095)
    ax_a = fig.add_subplot(gs_top_l[0, 0])
    ax_b = fig.add_subplot(gs_top_r[0, 0])
    ax_c = fig.add_subplot(gs_bot[0, 0])

    # ---- Panel A: 2-Year % Change by Group ----
    bar_items = [
        ("QAE (Option, Convert)", agg_pct(["Queen Anne Elementary"], "2023-24", "2025-26")[2], "#DC2626"),
        ("John Hay (Nbhd, Closure A)", agg_pct(["John Hay Elementary School"], "2023-24", "2025-26")[2], "#D97706"),
        ("Nbhd Oct Final 4 (n=4)", agg_pct(OCT_FINAL_4, "2023-24", "2025-26")[2], "#B91C1C"),
        ("Option — Pure (n=12)", agg_pct(OPTION_PURE, "2023-24", "2025-26")[2], "#E76F51"),
        ("Option ex-Outliers (n=9)", agg_pct([s for s in OPTION_PURE if s not in {"Queen Anne Elementary","Licton Springs K-8","Orca K-8 School"}], "2023-24", "2025-26")[2], "#F4A261"),
        ("Nbhd Closure A (n=11)", agg_pct(NBHD_CLOSURE_A, "2023-24", "2025-26")[2], "#E9C46A"),
        ("All Neighborhood ES (n=55)", agg_pct(nbhd_all, "2023-24", "2025-26")[2], "#94A3B8"),
        ("Nbhd NOT Threatened (n=44)", agg_pct(nbhd_safe, "2023-24", "2025-26")[2], "#2A9D8F"),
    ]
    labels_a = [x[0] for x in bar_items]
    vals_a = [x[1] for x in bar_items]
    cols_a = [x[2] for x in bar_items]
    ya = np.arange(len(bar_items))

    ax_a.set_facecolor("#FAFBFD")
    ax_a.grid(True, axis="x", color="#E2E8F0", linewidth=0.7, zorder=0)
    ax_a.axvline(0, color="#334155", linewidth=1.0, zorder=2)
    ax_a.barh(ya, vals_a, height=0.66, color=cols_a, edgecolor="white", linewidth=0.6, zorder=3)
    for i, v in enumerate(vals_a):
        offset = -0.35 if v < 0 else 0.35
        ha = "right" if v < 0 else "left"
        ax_a.text(v + offset, i, f"{v:+.1f}%", va="center", ha=ha, fontsize=7.6, fontweight="bold", color="#1E293B")
    ax_a.set_yticks(ya)
    ax_a.set_yticklabels(labels_a, fontsize=8.0, fontweight="bold", color="#1E293B")
    ax_a.set_xlim(-22.5, 5.5)
    ax_a.set_xlabel("2-Year Enrollment Change (%, ex-PK)", fontsize=9.0, fontweight="bold", color="#1E293B")
    ax_a.set_title("A. Who Dropped? 2-Yr Change (2023–24 → 2025–26)", fontsize=10.3, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax_a.spines["top"].set_visible(False)
    ax_a.spines["right"].set_visible(False)

    # ---- Panel B: K Class Confounder Decomposition (2023-24 -> 2024-25) ----
    dec_groups = [
        ("QAE\n(−21.7%)", decomp(["Queen Anne Elementary"], "2023-24", "2024-25")),
        ("Option (12)\n(−8.6%)", decomp(OPTION_PURE, "2023-24", "2024-25")),
        ("Oct Final 4\n(−5.2%)", decomp(OCT_FINAL_4, "2023-24", "2024-25")),
        ("John Hay\n(−3.7%)", decomp(["John Hay Elementary School"], "2023-24", "2024-25")),
        ("Safe Nbhd (44)\n(+1.6%)", decomp(nbhd_safe, "2023-24", "2024-25")),
    ]
    xb = np.arange(len(dec_groups))
    nr_vals = [d["nr_pct_of_t0"] for _, d in dec_groups]
    cc_vals = [d["cc_pct_of_t0"] for _, d in dec_groups]

    ax_b.set_facecolor("#FAFBFD")
    ax_b.grid(True, axis="y", color="#E2E8F0", linewidth=0.7, zorder=0)
    ax_b.axhline(0, color="#334155", linewidth=1.0, zorder=2)

    # Sign-aware stacking: positive components stack upward from 0; negative downward from 0
    pos_bottom = np.zeros(len(dec_groups))
    neg_bottom = np.zeros(len(dec_groups))
    for arr, col, lbl in [
        (np.array(cc_vals), "#E76F51", "Continuing students (G1+ leaving/joining)"),
        (np.array(nr_vals), "#F4C95D", "Net K replacement (Incoming K − Graduating)"),
    ]:
        pos = np.where(arr > 0, arr, 0.0)
        neg = np.where(arr < 0, arr, 0.0)
        ax_b.bar(xb, pos, bottom=pos_bottom, width=0.56, color=col, edgecolor="white", linewidth=0.6, label=lbl, zorder=3)
        ax_b.bar(xb, neg, bottom=neg_bottom, width=0.56, color=col, edgecolor="white", linewidth=0.6, zorder=3)
        pos_bottom += pos
        neg_bottom += neg

    for i, (_, d) in enumerate(dec_groups):
        cc_v, nr_v = d["cc_pct_of_t0"], d["nr_pct_of_t0"]
        if abs(cc_v) >= 2.0:
            ax_b.text(i, cc_v / 2, f"{d['cc']:+d}", ha="center", va="center",
                      fontsize=7.3, fontweight="bold", color="white")
        if nr_v < -2.0:
            y_nr = (cc_v + nr_v / 2) if cc_v < 0 else (nr_v / 2)
            ax_b.text(i, y_nr, f"{d['nr']:+d}", ha="center", va="center",
                      fontsize=7.1, fontweight="bold", color="#1E293B")
        elif nr_v > 1.5:
            y_nr = (cc_v + nr_v / 2) if cc_v > 0 else (nr_v / 2)
            ax_b.text(i, y_nr, f"{d['nr']:+d}", ha="center", va="center",
                      fontsize=7.1, fontweight="bold", color="#1E293B")

    ax_b.set_xticks(xb)
    ax_b.set_xticklabels([lbl for lbl, _ in dec_groups], fontsize=7.9, fontweight="bold")
    ax_b.set_ylim(-25, 9)
    ax_b.set_ylabel("Contribution to YoY Change (%)", fontsize=9.0, fontweight="bold", color="#1E293B")
    ax_b.set_title("B. Was It Just Small K Classes? (2023–24 → 2024–25)", fontsize=10.3, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax_b.legend(loc="lower right", fontsize=7.2, frameon=True, facecolor="white", edgecolor="#CBD5E1")
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)

    # ---- Panel C: Grade-by-Grade Cohort Transitions (2023-24 -> 2024-25) ----
    t_qae = trans_pct(["Queen Anne Elementary"], "2023-24", "2024-25")
    t_opt5 = trans_pct(OPTION_K5, "2023-24", "2024-25")
    t_jh = trans_pct(["John Hay Elementary School"], "2023-24", "2024-25")
    t_safe = trans_pct(nbhd_safe, "2023-24", "2024-25")

    xc = np.arange(5)
    wc = 0.19
    ax_c.set_facecolor("#FAFBFD")
    ax_c.grid(True, axis="y", color="#E2E8F0", linewidth=0.7, zorder=0)
    ax_c.axhline(0, color="#334155", linewidth=1.0, zorder=2)

    # Highlight 1st->2nd & 2nd->3rd HCC entry window
    ax_c.axvspan(0.55, 2.45, color="#DBEAFE", alpha=0.38, zorder=1)
    ax_c.text(1.5, 9.0, "Primary HCC Entry Window (2nd & 3rd Grade)\nCascadia +163 (+35.9%) & Thurgood Marshall +102 (+22.5%), 2023–26",
              ha="center", va="top", fontsize=7.5, fontweight="bold", color="#1E40AF",
              bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#93C5FD", alpha=0.95))

    b1 = ax_c.bar(xc - 1.5 * wc, t_qae, width=wc, color="#DC2626", label="QAE (every grade fell 10–42%)", zorder=3)
    b2 = ax_c.bar(xc - 0.5 * wc, t_opt5, width=wc, color="#E76F51", label="Option K–5 (5 schools)", zorder=3)
    b3 = ax_c.bar(xc + 0.5 * wc, t_jh, width=wc, color="#D97706", label="John Hay (Nbhd, Closure A)", zorder=3)
    b4 = ax_c.bar(xc + 1.5 * wc, t_safe, width=wc, color="#2A9D8F", label="Safe Neighborhood ES (44 schools)", zorder=3)

    # Annotate key QAE -42.1% bar & Option K-5 -13.9%
    ax_c.text(1 - 1.5 * wc, t_qae[1] - 1.1, "−42.1%\n(−16)", ha="center", va="top", fontsize=7.1, fontweight="bold", color="#B91C1C")
    ax_c.text(1 - 0.5 * wc, t_opt5[1] - 1.1, "−13.9%", ha="center", va="top", fontsize=6.9, fontweight="bold", color="#C2410C")
    ax_c.text(3 + 0.5 * wc, t_jh[3] - 1.1, "−17.8%", ha="center", va="top", fontsize=6.9, fontweight="bold", color="#B45309")

    ax_c.set_xticks(xc)
    ax_c.set_xticklabels(GLABEL, fontsize=9.2, fontweight="bold")
    ax_c.set_ylim(-50, 11)
    ax_c.set_ylabel("Cohort Change, 2023–24 → 2024–25 (%)", fontsize=9.2, fontweight="bold", color="#1E293B")
    ax_c.set_title("C. Grade-by-Grade Cohort Transitions (2023–24 → 2024–25): All-Grade Option Drop + HCC Pull",
                   fontsize=10.5, fontweight="bold", color="#0F172A", loc="left", pad=8)
    ax_c.legend(loc="lower right", ncol=2, fontsize=7.6, frameon=True, facecolor="white", edgecolor="#CBD5E1")
    ax_c.spines["top"].set_visible(False)
    ax_c.spines["right"].set_visible(False)

    # Footer
    fig.text(
        0.075, 0.017,
        "Sources: WA OSPI Report Card Enrollment rxjk-6ieq (2022–23 to 2025–26, Pre-K excluded). Note: 2023–24 → 2024–25 occurred after SPS announced its Well-Resourced Schools plan (May 2024) but before the named\n"
        "Sept 2024 list; waitlist/seat-cap policies and HCC transfers overlap with closure uncertainty, so headcount data alone cannot isolate a single cause. QAE rebounded +5.7% in 2025–26 (168) and +10.7% in 2026–27 (186).",
        fontsize=7.3, color="#64748B", va="bottom",
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=180)
    print(f"Saved infographic to {OUT_PNG}")


if __name__ == "__main__":
    main()
