#!/usr/bin/env python3
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Tests for moon_phase.py — validated against real ephemeris events.

Verified events:
  - Full Moon 2025-01-13 22:27 UTC  -> ~99-100% illumination
  - New Moon  2025-01-29 12:36 UTC  -> ~0% illumination
Run: python -m unittest tests.test_moon_phase
"""

import unittest
from datetime import datetime, timezone

from scripts.moon_phase import moon_phase, is_dark_sky_window, SYNODIC_MONTH


class TestMoonPhase(unittest.TestCase):

    def test_full_moon_2025_01_13(self):
        info = moon_phase(datetime(2025, 1, 13, 22, 0, tzinfo=timezone.utc))
        self.assertGreater(info["illumination_percent"], 98.0)
        self.assertEqual(info["phase_name"], "Full Moon")

    def test_new_moon_2025_01_29(self):
        info = moon_phase(datetime(2025, 1, 29, 12, 0, tzinfo=timezone.utc))
        self.assertLess(info["illumination_percent"], 2.0)
        self.assertEqual(info["phase_name"], "New Moon")

    def test_illumination_bounds(self):
        for month in range(1, 13):
            info = moon_phase(datetime(2025, month, 15, 0, 0, tzinfo=timezone.utc))
            self.assertGreaterEqual(info["illumination_percent"], 0.0)
            self.assertLessEqual(info["illumination_percent"], 100.0)

    def test_phase_name_set(self):
        names = {"New Moon", "Waxing Crescent", "First Quarter", "Waxing Gibbous",
                 "Full Moon", "Waning Gibbous", "Last Quarter", "Waning Crescent"}
        seen = {moon_phase(datetime(2025, m, 1, 0, 0, tzinfo=timezone.utc))["phase_name"]
                for m in range(1, 13)}
        self.assertTrue(names.issuperset(seen))

    def test_age_within_synodic_month(self):
        info = moon_phase(datetime(2026, 8, 10, 21, 0, tzinfo=timezone.utc))
        self.assertGreaterEqual(info["age_days"], 0.0)
        self.assertLess(info["age_days"], SYNODIC_MONTH)
        self.assertLess(info["next_new_moon_days"], SYNODIC_MONTH + 0.1)

    def test_naive_datetime_treated_as_utc(self):
        a = moon_phase(datetime(2026, 8, 10, 21, 0))
        b = moon_phase(datetime(2026, 8, 10, 21, 0, tzinfo=timezone.utc))
        self.assertEqual(a["illumination_percent"], b["illumination_percent"])

    def test_dark_sky_window(self):
        # A new-moon night is dark-sky friendly at the default 30% threshold.
        info = is_dark_sky_window(datetime(2025, 1, 29, 12, 0, tzinfo=timezone.utc), 30.0)
        self.assertTrue(info["dark_sky_friendly"])

    def test_full_moon_not_dark_sky(self):
        info = is_dark_sky_window(datetime(2025, 1, 13, 22, 0, tzinfo=timezone.utc), 30.0)
        self.assertFalse(info["dark_sky_friendly"])


if __name__ == "__main__":
    unittest.main()