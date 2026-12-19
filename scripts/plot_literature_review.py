#!/usr/bin/env python3
"""
Generate 4 publication-grade, colorblind-safe literature-review charts
(high-DPI PNG + vector SVG) in `docs/assets/` directly from
`data/literature_studies.csv` and `data/literature-parameters.json`.

Strict grounding rule:
- Only plot published numeric point estimates.
- Draw 95% CI error bars ONLY when verified numeric SEs are present in the CSV.
- Label estimates without published SEs explicitly (hollow markers + note).
- Never invent or interpolate missing SEs, CIs, or coefficients.
"""

from __future__ import annotations

import csv
import json
import math
import pathlib
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import numpy as np

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "docs" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

CSV_PATH = DATA_DIR / "literature_studies.csv"
LIT_PARAMS = json.loads((DATA_DIR / "literature-parameters.json").read_text(encoding="utf-8"))

# Match existing report typography and Okabe-Ito palette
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
    "svg.fonttype": "none",
})

C_BLUE = "#0072B2"      # Declining enrollment / fiscal
C_ORANGE = "#D55E00"    # Low-performance accountability
C_TEAL = "#009E73"      # Positive / Mixed
C_PURPLE = "#CC79A7"    # Mixed
C_AMBER = "#E69F00"     # SPS Steelman / Highlight
C_SLATE = "#475569"
C_DARK = "#0F172A"
C_RED = "#B91C1C"
C_LIGHT_GRAY = "#E2E8F0"


def load_rows() -> list[dict[str, str]]:
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def to_float(val: str) -> float | None:
    if val is None or val.strip() == "":
        return None
    return float(val)


