#!/usr/bin/env python3
"""
Generate 5 high-DPI, colorblind-safe analytical charts in `docs/assets/`
directly from `data/model-outputs.json` for embedding into the `/docs` suite.
"""

from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "docs" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

OUTPUTS = json.loads((DATA_DIR / "model-outputs.json").read_text(encoding="utf-8"))

# Clean modern typography & Okabe-Ito colorblind-safe palette
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "grid.color": "#E2E8F0",
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "figure.facecolor": "white",
    "axes.facecolor": "#FAFCFF",
})

C_BLUE = "#0072B2"
C_ORANGE = "#D55E00"
C_TEAL = "#009E73"
C_PURPLE = "#CC79A7"
C_AMBER = "#E69F00"
C_SLATE = "#475569"
C_RED = "#B91C1C"


def chart_1_qae_jh_trajectories() -> None:
    """Years 1-5 cumulative academic trajectory (months of learning) at 10% attrition."""
    sc = OUTPUTS["qae_john_hay"]["scenarios"]
    years = np.arange(1, 6)

    def cum_months(key: str, mode: str = "base") -> np.ndarray:
        return np.cumsum(sc[key]["0.1"]["ledger_a"][mode]["aggregate_annual_months"])

    fig, ax = plt.subplots(figsize=(9.5, 5.4), dpi=200)
    ax.axhline(0.0, color="#1E293B", linewidth=1.2, linestyle="-", label="Status Quo Baseline (0.0 mo)")

    # Steelman upper bound (QAE & John Hay nearly identical)
    ax.plot(years, cum_months("merge_at_qae_unprotected", "steelman"),
            color=C_TEAL, linewidth=2.4, linestyle="--", marker="^",
            label="Steelmanned Upper Bound (Best-Case Split/PLC Gains)")

    # Base trajectories
    y_qae_unp = cum_months("merge_at_qae_unprotected", "base")
    y_qae_pro = cum_months("merge_at_qae_protected", "base")
    y_jh_pro = cum_months("merge_at_john_hay_protected", "base")

    ax.plot(years, y_qae_unp, color=C_RED, linewidth=2.5, marker="o",
            label="Merge at QAE — Unprotected (Base)")
    ax.plot(years, y_qae_pro, color=C_ORANGE, linewidth=2.2, marker="s",
            label="Merge at QAE — Protected PBL & Wraparound (Base)")
    ax.plot(years, y_jh_pro, color=C_BLUE, linewidth=2.4, marker="D",
            label="Merge at John Hay — Protected PBL (Base)")

    # Monte Carlo P10-P90 endpoint error bars at Year 5
    mc_qae = sc["merge_at_qae_unprotected"]["0.1"]["ledger_a"]["monte_carlo"]
    mc_jh = sc["merge_at_john_hay_protected"]["0.1"]["ledger_a"]["monte_carlo"]
    ax.errorbar(5.06, mc_qae["p50_5yr_months"],
                yerr=[[mc_qae["p50_5yr_months"] - mc_qae["p10_5yr_months"]],
                      [mc_qae["p90_5yr_months"] - mc_qae["p50_5yr_months"]]],
                fmt="none", ecolor=C_RED, elinewidth=2.0, capsize=5, alpha=0.75)
    ax.errorbar(5.14, mc_jh["p50_5yr_months"],
                yerr=[[mc_jh["p50_5yr_months"] - mc_jh["p10_5yr_months"]],
                      [mc_jh["p90_5yr_months"] - mc_jh["p50_5yr_months"]]],
                fmt="none", ecolor=C_BLUE, elinewidth=2.0, capsize=5, alpha=0.75)

    # Annotate Year 5 endpoints
    ax.annotate(f"+{cum_months('merge_at_qae_unprotected', 'steelman')[-1]:.2f} mo",
                (5, cum_months("merge_at_qae_unprotected", "steelman")[-1]),
                xytext=(5.18, cum_months("merge_at_qae_unprotected", "steelman")[-1] - 0.05),
                fontsize=9, fontweight="bold", color=C_TEAL)
    ax.annotate(f"{y_jh_pro[-1]:+.2f} mo\n(P>0: {mc_jh['prob_net_positive']*100:.1f}%)",
                (5, y_jh_pro[-1]), xytext=(5.2, y_jh_pro[-1] + 0.12),
                fontsize=8.5, fontweight="bold", color=C_BLUE)
    ax.annotate(f"{y_qae_unp[-1]:+.2f} mo\n(P>0: {mc_qae['prob_net_positive']*100:.1f}%)",
                (5, y_qae_unp[-1]), xytext=(5.2, y_qae_unp[-1] - 0.28),
                fontsize=8.5, fontweight="bold", color=C_RED)

    ax.set_xticks(years)
    ax.set_xticklabels([f"Year {y}" for y in years], fontsize=10)
    ax.set_xlim(0.85, 5.95)
    ax.set_ylabel("Cumulative 5-Year Impact (Months of Learning)", fontsize=10.5, fontweight="bold")
    ax.set_title("QAE + John Hay: 5-Year Cumulative Academic Impact (10% Post-Merger Attrition)",
                 fontsize=12, fontweight="bold", pad=12)
    ax.grid(True, axis="y")
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.5)
    fig.text(0.01, 0.01, "Source: Dual-Ledger Model (Ledger A, 10,000-draw Monte Carlo P10-P90 bars at Year 5; Hill et al. 2008 K-5 conversion).",
             fontsize=7.5, color=C_SLATE)
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig(ASSETS_DIR / "qae-john-hay-academic-trajectories.png", dpi=200)
    plt.close(fig)


