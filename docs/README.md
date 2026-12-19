# seattle-school-mergers — Internal Documentation

> Quantitative Dual-Ledger analysis of Seattle Public Schools' 2027–28 proposed school mergers (10 groupings / 21 schools), with flagship deep-dive on Queen Anne Elementary (QAE) and John Hay Elementary.
> Version: 0.2.0 (Includes Superintendent Q&A updates, plain-English definitions of `SD/year` & Steelmanning, and the Skeptic's Assumption Ladder)

## Analysis Suite

| Order | Document | Description | Updated |
| :--: | :-- | :-- | :-- |
| 0 | [Board & Community Brief (2-Page + Script)](./board-brief-qae-to-john-hay.md) | Plain-English, jargon-free 2-page Board Brief, 5-criteria scorecard, and 2-minute spoken testimony script for Jan 9 | 2026-12-18 |
| 1 | [Executive Summary & Verdict](./executive-summary.md) | Headline Dual-Ledger scorecard, Steelman vs. Base verdict, and 5 binding board-vote conditions | 2026-12-07 |
| 2 | [Context & Analytical Framework](./context-and-framework.md) | Verified SPS 2027–28 merger timeline, 10 groupings, Dec 7 QAE/John Hay baseline, and model design | 2026-12-07 |
| 3 | [Literature Meta-Analysis](./literature-meta-analysis.md) | Peer-reviewed causal effect sizes (split classes, singletons/PLCs, closure displacement, SpEd size, K–8) | 2026-12-07 |
| 3.5 | [Closure Literature Review (9 Studies + Fiscal)](./closure-literature-review.md) | Verified synthesis of Chicago, Texas, MI, OH, Phila, NYC, NOLA/BR, Chile + Pearman (2026) CA fiscal study & 4 Python plots | 2026-12-18 |
| 4 | [QAE & John Hay Deep-Dive](./qae-john-hay-deep-dive.md) | 3-scenario matrix (`Status Quo`, `Merge at QAE`, `Merge at John Hay`), per-pupil FTEs, WSS Year 2 cliff & fiscal ledger | 2026-12-07 |
| 5 | [Narrow-Group Equity & Break-Even Frontiers](./narrow-group-equity-and-breakeven.md) | 5-cohort disaggregated equity matrix, site-choice trade-offs, and backward-solved break-even thresholds | 2026-12-07 |
| 6 | [Districtwide Aggregate Model (10 Groupings)](./districtwide-aggregate-model.md) | Aggregate and grouping-by-grouping results across all 21 schools (`4,604` modeled students) using live OSPI 2025–26 data | 2026-12-07 |
| 7 | [Methodology & Data Sources](./methodology-and-data-sources.md) | Mathematical specification, reproducible pipeline, OSPI/SPS provenance, unit-test verification, and limitations | 2026-12-07 |

## Visual Assets (`docs/assets/`)

- `qae-john-hay-academic-trajectories.png` — 5-year cumulative academic trajectories & Monte Carlo bounds
- `qae-negative-drivers-and-assumption-ladder.png` — Merge-at-QAE negative driver waterfall & Skeptic's Assumption Ladder (v0.2.0)
- `narrow-group-equity-matrix.png` — 5-cohort disaggregated impact across QAE vs. John Hay site choices
- `year2-attrition-cliff-sensitivity.png` — WSS Year 2 split-return & AP cliffs + 5-year net fiscal savings
- `districtwide-10-groupings-comparison.png` — All 10 groupings (Base vs. Steelman vs. SpEd cohort)
- `breakeven-decision-frontiers.png` — 2D break-even decision heatmaps (Attrition % vs. Split-Class Gain)
- `lit-forest-short-run-sd.{png,svg}` — Forest plot of verified short-run displaced test scores vs. SPS model band
- `lit-event-study-overlay.{png,svg}` — Multi-year event-study overlay (Chicago vs. Texas vs. Ohio Big Eight)
- `lit-multi-outcome-matrix.{png,svg}` — 9 core studies × 8 outcome domains consistency matrix
- `lit-qae-hay-context-panel.{png,svg}` — QAE → John Hay vs. literature moderators scorecard

---

### Conventions

- Every document carries YAML frontmatter (`title`, `order`) and a `<!-- ⚠️ SOURCE-VERIFIED -->` guard header.
- Currency amounts escape dollar signs (`\$`) for clean Markdown/KaTeX rendering.
- Compiled HTML preview generated via `.agents/skills/html-renderer/docs/scripts/render.js`.

_Updated: 2026-12-07 | v0.1.0_
