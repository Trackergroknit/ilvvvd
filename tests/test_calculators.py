#!/usr/bin/env python3
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Tests for magnification_calc.py and exposure_stack_calc.py — optics & SNR math."""

import unittest

from scripts.magnification_calc import (
    magnification, exit_pupil, true_field, useful_magnification_range,
    eyepiece_analysis, telescope_summary,
)
from scripts.exposure_stack_calc import (
    snr_per_sub, snr_after_stacking, subs_for_target_snr, optimal_sub_length,
)


class TestMagnification(unittest.TestCase):

    def test_basic_magnification(self):
        self.assertAlmostEqual(magnification(1200, 12), 100.0)

    def test_exit_pupil(self):
        self.assertAlmostEqual(exit_pupil(200, 100), 2.0)

    def test_true_field(self):
        self.assertAlmostEqual(true_field(60, 100), 0.6)

    def test_useful_range(self):
        r = useful_magnification_range(200, 7.0)
        self.assertAlmostEqual(r["min_useful"], 200 / 7.0, places=1)
        self.assertAlmostEqual(r["max_useful"], 400.0)

    def test_telescope_summary_dawes(self):
        s = telescope_summary(200, 1200)
        self.assertAlmostEqual(s["dawes_limit_arcsec"], 116 / 200, places=3)
        self.assertAlmostEqual(s["rayleigh_limit_arcsec"], 138 / 200, places=3)
        self.assertAlmostEqual(s["focal_ratio"], 6.0)
        # light grasp = (200/7)^2
        self.assertAlmostEqual(s["light_grasp_vs_eye"], (200 / 7) ** 2, places=1)

    def test_eyepiece_exit_pupil_flag(self):
        # A 40mm eyepiece on a 1200mm/203mm scope gives exit pupil > 7mm -> flagged.
        # 56mm on 1200mm -> 21.4x -> exit pupil 203/21.4 = 9.5mm > 7mm eye pupil -> flagged
        out = eyepiece_analysis(203, 1200,
                                [{"focal_length_mm": 56, "apparent_field_degrees": 50}], 7.0)
        self.assertTrue(any("exceeds eye pupil" in f.lower() for f in out[0]["flags"]))

    def test_eyepiece_high_power_flag(self):
        # A 2mm eyepiece on 1200mm gives 600x > 2*203=406 -> empty magnification flag.
        out = eyepiece_analysis(203, 1200,
                                [{"focal_length_mm": 2, "apparent_field_degrees": 60}], 7.0)
        self.assertTrue(any("empty magnification" in f.lower() for f in out[0]["flags"]))


class TestSNR(unittest.TestCase):

    def test_per_sub_sky_limited(self):
        r = snr_per_sub(5, 80, 2.5, 0.01, 60)
        self.assertEqual(r["regime"], "sky-limited")
        # signal=300, sky=4800, noise=sqrt(300+4800+6.25+0.6)~71.46 -> SNR~4.2
        self.assertAlmostEqual(r["snr_per_sub"], 300.0 / 71.4622, places=1)

    def test_stacking_sqrt_n(self):
        per = snr_per_sub(5, 80, 2.5, 0.01, 60)
        stacked = snr_after_stacking(5, 80, 2.5, 0.01, 60, 16)
        # SNR must improve by ~sqrt(16)=4x vs a single sub.
        self.assertAlmostEqual(stacked["stacked_snr"], per["snr_per_sub"] * 4, places=0)

    def test_subs_for_target_snr(self):
        plan = subs_for_target_snr(5, 80, 2.5, 0.01, 60, 50)
        self.assertGreaterEqual(plan["n_subs_required"], 1)
        self.assertGreaterEqual(plan["achieved_snr"], 49.0)

    def test_optimal_sub_length_positive(self):
        o = optimal_sub_length(80, 2.5, 0.01, swamp_factor=5.0)
        self.assertGreater(o["optimal_t_sub_seconds"], 0)

    def test_read_noise_limited_regime(self):
        # Tiny sky, dominant read noise.
        r = snr_per_sub(5, 0.01, 5.0, 0.0, 1)
        self.assertEqual(r["regime"], "read-noise-limited")


if __name__ == "__main__":
    unittest.main()