def save_both(fig: plt.Figure, stem: str) -> None:
    png_path = ASSETS_DIR / f"{stem}.png"
    svg_path = ASSETS_DIR / f"{stem}.svg"
    fig.savefig(png_path, dpi=200, bbox_inches="tight", facecolor="white")
    fig.savefig(svg_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {png_path.name} and {svg_path.name}")


def compute_i2(estimates: list[float], ses: list[float]) -> tuple[float, float, float, float]:
    """DerSimonian-Laird fixed-effect Q, df, I^2 (%) and FE pooled mean."""
    w = [1.0 / (s * s) for s in ses]
    w_sum = sum(w)
    mu_fe = sum(wi * yi for wi, yi in zip(w, estimates)) / w_sum
    q = sum(wi * (yi - mu_fe) ** 2 for wi, yi in zip(w, estimates))
    df = len(estimates) - 1
    i2 = max(0.0, (q - df) / q * 100.0) if q > 0 and df > 0 else 0.0
    return q, df, i2, mu_fe


def driver_style(driver: str) -> tuple[str, str, str]:
    d = driver.lower()
    if "low-performance" in d:
        return C_ORANGE, "s", "Low-performance accountability"
    if "mixed" in d:
        return C_PURPLE, "^", "Mixed (enrollment + performance)"
    return C_BLUE, "o", "Declining enrollment / fiscal"


def plot_1_forest_short_run(rows: list[dict[str, str]]) -> None:
    """Forest plot of verified short-run displaced student test scores (SD)."""
    # Curated verified short-run displaced test-score rows from primary PDFs
    specs = [
        ("bross2016_br", "math", 1, "Bross et al. (2016) — BR HS Math (Y2)"),
        ("gordon2018", "math_isat", 0, "Gordon et al. (2018) — Chicago ISAT Math (Y1)†"),
        ("gordon2018", "math_nwea", 0, "Gordon et al. (2018) — Chicago NWEA Math (Y1)†"),
        ("gordon2018", "reading_isat", 0, "Gordon et al. (2018) — Chicago ISAT Rdg (Y1)†"),
        ("gordon2018", "reading_nwea", 0, "Gordon et al. (2018) — Chicago NWEA Rdg (Y1)†"),
        ("kim2024", "reading", 0.5, "Kim (2024) — Texas Reading (Y1–2)"),
        ("kim2024", "math", 0.5, "Kim (2024) — Texas Math (Y1–2)"),
        ("carlson2015_d", "math", 0, "Carlson & Lavertu (2015) — OH Dist. Math (Y1)"),
        ("carlson2015_d", "reading", 0, "Carlson & Lavertu (2015) — OH Dist. Rdg (Y1)"),
        ("carlson2015_c", "reading", 0, "Carlson & Lavertu (2015) — OH Charter Rdg (Y1)"),
        ("carlson2015_c", "math", 0, "Carlson & Lavertu (2015) — OH Charter Math (Y1)"),
        ("bross2016_nola", "math", 1, "Bross et al. (2016) — NOLA Elem. Math (Y2)"),
    ]

    entries: list[dict[str, Any]] = []
    for sid, dom, et, label in specs:
        match = next(
            (r for r in rows if r["study_id"] == sid and r["outcome_domain"] == dom
             and abs(float(r["event_time"]) - et) < 1e-6 and r["group"] == "displaced"),
            None,
        )
        if not match:
            continue
        est = to_float(match["estimate"])
        se = to_float(match["se"])
        if est is None:
            continue
        entries.append({
            "label": label,
            "est": est,
            "se": se,
            "ci_low": to_float(match["ci_low"]),
            "ci_high": to_float(match["ci_high"]),
            "driver": match["closure_driver"],
            "sig": match["sig_label"],
            "flag": match["verification_flag"],
        })

    # Order from most negative (bottom) to most positive (top)
    entries.sort(key=lambda x: x["est"])

    # SPS model assumption band from literature-parameters.json
    disp_params = LIT_PARAMS["mechanisms"]["closure_displacement_shock"]["year1_peak_sd_loss_displaced"]
    sps_base = disp_params["base"]          # -0.075
    sps_steelman = disp_params["steelman"]  # -0.025

    fig, ax = plt.subplots(figsize=(11.4, 7.6), dpi=200)

    # Shaded SPS model band (Base to Steelman)
    ax.axvspan(sps_base, sps_steelman, color="#FEF3C7", alpha=0.80, zorder=0,
               label=f"SPS Model Y1 Band: Base ({sps_base:.3f}) to Steelman ({sps_steelman:.3f} SD)")
    ax.axvline(sps_base, color=C_AMBER, linestyle=":", linewidth=1.2, zorder=1)
    ax.axvline(sps_steelman, color=C_AMBER, linestyle=":", linewidth=1.2, zorder=1)
    ax.axvline(0.0, color=C_DARK, linestyle="-", linewidth=1.2, zorder=1)

    y_pos = np.arange(len(entries))
    for i, e in enumerate(entries):
        col, mkr, _ = driver_style(e["driver"])
        if e["se"] is not None:
            ax.plot([e["ci_low"], e["ci_high"]], [i, i], color=col, linewidth=2.2, zorder=2, solid_capstyle="round")
            ax.scatter([e["est"]], [i], color=col, marker=mkr, s=78, edgecolor="white", linewidth=0.9, zorder=3)
            txt = f"{e['est']:+.3f} SD  [{e['ci_low']:+.3f}, {e['ci_high']:+.3f}]"
            x_txt = e["ci_high"] + 0.016
        else:
            # Hollow marker = SE not published in primary PDF
            ax.scatter([e["est"]], [i], facecolor="white", edgecolor=col, marker=mkr, s=82, linewidth=2.0, zorder=3)
            sig_note = "ns" if e["sig"] == "ns" else e["sig"]
            txt = f"{e['est']:+.3f} SD ({sig_note}, SE not pub.)"
            x_txt = e["est"] + 0.018

        # Keep rightmost labels cleanly inside axes with white halo for readability
        ha = "left"
        if e["ci_high"] is not None and e["ci_high"] > 0.35:
            x_txt = e["ci_low"] - 0.016
            ha = "right"
        elif e["se"] is None and e["est"] < -0.06:
            x_txt = e["est"] - 0.018
            ha = "right"
        ax.text(
            x_txt, i, txt, va="center", ha=ha, fontsize=7.8, color=C_DARK,
            fontweight="semibold" if e["est"] < -0.05 or e["est"] > 0.1 else "normal",
            bbox=dict(boxstyle="square,pad=0.12", facecolor="white", edgecolor="none", alpha=0.88),
            zorder=5,
        )

    # Heterogeneity summary (verified SE rows only) — placed cleanly BELOW plot axes
    se_entries = [e for e in entries if e["se"] is not None]
    q_val, df_val, i2_val, mu_fe = compute_i2([e["est"] for e in se_entries], [e["se"] for e in se_entries])
    n_neg = sum(1 for e in entries if e["est"] < 0 and e["sig"] not in ("ns",))
    n_null = sum(1 for e in entries if e["sig"] == "ns")
    n_pos = sum(1 for e in entries if e["est"] > 0 and e["sig"] not in ("ns",))

    box_text = (
        f"Verified Primary-PDF Summary (n = {len(entries)}):   "
        f"Sig. negative: {n_neg}/{len(entries)}   |   Null (ns): {n_null}/{len(entries)}   |   Sig. positive: {n_pos}/{len(entries)}   "
        f"||   SE-verified subset (n = {len(se_entries)}): Cochran's Q = {q_val:.1f} (df = {df_val}), I² = {i2_val:.1f}%\n"
        f"Note: Extreme I² reflects true heterogeneity across closure drivers and receiving-school quality upgrades; pooling into a single grand mean would be misleading."
    )
    fig.text(
        0.5, 0.018, box_text,
        ha="center", va="bottom",
        fontsize=7.55, color="#1E293B", linespacing=1.4,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=0.9),
    )

    ax.text(sps_base - 0.008, len(entries) - 0.44, "SPS Base\n−0.075", ha="right", va="bottom", fontsize=6.9, color="#92400E",
            bbox=dict(boxstyle="square,pad=0.08", facecolor="white", edgecolor="none", alpha=0.85))
    ax.text(sps_steelman + 0.032, len(entries) - 0.44, "Steelman\n−0.025", ha="left", va="bottom", fontsize=6.9, color="#92400E",
            bbox=dict(boxstyle="square,pad=0.08", facecolor="white", edgecolor="none", alpha=0.85))

    ax.set_yticks(y_pos)
    ax.set_yticklabels([e["label"] for e in entries], fontsize=8.6, color=C_DARK)
    ax.set_xlim(-0.62, 0.56)
    ax.set_ylim(-0.7, len(entries) + 0.35)
    ax.set_xlabel("Estimated Effect on Displaced Student Test Scores (Standard Deviations, SD)", fontsize=9.8, fontweight="bold", color=C_DARK)
    fig.suptitle("Short-Run Displaced Student Test Scores Across K–12 Closure Studies", fontsize=12.8, fontweight="bold", color=C_DARK, y=0.975)
    fig.text(
        0.5, 0.922,
        "Verified primary-PDF estimates only; bars show 95% CIs where SEs are published († hollow marker = SE omitted in primary report). Not plotted (paywalled): Brummet (2014), Engberg (2012), Bifulco & Schwegman (2020).",
        ha="center", fontsize=7.75, color=C_SLATE,
    )
    ax.grid(axis="x", zorder=0)

    legend_handles = [
        Line2D([0], [0], marker="o", color=C_BLUE, lw=2.0, markersize=7.5, label="Declining enrollment / fiscal"),
        Line2D([0], [0], marker="^", color=C_PURPLE, lw=2.0, markersize=7.5, label="Mixed (enrollment + perf.)"),
        Line2D([0], [0], marker="s", color=C_ORANGE, lw=2.0, markersize=7.5, label="Low-performance accountability"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="white", markeredgecolor=C_BLUE, markeredgewidth=1.8, markersize=7.5, label="† SE not published (no CI drawn)"),
        mpatches.Patch(facecolor="#FEF3C7", edgecolor=C_AMBER, linestyle=":", label="SPS Y1 Band: Base −0.075 to Steelman −0.025 SD"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", fontsize=7.5, frameon=True, facecolor="white", edgecolor="#CBD5E1")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout(rect=[0, 0.085, 1, 0.905])
    save_both(fig, "lit-forest-short-run-sd")


def plot_2_event_study_overlay(rows: list[dict[str, str]]) -> None:
    """Dynamic event-study overlay: Fade-Out vs. Persistence (t = -1 to +3)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.4), dpi=200, sharey=True)

    # Extract series helper (displaced students ONLY!)
    def get_series(sid: str, dom: str) -> tuple[list[float], list[float], list[float | None]]:
        sub = [
            r for r in rows
            if r["study_id"] == sid and r["outcome_domain"] == dom and r["group"] == "displaced"
        ]
        sub.sort(key=lambda r: float(r["event_time"]))
        xs = [float(r["event_time"]) for r in sub]
        ys = [float(r["estimate"]) for r in sub]
        ses = [to_float(r["se"]) for r in sub]
        return xs, ys, ses

    # Chicago NWEA (Gordon et al. 2018) — t=-1 is Spring vs Fall 2012-13, t=0..+3 are Y1..Y4 post
    cx_m, cy_m, _ = get_series("gordon2018", "math_nwea")
    cx_r, cy_r, _ = get_series("gordon2018", "reading_nwea")

    # Texas Event Study (Kim 2024 Fig. 2) — t=-1 omitted ref (0), t=0..+3 are Y1..Y4 post
    kx_m, ky_m, _ = get_series("kim2024", "math_es")
    kx_r, ky_r, _ = get_series("kim2024", "reading_es")

    # Ohio Big Eight District (Carlson & Lavertu 2015 Table A1) — ref=0 at t=-1, t=0..+2 are Y1..Y3
    ox_m, oy_m, ose_m = get_series("carlson2015_d", "math")
    ox_r, oy_r, ose_r = get_series("carlson2015_d", "reading")
    ox_m, oy_m, ose_m = [-1.0] + ox_m, [0.0] + oy_m, [0.0] + ose_m
    ox_r, oy_r, ose_r = [-1.0] + ox_r, [0.0] + oy_r, [0.0] + ose_r

    # SPS model Base & Steelman decay paths (Y1..Y4 = t=0..+3; note Y0 not modeled in base)
    wts = LIT_PARAMS["mechanisms"]["closure_displacement_shock"]["decay_weights_yr1_to_yr5"][:4]
    sps_t = [0, 1, 2, 3]
    sps_base_y = [-0.075 * w for w in wts]
    sps_steel_y = [-0.025 * w for w in wts]

    for ax, title, c_y, k_y, o_x, o_y, o_se in [
        (ax1, "A. Math Test Scores (SD)", (cx_m, cy_m), (kx_m, ky_m), ox_m, oy_m, ose_m),
        (ax2, "B. Reading / ELA Test Scores (SD)", (cx_r, cy_r), (kx_r, ky_r), ox_r, oy_r, ose_r),
    ]:
        ax.axhline(0.0, color=C_DARK, linewidth=1.0, zorder=1)
        ax.axvline(-0.5, color="#94A3B8", linestyle="--", linewidth=1.0, zorder=1)
        ax.axvspan(-1.3, -0.5, color="#F1F5F9", alpha=0.8, zorder=0)

        # SPS Model decay band
        ax.fill_between(sps_t, sps_base_y, sps_steel_y, color="#FEF3C7", alpha=0.65, zorder=1, label="SPS Model Decay (Base to Steelman)")
        ax.plot(sps_t, sps_base_y, color=C_AMBER, linestyle=":", linewidth=1.5, zorder=2)

        # Chicago 2013
        ax.plot(c_y[0], c_y[1], color=C_RED, marker="o", linewidth=2.3, markersize=6.8, zorder=4,
                label="Chicago 2013 NWEA (Gordon 2018; SE not pub.)")

        # Texas 1998-2015 (Kim 2024 Fig. 2 printed labels)
        ax.plot(k_y[0], k_y[1], color=C_BLUE, marker="D", linewidth=2.3, markersize=6.5, zorder=4,
                label="Texas 1998–2015 (Kim 2024 Fig. 2*)")

        # Ohio Big Eight (Carlson & Lavertu 2015 Table A1 w/ 95% CIs)
        ax.plot(o_x, o_y, color=C_TEAL, marker="^", linewidth=2.1, markersize=6.8, zorder=3,
                label="Ohio Big Eight (Carlson 2015; +0.26 SD Δgrowth)")
        for xi, yi, si in zip(o_x[1:], o_y[1:], o_se[1:]):
            if si is not None and si > 0:
                ax.plot([xi, xi], [yi - 1.96 * si, yi + 1.96 * si], color=C_TEAL, linewidth=1.6, zorder=3)

        # End-point annotations
        ax.annotate(f"{c_y[1][-1]:+.2f}", (c_y[0][-1], c_y[1][-1]), xytext=(6, -3),
                    textcoords="offset points", fontsize=7.6, color=C_RED, fontweight="bold")
        ax.annotate(f"{k_y[1][-1]:+.3f}", (k_y[0][-1], k_y[1][-1]), xytext=(6, 4),
                    textcoords="offset points", fontsize=7.6, color=C_BLUE, fontweight="bold")
        ax.annotate(f"{o_y[-1]:+.3f}", (o_x[-1], o_y[-1]), xytext=(6, 3),
                    textcoords="offset points", fontsize=7.6, color=C_TEAL, fontweight="bold")

        ax.set_xticks([-1, 0, 1, 2, 3])
        ax.set_xticklabels(["t = −1\nFinal / Announce.", "t = 0\nYear 1 Post", "t = +1\nYear 2 Post", "t = +2\nYear 3 Post", "t = +3\nYear 4 Post"], fontsize=8.0)
        ax.set_xlim(-1.32, 3.48)
        ax.set_ylim(-0.165, 0.125)
        ax.set_title(title, fontsize=11.2, fontweight="bold", color=C_DARK, pad=10)
        ax.grid(True, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    ax1.set_ylabel("Effect on Displaced Students (SD)", fontsize=9.8, fontweight="bold", color=C_DARK)
    ax1.text(-0.9, 0.105, "Pre-move\n(closure yr)", ha="center", va="top", fontsize=7.2, color=C_SLATE, style="italic")
    ax1.annotate("Persistent\n4-yr math lag", xy=(3, -0.1081), xytext=(1.75, -0.148),
                 fontsize=7.6, color=C_RED, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=C_RED, lw=0.9))
    ax1.annotate("TX fades out\nby Y3 (+0.010)", xy=(2, 0.010), xytext=(2.05, -0.052),
                 fontsize=7.3, color=C_BLUE, fontweight="semibold",
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#CBD5E1", alpha=0.92, lw=0.6),
                 arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=0.9))

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, fontsize=8.1, frameon=True,
               facecolor="white", edgecolor="#CBD5E1", bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Fade-Out vs. Persistence: Multi-Year Event-Study Trajectories", fontsize=12.8, fontweight="bold", color=C_DARK, y=0.99)
    fig.text(
        0.5, 0.935,
        "Normalized timeline aligns the final/announcement year at t = −1. Note: Kim (2024)* and Carlson (2015) set t = −1 as omitted reference (0.000); Gordon (2018) reports 2012–13 NWEA Spring−Fall drop directly.",
        ha="center", fontsize=7.7, color=C_SLATE,
    )
    fig.tight_layout(rect=[0, 0.08, 1, 0.92])
    save_both(fig, "lit-event-study-overlay")


def plot_3_multi_outcome_matrix() -> None:
    """9 core studies x 8 outcome domains consistency matrix."""
    studies = [
        "Gordon et al. (2018)\nChicago · Enrollment/Fiscal",
        "Kim (2024)\nTexas · 90% Demo/Fiscal",
        "Brummet (2014)‡\nMichigan · Mixed",
        "Engberg et al. (2012)‡\nUrban Dist. · Enrollment",
        "Carlson & Lavertu (2015/16)\nOhio · Mixed / Acct.",
        "Steinberg & MacDonald (2019)‡\nPhiladelphia · Mixed",
        "Bifulco & Schwegman (2020)‡\nNYC · Accountability",
        "Bross, Harris & Liu (2016)\nNOLA / BR · Accountability",
        "Grau, Hojman & Mizala (2018)‡\nChile · Market Exit",
    ]

    cols = [
        "Math\nShort-Run",
        "Reading\nShort-Run",
        "Long-Run\nTest Scores",
        "Receiving\nSpillover",
        "Attendance /\nAbsences",
        "Discipline /\nBehavior",
        "Attainment /\nEarnings",
        "Attrition /\nMobility",
    ]

    # Codes: -1 = Sig. Negative (harm), 0 = Null / Mixed / Cond. on Quality, +1 = Sig. Positive (gain), 2 = Not Studied
    # Cell tuples: (code, short_inline_text)
    grid: list[list[tuple[int, str]]] = [
        # Gordon 2018 (Chicago)
        [(-1, "−0.10* NWEA\n−0.11** ISAT"), (0, "−0.04 ns NWEA\n−0.09** ISAT"), (-1, "Math −0.11*\nRdg −0.04 ns"), (0, "ISAT Rdg −0.08**\nNWEA ns"), (0, "+0.05 ns\n(absences)"), (0, "−0.02 ns\n(susp.)"), (2, "Not\nstudied"), (-1, "Welcoming\n+4.7* pp")],
        # Kim 2024 (Texas)
        [(-1, "−0.033***\n(SE 0.010)"), (-1, "−0.034***\n(SE 0.007)"), (0, "Y3–4:\n+0.01 / −0.00"), (-1, "Raw −0.028\n(no ctrl)§"), (-1, "+0.13* d\n(Y3–4 ns)"), (-1, "+0.63*** d\n(Y3–4, +26%)"), (-1, "HS −1.0 pp**\n−$793/yr***"), (2, "Balance\ntest only")],
        # Brummet 2014 (Michigan) — paywalled abstract
        [(0, "Null avg;\n+low-perf‡"), (0, "Null avg;\n+low-perf‡"), (0, "No persist.\nharm avg‡"), (-1, "Modest neg.\nspillover‡"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied")],
        # Engberg et al. 2012 — paywalled abstract
        [(0, "Neg. unless\n↑VAM‡"), (0, "Neg. unless\n↑VAM‡"), (0, "Cond. on\ndest. VAM‡"), (0, "Null\n(no harm)‡"), (0, "Y1 dip;\nfades Y2‡"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied")],
        # Carlson & Lavertu 2015/2016 (Ohio)
        [(1, "+0.025*** D\n+0.079*** C"), (1, "+0.039*** D\n+0.052*** C"), (1, "Y3: +0.07*** D\n+0.2–0.3 RDD"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied")],
        # Steinberg & MacDonald 2019 (Phila) — Fordham summary
        [(0, "Null avg;\n+if ↑qual.§"), (0, "Null avg;\n+if ↑qual.§"), (2, "Not\nstudied"), (-1, "Y2: −0.04 M\n−0.06 ELA§"), (-1, "↑ w/ dist.\n(dir.)§"), (-1, "OSS +5%\nper mile§"), (2, "Not\nstudied"), (2, "Not\nstudied")],
        # Bifulco & Schwegman 2020 (NYC) — paywalled abstract
        [(0, "−low-perf;\n+high-perf‡"), (0, "Dir. mixed\nby subgroup‡"), (0, "Future high-\nperf +math‡"), (0, "Null\n(no harm)‡"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied")],
        # Bross, Harris & Liu 2016 (NOLA / BR)
        [(0, "+0.35*** NO\n−0.28* BR HS"), (2, "Math focus\n(Table 4)"), (2, "Y2 window\nonly"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied"), (0, "BR −10.9** pp\nNO +23.8*** TM"), (2, "Not\nstudied")],
        # Grau, Hojman & Mizala 2018 (Chile) — abstract range
        [(2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied"), (2, "Not\nstudied"), (-1, "Dropout:\n+1.8–2.5 pp"), (-1, "5th gr ret.:\n+3.9–4.4 pp")],
    ]

    color_map = {
        -1: "#FEE2E2",  # soft red (harm)
        0: "#FEF3C7",   # soft amber (null / mixed / conditional)
        1: "#D1FAE5",   # soft emerald (gain)
        2: "#F1F5F9",   # light slate (not studied)
    }
    text_color_map = {
        -1: "#991B1B",
        0: "#92400E",
        1: "#065F46",
        2: "#64748B",
    }

    fig, ax = plt.subplots(figsize=(13.2, 6.8), dpi=200)
    n_rows, n_cols = len(studies), len(cols)

    for r in range(n_rows):
        for c in range(n_cols):
            code, txt = grid[r][c]
            y = n_rows - 1 - r
            rect = mpatches.FancyBboxPatch(
                (c + 0.04, y + 0.06), 0.92, 0.88,
                boxstyle="round,pad=0.02,rounding_size=0.06",
                facecolor=color_map[code], edgecolor="#CBD5E1", linewidth=0.7,
            )
            ax.add_patch(rect)
            ax.text(c + 0.5, y + 0.5, txt, ha="center", va="center",
                    fontsize=7.35, color=text_color_map[code],
                    fontweight="semibold" if code in (-1, 1) else "normal",
                    linespacing=1.22)

    ax.set_xlim(0, n_cols)
    ax.set_ylim(0, n_rows)
    ax.set_xticks(np.arange(n_cols) + 0.5)
    ax.set_xticklabels(cols, fontsize=8.8, fontweight="bold", color=C_DARK)
    ax.xaxis.tick_top()
    ax.set_yticks(np.arange(n_rows) + 0.5)
    ax.set_yticklabels(list(reversed(studies)), fontsize=8.2, color=C_DARK)
    ax.tick_params(length=0, pad=6)
    for spine in ax.spines.values():
        spine.set_visible(False)

    legend_handles = [
        mpatches.Patch(facecolor="#FEE2E2", edgecolor="#CBD5E1", label="Stat. Sig. Negative (Harm / Cost)"),
        mpatches.Patch(facecolor="#FEF3C7", edgecolor="#CBD5E1", label="Null / Mixed / Conditional on Quality or Site"),
        mpatches.Patch(facecolor="#D1FAE5", edgecolor="#CBD5E1", label="Stat. Sig. Positive (Gain)"),
        mpatches.Patch(facecolor="#F1F5F9", edgecolor="#CBD5E1", label="Not Studied"),
    ]
    fig.legend(handles=legend_handles, loc="lower center", ncol=4, fontsize=8.1,
               frameon=True, facecolor="white", edgecolor="#CBD5E1", bbox_to_anchor=(0.54, 0.015))
    fig.suptitle("Multi-Outcome Consistency Matrix Across 9 Core School-Closure Studies", fontsize=12.8, fontweight="bold", color=C_DARK, y=0.985)
    fig.text(
        0.5, 0.938,
        "‡ Primary regression table paywalled — directional finding verified via peer-reviewed abstract. § Secondary summary (Fordham 2019) or descriptive pre-post (Kim Table A.2; no control group). TM = Test Match (+4.2 pp ns vs. Never Treated).",
        ha="center", fontsize=7.4, color=C_SLATE,
    )
    fig.tight_layout(rect=[0, 0.065, 1, 0.92])
    save_both(fig, "lit-multi-outcome-matrix")


def plot_4_context_panel() -> None:
    """Contextualization Panel: Where does QAE → John Hay sit vs. literature?"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.6), dpi=200, gridspec_kw={"width_ratios": [1.15, 1.0]})

    # Left panel: 2D scatter — Low-income share (x) vs. Receiving − Closed School Quality Gap (y, conceptual/verified proxy)
    ax1.axhline(0.0, color=C_DARK, linewidth=1.1, zorder=1)
    ax1.axhspan(0.0, 0.95, color="#ECFDF5", alpha=0.55, zorder=0)
    ax1.axhspan(-0.55, 0.0, color="#FEF2F2", alpha=0.50, zorder=0)
    ax1.text(0.03, 0.91, "↑ Displaced students move to HIGHER-performing schools\n   (typical accountability-closure upside)",
             transform=ax1.transAxes, fontsize=7.2, color="#065F46", va="top", fontweight="semibold")
    ax1.text(0.03, 0.04, "↓ Displaced students move to LOWER raw-proficiency\n   campus (no 'upgrade' offset; SES confounds raw gap)",
             transform=ax1.transAxes, fontsize=7.2, color="#991B1B", va="bottom", fontweight="semibold")

    # Plotted points: ONLY verified numeric anchors for x (FRPL %) and y (school quality delta in SD where published; raw/approx labeled clearly!)
    pts = [
        # (x_frpl_pct, y_dq_sd, label, color, marker, size, offset)
        (92.0, +0.20, "Bross et al. (2016)\nNOLA Elem. (ΔVAM +0.20–0.28)", C_ORANGE, "s", 140, (-80, -68)),
        (92.0, +0.26, "Carlson & Lavertu (2015)\nOH Big 8 (Δgrowth +0.26 SD)", C_PURPLE, "^", 145, (-148, 38)),
        (74.0, +0.79, "Carlson & Lavertu (2015)\nOH Charters (Δgrowth +0.79 SD)", C_ORANGE, "s", 145, (-148, -36)),
        (63.0, +0.043, "Kim (2024, TX)\nExpected Δscore +0.04 SD", C_BLUE, "o", 150, (-148, -22)),
        (95.0, +0.24, "Gordon et al. (2018, CPS)\nΔISAT +0.24 SD*", C_BLUE, "o", 145, (-136, 4)),
        # QAE -> John Hay: QAE 10.1% FRPL displaced to John Hay 29.8% FRPL (raw SBAC math 78.5% -> 53.4%, -25.1 pp; NO WA VAM published)
        (10.1, -0.32, "QAE → John Hay (SPS)\n10% FRPL · −25 pp raw math**\n(illustrative y; WA VAM unpub.)", C_RED, "*", 360, (14, -4)),
    ]

    for x, y, lbl, col, mkr, sz, (dx, dy) in pts:
        ax1.scatter([x], [y], facecolor="white" if "QAE" in lbl else col,
                    edgecolor=col, marker=mkr, s=sz, linewidth=2.0 if "QAE" in lbl else 1.0, zorder=4)
        ax1.annotate(lbl, (x, y), xytext=(dx, dy), textcoords="offset points",
                     fontsize=7.1, color=C_DARK, fontweight="bold" if "QAE" in lbl else "normal",
                     arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.7) if abs(dx) > 20 else None,
                     bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#CBD5E1", alpha=0.88, lw=0.6))

    ax1.set_xlim(0, 106)
    ax1.set_ylim(-0.55, 0.96)
    ax1.set_xlabel("Displaced School Low-Income / FRPL Share (%)", fontsize=9.3, fontweight="bold", color=C_DARK)
    ax1.set_ylabel("Destination − Origin School Quality (SD units)", fontsize=9.3, fontweight="bold", color=C_DARK)
    ax1.set_title("A. School Context: Poverty Rate vs. Quality Shift", fontsize=10.8, fontweight="bold", color=C_DARK, pad=10)
    ax1.grid(True, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right panel: Compact Annotated Moderator Scorecard (QAE → John Hay vs. Literature)
    ax2.axis("off")
    ax2.set_title("B. Key Implementation Moderators vs. Literature", fontsize=10.8, fontweight="bold", color=C_DARK, pad=10)

    card_rows = [
        ("Receiving Quality\n(Δ Quality)", "Usually +0.04 to +0.79 SD\nin closing-low-perf. studies", "−25 pp raw SBAC math**\n(QAE 78.5% → Hay 53.4%)", "#FEE2E2", "#991B1B"),
        ("Low-Income /\nFRPL Share", "63% (TX), 74–92% (OH),\n92% (NOLA), 95% (Chicago)", "10.1% QAE · 29.8% Hay\n(~21% combined campus)", "#D1FAE5", "#065F46"),
        ("Distance Moved &\nCohort Intactness", "Often dispersed across\nmultiple distant campuses", "~0.6 mi within Queen Anne;\npaired cohort intact", "#D1FAE5", "#065F46"),
        ("Implementation &\nStaffing Stability", "Abrupt closures, layoffs,\n& high turnover (most studies)", "Paired merger · No layoffs\n(8–10%/yr attrition, Y1 co-princ.)", "#FEF3C7", "#92400E"),
        ("Announcement-\nYear Risk", "CPS Y0 −0.11 SD even\nbefore buildings closed", "Proposal Dec '26 → Vote Feb '27\n→ Move Fall '27 (acute window)", "#FEF3C7", "#92400E"),
    ]

    # Headers
    y_top = 0.89
    ax2.text(0.01, y_top + 0.04, "Moderator", fontsize=7.9, fontweight="bold", color=C_DARK, transform=ax2.transAxes)
    ax2.text(0.32, y_top + 0.04, "Literature Typical", fontsize=7.9, fontweight="bold", color=C_DARK, transform=ax2.transAxes)
    ax2.text(0.67, y_top + 0.04, "QAE → John Hay (Risk)", fontsize=7.9, fontweight="bold", color=C_DARK, transform=ax2.transAxes)
    ax2.plot([0, 1], [y_top + 0.02, y_top + 0.02], color="#94A3B8", lw=0.9, transform=ax2.transAxes)

    row_h = 0.162
    for idx, (mod, lit_txt, qae_txt, bg, fg) in enumerate(card_rows):
        yc = y_top - (idx + 0.5) * row_h - 0.01
        rect = mpatches.FancyBboxPatch(
            (0.66, yc - 0.062), 0.33, 0.128,
            boxstyle="round,pad=0.01,rounding_size=0.015",
            facecolor=bg, edgecolor="#CBD5E1", lw=0.7, transform=ax2.transAxes,
        )
        ax2.add_patch(rect)
        ax2.text(0.01, yc, mod, va="center", ha="left", fontsize=7.5, fontweight="bold", color=C_DARK, transform=ax2.transAxes)
        ax2.text(0.32, yc, lit_txt, va="center", ha="left", fontsize=7.1, color=C_SLATE, transform=ax2.transAxes)
        ax2.text(0.825, yc, qae_txt, va="center", ha="center", fontsize=6.65, fontweight="semibold", color=fg, transform=ax2.transAxes)

    fig.suptitle("Where Does QAE → John Hay Sit Relative to Published Closure Studies?", fontsize=12.6, fontweight="bold", color=C_DARK, y=0.985)
    fig.text(
        0.5, 0.012,
        "*Gordon (2018) Table B baseline ISAT gap: welcoming (−0.19 Rdg / −0.18 Math) − closed (−0.40 / −0.45) ≈ +0.24 SD raw. **QAE → John Hay y-position is an illustrative negative anchor (raw SBAC math gap −25.1 pp, not SES-adjusted VAM); OSPI does not publish school-level VAM.",
        ha="center", fontsize=7.3, color=C_SLATE,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.93])
    save_both(fig, "lit-qae-hay-context-panel")


def main() -> None:
    rows = load_rows()
    plot_1_forest_short_run(rows)
    plot_2_event_study_overlay(rows)
    plot_3_multi_outcome_matrix()
    plot_4_context_panel()


if __name__ == "__main__":
    main()