def chart_2_narrow_group_equity() -> None:
    """5-year cumulative months of learning across all 5 disaggregated narrow cohorts."""
    sc = OUTPUTS["qae_john_hay"]["scenarios"]
    cohort_keys = [
        ("receiving_gened", "Receiving Campus\nGen-Ed"),
        ("displaced_gened", "Displaced Campus\nGen-Ed"),
        ("option_pbl_or_k8", "QAE Option /\nPBL Cohort"),
        ("low_income_mckinney_ell", "Low-Income,\nMcKinney-Vento & ELL"),
        ("sped_spp", "Special Education\n(IEP) & SPP+"),
    ]
    labels = [c[1] for c in cohort_keys]
    qae_unp = [sc["merge_at_qae_unprotected"]["0.1"]["ledger_a"]["base"]["cohorts"][k]["cumulative_5yr_months"] for k, _ in cohort_keys]
    qae_pro = [sc["merge_at_qae_protected"]["0.1"]["ledger_a"]["base"]["cohorts"][k]["cumulative_5yr_months"] for k, _ in cohort_keys]
    jh_unp = [sc["merge_at_john_hay_unprotected"]["0.1"]["ledger_a"]["base"]["cohorts"][k]["cumulative_5yr_months"] for k, _ in cohort_keys]
    jh_pro = [sc["merge_at_john_hay_protected"]["0.1"]["ledger_a"]["base"]["cohorts"][k]["cumulative_5yr_months"] for k, _ in cohort_keys]

    x = np.arange(len(labels))
    w = 0.19

    fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=200)
    b1 = ax.bar(x - 1.5 * w, qae_unp, w, label="Merge at QAE (Unprotected)", color=C_RED)
    b2 = ax.bar(x - 0.5 * w, qae_pro, w, label="Merge at QAE (Protected PBL/Wraparound)", color=C_ORANGE)
    b3 = ax.bar(x + 0.5 * w, jh_unp, w, label="Merge at John Hay (Unprotected)", color=C_AMBER)
    b4 = ax.bar(x + 1.5 * w, jh_pro, w, label="Merge at John Hay (Protected PBL)", color=C_BLUE)

    ax.axhline(0.0, color="#1E293B", linewidth=1.1)
    for bars in [b1, b2, b3, b4]:
        for bar in bars:
            h = bar.get_height()
            va = "bottom" if h >= 0 else "top"
            offset = 0.05 if h >= 0 else -0.06
            ax.text(bar.get_x() + bar.get_width() / 2.0, h + offset, f"{h:+.1f}",
                    ha="center", va=va, fontsize=7.5, fontweight="bold", color="#1E293B")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.2, fontweight="bold")
    ax.set_ylim(-3.3, 1.35)
    ax.set_ylabel("5-Year Cumulative Impact (Months of Learning)", fontsize=10, fontweight="bold")
    ax.set_title("Narrow-Group Equity Matrix: Who Bears the Harm Under Each Queen Anne Site Choice? (10% Attrition)",
                 fontsize=11.5, fontweight="bold", pad=12)
    ax.grid(True, axis="y")
    ax.legend(loc="lower left", ncol=2, frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.5)
    fig.text(0.01, 0.01, "Note: Site choice flips Low-Income/McKinney-Vento/ELL (-1.81 mo at QAE vs +0.21 mo at John Hay) and QAE Option/PBL (+0.68 mo protected at QAE vs -0.70 mo at John Hay); SpEd loses in all scenarios.",
             fontsize=7.5, color=C_SLATE)
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig(ASSETS_DIR / "narrow-group-equity-matrix.png", dpi=200)
    plt.close(fig)


