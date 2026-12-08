#!/usr/bin/env python3
"""
Unit tests for the Dual-Ledger SPS School Merger Quantitative Impact Model.
Runnable via `python3 -m unittest discover -s tests -p "test-*.py" -v` or `pytest`.
"""

import importlib.util
import json
import pathlib
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SCRIPTS_DIR = BASE_DIR / "scripts"


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


acad = _load("academic_model", "academic-model.py")
oper = _load("operational_model", "operational-model.py")
brke = _load("breakeven_solver", "breakeven-solver.py")


class TestDualLedgerModels(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.lit = acad.load_literature()
        cls.wss = oper.load_wss()
        cls.baseline = json.loads((DATA_DIR / "baseline-dec7-sps.json").read_text(encoding="utf-8"))
        cls.schools21 = json.loads((DATA_DIR / "sps-schools-21.json").read_text(encoding="utf-8"))
        g1 = cls.schools21["groupings"][0]["schools"]
        cls.jh = next(s for s in g1 if "John Hay" in s["ospi_name"])
        cls.qae = next(s for s in g1 if "Queen Anne" in s["ospi_name"])

    def test_21_schools_complete_and_conserved(self) -> None:
        all_schools = [s for g in self.schools21["groupings"] for s in g["schools"]]
        self.assertEqual(len(all_schools), 21)
        self.assertEqual(len(self.schools21["groupings"]), 10)
        for s in all_schools:
            self.assertGreater(s["demographics"]["all_students_ospi_2025_26"], 0)
            self.assertIsNotNone(s["demographics"]["sped_pct"])

    def test_dec7_exact_per_pupil_ratios(self) -> None:
        """Pin exact Dec 7 QAE/John Hay ratios cited in analytical brief."""
        lb = oper.evaluate_qae_john_hay_ledger_b(self.qae, self.jh, self.baseline, self.wss, "qae", 0.0)
        ratios = lb["specialist_ratios"]
        # QAE Librarian: 186 / 0.9 = 206.7 -> Merged Year 1: 402 / 1.4 = 287.1
        self.assertAlmostEqual(ratios["qae_year0"]["librarian"], 206.7, places=1)
        self.assertAlmostEqual(ratios["merged_year1_sps_handout"]["librarian"], 287.1, places=1)
        # John Hay Music: 216 / 0.5 = 432.0 -> Merged Year 1: 402 / 0.5 = 804.0 (halves access)
        self.assertAlmostEqual(ratios["john_hay_year0"]["music"], 432.0, places=1)
        self.assertAlmostEqual(ratios["merged_year1_sps_handout"]["music"], 804.0, places=1)

    def test_qae_vs_john_hay_lunch_waves(self) -> None:
        lb_qae = oper.evaluate_qae_john_hay_ledger_b(self.qae, self.jh, self.baseline, self.wss, "qae", 0.0)
        lb_jh = oper.evaluate_qae_john_hay_ledger_b(self.qae, self.jh, self.baseline, self.wss, "john_hay", 0.0)
        # 402 students in 100-seat QAE lunchroom requires 5 waves (402/100 = 4.02 -> ceil = 5);
        # in 175-seat John Hay lunchroom requires 3 waves.
        self.assertGreaterEqual(lb_qae["facilities_and_childcare"]["lunch_waves_required"], 4)
        self.assertLess(
            lb_jh["facilities_and_childcare"]["lunch_waves_required"],
            lb_qae["facilities_and_childcare"]["lunch_waves_required"],
        )
        self.assertTrue(lb_qae["facilities_and_childcare"]["lunch_before_11am_flag"])
        self.assertGreater(
            lb_jh["facilities_and_childcare"]["outdoor_play_sqft_per_student"],
            lb_qae["facilities_and_childcare"]["outdoor_play_sqft_per_student"] * 1.8,
        )

    def test_attrition_monotonicity_wss_and_fiscal(self) -> None:
        """Higher attrition must monotonically decrease enrollment/fiscal and non-decrease Year 2 splits."""
        enrollments = []
        fiscals = []
        splits = []
        for a in [0.0, 0.05, 0.10, 0.15, 0.20]:
            lb = oper.evaluate_qae_john_hay_ledger_b(self.qae, self.jh, self.baseline, self.wss, "qae", a)
            enrollments.append(lb["realized_enrollment_k5"])
            fiscals.append(lb["fiscal_5yr"]["net_5yr_fiscal_savings_usd"])
            splits.append(lb["wss_year2_cliff"]["year2_split_classrooms"])
        # Calibrated to Dec 7 SPS handout: 0 splits at 0% attrition (402 students)
        self.assertEqual(splits[0], 0)
        self.assertGreater(splits[-1], 0)
        for i in range(len(enrollments) - 1):
            self.assertGreater(enrollments[i], enrollments[i + 1])
            self.assertGreater(fiscals[i], fiscals[i + 1])
            self.assertLessEqual(splits[i], splits[i + 1])

    def test_status_quo_is_zero_baseline(self) -> None:
        cfg = acad.MergerAcademicConfig(
            scenario_name="status_quo",
            receiving_school=self.qae,
            displaced_schools=[self.jh],
        )
        res = acad.simulate_academic_scenario(cfg, self.lit, n_draws=500, seed=42)
        self.assertEqual(res["base"]["aggregate_cumulative_5yr_sd"], 0.0)
        self.assertEqual(res["steelman"]["aggregate_cumulative_5yr_sd"], 0.0)

    def test_monte_carlo_seed_determinism_and_steelman_bound(self) -> None:
        cfg = acad.MergerAcademicConfig(
            scenario_name="merge_at_qae",
            receiving_school=self.qae,
            displaced_schools=[self.jh],
            attrition_rate=0.10,
            pbl_retention_rate=0.55,
            splits_return_in_year2_share=0.25,
        )
        r1 = acad.simulate_academic_scenario(cfg, self.lit, n_draws=2000, seed=12345)
        r2 = acad.simulate_academic_scenario(cfg, self.lit, n_draws=2000, seed=12345)
        self.assertEqual(r1["monte_carlo"]["p50_5yr_sd"], r2["monte_carlo"]["p50_5yr_sd"])
        self.assertEqual(r1["monte_carlo"]["prob_net_positive"], r2["monte_carlo"]["prob_net_positive"])
        # Steelman must strictly exceed Base and P10 <= P50 <= P90
        self.assertGreater(r1["steelman"]["aggregate_cumulative_5yr_sd"], r1["base"]["aggregate_cumulative_5yr_sd"])
        self.assertLessEqual(r1["monte_carlo"]["p10_5yr_sd"], r1["monte_carlo"]["p50_5yr_sd"])
        self.assertLessEqual(r1["monte_carlo"]["p50_5yr_sd"], r1["monte_carlo"]["p90_5yr_sd"])

    def test_displaced_vs_receiving_asymmetry_and_sped_drag(self) -> None:
        """Site choice must flip which vulnerable cohorts bear the larger negative shock."""
        cfg_qae = acad.MergerAcademicConfig(
            scenario_name="merge_at_qae",
            receiving_school=self.qae,
            displaced_schools=[self.jh],
            attrition_rate=0.10,
            pbl_retention_rate=0.60,
        )
        cfg_jh = acad.MergerAcademicConfig(
            scenario_name="merge_at_john_hay",
            receiving_school=self.jh,
            displaced_schools=[self.qae],
            attrition_rate=0.10,
            pbl_retention_rate=0.45,
        )
        r_qae = acad.simulate_academic_scenario(cfg_qae, self.lit, n_draws=1000, seed=7)
        r_jh = acad.simulate_academic_scenario(cfg_jh, self.lit, n_draws=1000, seed=7)
        # Low-income/McKinney-Vento/ELL cohort suffers much more if John Hay closes (merge_at_qae)
        self.assertLess(
            r_qae["base"]["cohorts"]["low_income_mckinney_ell"]["cumulative_5yr_sd"],
            r_jh["base"]["cohorts"]["low_income_mckinney_ell"]["cumulative_5yr_sd"],
        )
        # SpEd school-size drag must be negative in both mergers
        self.assertLess(r_qae["base"]["components_5yr_sd"]["sped_school_size_drag"], 0.0)
        self.assertLess(r_jh["base"]["components_5yr_sd"]["sped_school_size_drag"], 0.0)

    def test_breakeven_solver_returns_valid_thresholds(self) -> None:
        be_qae = brke.solve_qae_john_hay_breakevens(self.qae, self.jh, self.baseline, self.lit, self.wss, "qae")
        self.assertIsNotNone(be_qae["wss_cliff_attrition_thresholds"]["split_classes_return_at_attrition_pct"])
        self.assertGreater(be_qae["academic_breakeven_split_gain_sd_at_10pct_attrition"], 0.0)

    def test_community_library_lease_improves_fiscal_savings(self) -> None:
        lb = oper.evaluate_qae_john_hay_ledger_b(self.qae, self.jh, self.baseline, self.wss, "qae", 0.10)
        f = lb["fiscal_5yr"]
        self.assertEqual(f["five_yr_community_lease_revenue_usd"], 1000000)
        self.assertEqual(
            f["net_5yr_fiscal_savings_with_lease_usd"],
            f["net_5yr_fiscal_savings_usd"] + 1000000,
        )


if __name__ == "__main__":
    unittest.main()
