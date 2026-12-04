#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Tests for bortle_estimator.py and seeing_estimator.py — scale fidelity."""

import unittest

from scripts.bortle_estimator import estimate_bortle, bortle_reference
from scripts.seeing_estimator import (
    estimate_seeing, antoniadi_to_pickering, pickering_to_antoniadi, from_fwhm,
)


class TestBortle(unittest.TestCase):

    def test_nelm_mappings(self):
        self.assertEqual(estimate_bortle(nelm=7.8)["bortle_class"], 1)
        self.assertEqual(estimate_bortle(nelm=6.5)["bortle_class"], 4)
        self.assertEqual(estimate_bortle(nelm=5.0)["bortle_class"], 7)
        self.assertEqual(estimate_bortle(nelm=4.0)["bortle_class"], 9)

    def test_mpsas_mapping(self):
        self.assertEqual(estimate_bortle(mpsas=22.0)["bortle_class"], 1)
        self.assertEqual(estimate_bortle(mpsas=21.0)["bortle_class"], 5)

    def test_pop_density_proxy(self):
        rural = estimate_bortle(population_density_per_km2=20)
        city = estimate_bortle(population_density_per_km2=8000)
        self.assertLess(rural["bortle_class"], city["bortle_class"])

    def test_deep_sky_favorability(self):
        self.assertTrue(estimate_bortle(nelm=7.0)["deep_sky_favorable"])
        self.assertFalse(estimate_bortle(nelm=4.5)["deep_sky_favorable"])

    def test_requires_signal(self):
        with self.assertRaises(ValueError):
            estimate_bortle()

    def test_reference_table_complete(self):
        table = bortle_reference()
        self.assertEqual([e["class"] for e in table], list(range(1, 10)))


class TestSeeing(unittest.TestCase):

    def test_antoniadi_pickering_roundtrip(self):
        for ant in ["I", "II", "III", "IV", "V"]:
            pick = antoniadi_to_pickering(ant)
            self.assertEqual(pickering_to_antoniadi(pick), ant)

    def test_fwhm_mapping(self):
        self.assertEqual(from_fwhm(0.8), "I")
        self.assertEqual(from_fwhm(1.5), "II")
        self.assertEqual(from_fwhm(2.5), "III")
        self.assertEqual(from_fwhm(4.0), "IV")
        self.assertEqual(from_fwhm(8.0), "V")

    def test_description_inference(self):
        self.assertEqual(estimate_seeing(description="perfect steady image")["antoniadi_class"], "I")
        self.assertEqual(estimate_seeing(description="stars twinkling strongly")["antoniadi_class"], "IV")

    def test_explicit_antoniadi(self):
        r = estimate_seeing(antoniadi="III")
        self.assertEqual(r["antoniadi_class"], "III")
        self.assertIn(r["pickering_class"], range(1, 11))

    def test_invalid_antoniadi_raises(self):
        with self.assertRaises(ValueError):
            estimate_seeing(antoniadi="VII")

    def test_no_input_raises(self):
        with self.assertRaises(ValueError):
            estimate_seeing()


if __name__ == "__main__":
    unittest.main()