def chart_3_year2_attrition_cliff() -> None:
    """Dual-panel: WSS Year 2 Split Return & AP Cliff + 5-Year Net Fiscal Savings across 0%-20% attrition."""
    sc = OUTPUTS["qae_john_hay"]["scenarios"]
    attrs = [0.0, 0.05, 0.10, 0.15, 0.20]
    attr_pcts = [a * 100 for a in attrs]

    y2_enroll = [sc["merge_at_qae_unprotected"][str(a)]["ledger_b"]["realized_enrollment_k5"] for a in attrs]
    y2_splits = [sc["merge_at_qae_unprotected"][str(a)]["ledger_b"]["wss_year2_cliff"]["year2_split_classrooms"] for a in attrs]
    y2_ap = [sc["merge_at_qae_unprotected"][str(a)]["ledger_b"]["wss_year2_cliff"]["assistant_principal_fte"] for a in attrs]

    fisc_qae = [sc["merge_at_qae_unprotected"][str(a)]["ledger_b"]["fiscal_5yr"]["net_5yr_fiscal_savings_usd"] / 1e6 for a in attrs]
    fisc_jh = [sc["merge_at_john_hay_unprotected"][str(a)]["ledger_b"]["fiscal_5yr"]["net_5yr_fiscal_savings_usd"] / 1e6 for a in attrs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.9), dpi=200)

    # Panel A: Year 2 WSS Cliff
    bars = ax1.bar(attr_pcts, y2_splits, width=2.8, color=C_ORANGE, alpha=0.85, label="Year 2 Split Classes Returning")
    ax1.axvline(8.5, color=C_RED, linestyle="--", linewidth=1.3, label="Split-Return Cliff (8.5% Attrition)")
    ax1.axvline(7.0, color=C_PURPLE, linestyle=":", linewidth=1.5, label="AP Drops to 0.0 FTE (7.0% Attrition)")
    for b, e in zip(bars, y2_enroll):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.08,
                 f"{int(b.get_height())} splits\n({e} K-5)", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
    ax1.set_ylim(0, 3.0)
    ax1.set_xlabel("Post-Merger Enrollment Attrition (%)", fontsize=9.5, fontweight="bold")
    ax1.set_ylabel("Year 2 Split Classrooms (WSS Realized)", fontsize=9.5, fontweight="bold")
    ax1.set_title("A. WSS 'Year 2 Cliff': Splits Return & AP Drops", fontsize=10.5, fontweight="bold")
    ax1.set_xticks(attr_pcts)
    ax1.grid(True, axis="y")
    ax1.legend(loc="upper left", fontsize=7.8, frameon=True, facecolor="white")

    # Panel B: 5-Year Net Fiscal Savings ($M)
    ax2.plot(attr_pcts, fisc_jh, color=C_BLUE, linewidth=2.4, marker="D", label="Merge at John Hay (Lower Retrofit Cost)")
    ax2.plot(attr_pcts, fisc_qae, color=C_RED, linewidth=2.4, marker="o", label="Merge at QAE (Kitchen/SPP+/Sensory Retrofit)")
    ax2.axhline(0.0, color="#1E293B", linewidth=1.0)
    for x_p, fq, fj in zip(attr_pcts, fisc_qae, fisc_jh):
        ax2.text(x_p, fj + 0.12, f"${fj:.2f}M", ha="center", va="bottom", fontsize=8, color=C_BLUE, fontweight="bold")
        ax2.text(x_p, fq - 0.22, f"${fq:.2f}M", ha="center", va="top", fontsize=8, color=C_RED, fontweight="bold")
    ax2.set_ylim(0.5, 4.8)
    ax2.set_xlabel("Post-Merger Enrollment Attrition (%)", fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("5-Year Net Fiscal Savings to SPS ($ Millions)", fontsize=9.5, fontweight="bold")
    ax2.set_title("B. 5-Year Net Fiscal Impact (After Retrofits & Exits)", fontsize=10.5, fontweight="bold")
    ax2.set_xticks(attr_pcts)
    ax2.grid(True, axis="y")
    ax2.legend(loc="lower left", fontsize=8, frameon=True, facecolor="white")

    fig.suptitle("QAE + John Hay Operational & Fiscal Sensitivity Across 0%-20% Post-Merger Attrition",
                 fontsize=12, fontweight="bold", y=0.99)
    plt.tight_layout(rect=[0, 0.02, 1, 0.94])
    plt.savefig(ASSETS_DIR / "year2-attrition-cliff-sensitivity.png", dpi=200)
    plt.close(fig)


def chart_4_districtwide_10_groupings() -> None:
    """Horizontal bar comparison of all 10 groupings (Base vs Steelman + SpEd cohort) at 10% attrition."""
    grps = OUTPUTS["districtwide_10_groupings"]["groupings"]
    # Sort by Base 5yr months ascending (worst at top)
    grps_sorted = sorted(grps, key=lambda g: g["results_by_attrition"]["0.1"]["base_5yr_months"])

    names = []
    base_vals = []
    steel_vals = []
    sped_vals = []
    for g in grps_sorted:
        tag = " [Opt/K-8]" if g["option_or_k8_affected"] else ""
        short_name = g["name"].replace(" Elementary", "").replace(" Middle School", " MS")
        names.append(f"G{g['grouping_id']:02d}: {short_name}{tag}")
        r = g["results_by_attrition"]["0.1"]
        base_vals.append(r["base_5yr_months"])
        steel_vals.append(r["steelman_5yr_months"])
        sped_vals.append(r["cohorts_5yr_months"]["sped_spp"])

    y = np.arange(len(names))
    h = 0.27

    fig, ax = plt.subplots(figsize=(11.2, 6.4), dpi=200)
    ax.barh(y + h, steel_vals, h, color=C_TEAL, alpha=0.85, label="Steelman Upper Bound (Aggregate)")
    ax.barh(y, base_vals, h, color=C_BLUE, alpha=0.9, label="Base Causal Literature (Aggregate)")
    ax.barh(y - h, sped_vals, h, color=C_RED, alpha=0.85, label="Special Education (IEP) Cohort (Base)")

    ax.axvline(0.0, color="#1E293B", linewidth=1.2)
    agg = OUTPUTS["districtwide_10_groupings"]["aggregate_by_attrition"]["0.1"]
    ax.axvline(agg["weighted_base_5yr_months"], color=C_BLUE, linestyle="--", linewidth=1.1,
               label=f"Districtwide Base Avg ({agg['weighted_base_5yr_months']:+.2f} mo)")

    for i, (bv, sv, spv) in enumerate(zip(base_vals, steel_vals, sped_vals)):
        ax.text(sv + 0.06, i + h, f"{sv:+.2f}", va="center", ha="left", fontsize=7.5, color=C_TEAL, fontweight="bold")
        ax.text(bv - 0.06, i, f"{bv:+.2f}", va="center", ha="right", fontsize=7.5, color=C_BLUE, fontweight="bold")
        ax.text(spv - 0.06, i - h, f"{spv:+.2f}", va="center", ha="right", fontsize=7.5, color=C_RED, fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8.8, fontweight="bold")
    ax.set_xlim(-4.35, 3.0)
    ax.set_xlabel("5-Year Cumulative Impact (Months of Learning, 10% Attrition)", fontsize=10, fontweight="bold")
    ax.set_title("Districtwide 10 Groupings (21 Schools): Base vs. Steelman vs. SpEd Equity Impact",
                 fontsize=12, fontweight="bold", pad=12)
    ax.grid(True, axis="x")
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.2)
    fig.text(0.01, 0.01, "Source: OSPI 2025-26 Report Card (21/21 schools, 4,604 modeled students) + Ledger A simulation. 0/10 groupings are net-positive under Base; 10/10 under Steelman.",
             fontsize=7.5, color=C_SLATE)
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig(ASSETS_DIR / "districtwide-10-groupings-comparison.png", dpi=200)
    plt.close(fig)


def chart_5_breakeven_frontiers() -> None:
    """2D Break-Even Decision Heatmap: Attrition % vs Assumed Split-Class Gain (SD/yr)."""
    grids = OUTPUTS["qae_john_hay"]["decision_frontier_grids"]
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 5.0), dpi=200, sharey=True)

    titles = [
        ("merge_at_qae_unprotected", "A. Merge at QAE (Unprotected PBL/Wraparound)"),
        ("merge_at_john_hay_protected", "B. Merge at John Hay (Protected PBL)"),
    ]

    for ax, (key, title) in zip(axes, titles):
        g = grids[key]
        mat = np.array(g["net_5yr_months_matrix"])
        a_axis = [x * 100 for x in g["attrition_axis"]]
        s_axis = g["split_gain_sd_axis"]

        im = ax.imshow(mat, origin="lower", aspect="auto", cmap="RdBu", vmin=-2.5, vmax=2.5)
        # Overlay 0.0 break-even contour
        cs = ax.contour(mat, levels=[0.0], colors=["#0F172A"], linewidths=2.2)
        ax.clabel(cs, fmt="Break-Even (0.0 mo)", fontsize=8, inline=True)

        # Overlay literature reference band (US urban base 0.035 SD & high 0.08 SD)
        idx_base = np.interp(0.035, s_axis, np.arange(len(s_axis)))
        idx_high = np.interp(0.080, s_axis, np.arange(len(s_axis)))
        ax.axhline(idx_base, color="#FDE047", linestyle="--", linewidth=1.6, label="US Causal Base (+0.035 SD/yr)")
        ax.axhline(idx_high, color="#22C55E", linestyle=":", linewidth=1.6, label="US Causal High (+0.080 SD/yr)")

        ax.set_xticks(np.arange(0, len(a_axis), 2))
        ax.set_xticklabels([f"{a_axis[i]:.0f}%" for i in range(0, len(a_axis), 2)], fontsize=8.5)
        ax.set_yticks(np.arange(len(s_axis)))
        ax.set_yticklabels([f"+{v:.3f}" for v in s_axis], fontsize=8.5)
        ax.set_xlabel("Post-Merger Attrition Rate (%)", fontsize=9.5, fontweight="bold")
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.legend(loc="lower right", fontsize=7.6, frameon=True, facecolor="white")

    axes[0].set_ylabel("Assumed Split-Class Elimination Gain (SD / Year)", fontsize=9.5, fontweight="bold")
    cbar = fig.colorbar(im, ax=axes.ravel().tolist(), shrink=0.88, pad=0.02)
    cbar.set_label("5-Year Cumulative Net Impact (Months of Learning)", fontsize=9, fontweight="bold")

    fig.suptitle("Break-Even Decision Frontiers: How Large Must Split-Class Gains Be to Beat Status Quo?",
                 fontsize=12, fontweight="bold", y=0.98)
    fig.subplots_adjust(left=0.10, right=0.86, top=0.86, bottom=0.13, wspace=0.12)
    plt.savefig(ASSETS_DIR / "breakeven-decision-frontiers.png", dpi=200)
    plt.close(fig)


def chart_6_negative_drivers_and_assumption_ladder() -> None:
    """2-panel visual: (A) Waterfall of Merge-at-John-Hay Base drivers; (B) Skeptic's Assumption Ladder."""
    ladder = OUTPUTS["qae_john_hay"]["assumption_ladder_merge_at_john_hay_10pct"]
    base_step = ladder[0]
    cm = base_step["components_5yr_months"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.8), dpi=200)

    # Panel A: Component Breakdown (Base Unprotected at John Hay, 10% attrition)
    comp_items = [
        ("Split-Class\nElimination (+)", cm["split_elimination"], C_TEAL),
        ("Anti-Singleton\nPLCs (+)", cm["anti_singleton_plc"], "#22C55E"),
        ("Receiving\nSpillover (-)", cm["receiving_spillover"], C_AMBER),
        ("Wraparound\nDisruption (-)", cm["wraparound_disruption"], C_ORANGE),
        ("SpEd Grade-Size\nDrag (-)", cm["sped_school_size_drag"], C_PURPLE),
        ("Option/PBL\nDilution (-)", cm["option_or_k8_disruption"], C_ORANGE),
        ("Closure\nDisplacement (-)", cm["closure_displacement"], C_RED),
    ]
    labels_a = [x[0] for x in comp_items]
    vals_a = [x[1] for x in comp_items]
    cols_a = [x[2] for x in comp_items]

    y_a = np.arange(len(labels_a))
    bars_a = ax1.barh(y_a, vals_a, color=cols_a, height=0.62, alpha=0.9)
    ax1.axvline(0.0, color="#1E293B", linewidth=1.1)
    for b, v in zip(bars_a, vals_a):
        ha = "left" if v >= 0 else "right"
        dx = 0.03 if v >= 0 else -0.03
        ax1.text(v + dx, b.get_y() + b.get_height() / 2, f"{v:+.2f} mo",
                 va="center", ha=ha, fontsize=8.2, fontweight="bold", color="#1E293B")
    ax1.set_yticks(y_a)
    ax1.set_yticklabels(labels_a, fontsize=8.4, fontweight="bold")
    ax1.set_xlim(-1.25, 1.05)
    ax1.set_xlabel("5-Year Contribution (Months of Learning)", fontsize=9.2, fontweight="bold")
    ax1.set_title("A. What Drives Merge at John Hay? (Base = -1.09 mo)", fontsize=10.5, fontweight="bold")
    ax1.grid(True, axis="x")

    # Panel B: Skeptic's Assumption Ladder
    short_labels_b = [
        "0. Base Case\n(Unprotected)",
        "1. + No Layoffs\n(90% PBL MOA)",
        "2. + Zero SpEd\nSize Drag",
        "3. + Smooth QA\nTransition",
        "4. + Yr 2 WSS\nFloor (0 Splits)",
        "5. Full Steelman\n(High Split/PLC)",
    ]
    vals_b = [st["aggregate_5yr_months"] for st in ladder]
    cols_b = [C_RED if v < -0.5 else (C_ORANGE if v < 0 else (C_BLUE if v < 1.5 else C_TEAL)) for v in vals_b]

    x_b = np.arange(len(short_labels_b))
    bars_b = ax2.bar(x_b, vals_b, color=cols_b, width=0.56, alpha=0.92)
    ax2.axhline(0.0, color="#1E293B", linewidth=1.2)
    for b, v in zip(bars_b, vals_b):
        va = "bottom" if v >= 0 else "top"
        dy = 0.07 if v >= 0 else -0.08
        ax2.text(b.get_x() + b.get_width() / 2, v + dy, f"{v:+.2f} mo",
                 ha="center", va=va, fontsize=8.4, fontweight="bold", color="#1E293B")

    ax2.set_xticks(x_b)
    ax2.set_xticklabels(short_labels_b, fontsize=8.2, fontweight="bold", rotation=28, ha="right", rotation_mode="anchor")
    ax2.set_ylim(-1.60, 3.05)
    ax2.set_ylabel("Net 5-Year Impact (Months of Learning)", fontsize=9.2, fontweight="bold")
    ax2.set_title("B. Skeptic's Assumption Ladder (Where Net Flips Positive)", fontsize=10.5, fontweight="bold")
    ax2.grid(True, axis="y")

    fig.suptitle("Deconstructing the Negative Impact: Merge at John Hay (Dec 16 Proposal, 10% Attrition)",
                 fontsize=12, fontweight="bold", y=0.98)
    fig.text(0.01, 0.01, "Note: Panel B relaxes each contested negative assumption cumulatively from left to right. Net impact flips positive at Step 3 (smooth Queen Anne transition).",
             fontsize=7.6, color=C_SLATE)
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    plt.savefig(ASSETS_DIR / "qae-negative-drivers-and-assumption-ladder.png", dpi=200)
    plt.close(fig)


def main() -> None:
    chart_1_qae_jh_trajectories()
    chart_2_narrow_group_equity()
    chart_3_year2_attrition_cliff()
    chart_4_districtwide_10_groupings()
    chart_5_breakeven_frontiers()
    chart_6_negative_drivers_and_assumption_ladder()
    pngs = sorted(ASSETS_DIR.glob("*.png"))
    print(f"Generated {len(pngs)} charts in {ASSETS_DIR}:")
    for p in pngs:
        print(f"  - {p.name} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
