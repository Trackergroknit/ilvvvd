#!/usr/bin/env python3
"""Tests for target_visibility.py — coordinate geometry validated against known stars.

Verified max-altitude cases (max_alt = 90 - |lat - dec| at upper culmination):
  Vega    (RA 18.6156h, Dec 38.78deg)  from lat 40 -> ~88.78deg, not circumpolar
  Sirius  (RA 6.7525h, Dec -16.7167deg) from lat 40 -> ~33.28deg, not circumpolar
  Polaris (RA 2.5302h, Dec 89.264deg)  from lat 40 -> ~40.74deg, circumpolar
Run: python -m unittest tests.test_target_visibility
"""

import unittest
from datetime import datetime, timezone

from scripts.target_visibility import (
    equatorial_to_horizontal, greenwich_mean_sidereal_time_deg,
    local_sidereal_time_deg, meridian_transit_max_altitude,
    target_visibility,
)


class TestSiderealTime(unittest.TestCase):

    def test_gmst_in_range_and_increasing(self):
        d1 = datetime(2026, 8, 10, 0, 0, tzinfo=timezone.utc)
        d2 = datetime(2026, 8, 10, 6, 0, tzinfo=timezone.utc)
        g1 = greenwich_mean_sidereal_time_deg(d1)
        g2 = greenwich_mean_sidereal_time_deg(d2)
        for g in (g1, g2):
            self.assertGreaterEqual(g, 0.0)
            self.assertLess(g, 360.0)
        # GMST advances ~1.0027 * 15 deg/hour; over 6h ~90.25 deg, modulo 360.
        delta = (g2 - g1) % 360.0
        self.assertAlmostEqual(delta, 90.25, places=0)

    def test_lst_adds_longitude(self):
        d = datetime(2026, 8, 10, 0, 0, tzinfo=timezone.utc)
        gmst = greenwich_mean_sidereal_time_deg(d)
        lst = local_sidereal_time_deg(d, 30.0)
        self.assertAlmostEqual(lst, (gmst + 30.0) % 360.0, places=6)


class TestMaxAltitude(unittest.TestCase):

    def test_zenith_object(self):
        # Object at the zenith: dec == lat -> max alt 90.
        self.assertAlmostEqual(meridian_transit_max_altitude(40.0, 40.0), 90.0, places=6)

    def test_vega(self):
        self.assertAlmostEqual(meridian_transit_max_altitude(40.0, 38.78), 88.78, places=4)

    def test_sirius(self):
        self.assertAlmostEqual(meridian_transit_max_altitude(40.0, -16.7167), 33.283, places=3)

    def test_polaris(self):
        self.assertAlmostEqual(meridian_transit_max_altitude(40.0, 89.264), 40.736, places=3)


class TestHorizontalConversion(unittest.TestCase):

    def test_at_transit_altitude_is_max(self):
        # When LST == RA, hour angle is 0 -> altitude equals max altitude.
        ra_deg = 18.6156 * 15.0  # Vega
        dec = 38.78
        lat = 40.0
        alt, az = equatorial_to_horizontal(ra_deg, dec, lat, ra_deg)
        self.assertAlmostEqual(alt, meridian_transit_max_altitude(lat, dec), places=3)
        # At transit azimuth is due south (180) for a northern observer and dec<lat.
        self.assertAlmostEqual(az, 180.0, places=1)

    def test_below_horizon_for_unobservable_southern_object(self):
        # Alpha Centauri (Dec -60.8) from lat 40 never rises high; at transit ~ -10.8.
        ra_deg = 14.658 * 15.0
        alt, _ = equatorial_to_horizontal(ra_deg, -60.8, 40.0, ra_deg)
        self.assertLess(alt, 0.0)


class TestTargetVisibilityReport(unittest.TestCase):

    def test_vega_report(self):
        rep = target_visibility(18.6156, 38.78, 40.0, -105.0,
                                datetime(2026, 8, 10, 8, 0, tzinfo=timezone.utc))
        self.assertAlmostEqual(rep["max_altitude_degrees"], 88.78, places=1)
        self.assertFalse(rep["circumpolar"])
        self.assertIn("altitude_degrees", rep)
        self.assertIn("azimuth_degrees", rep)

    def test_polaris_circumpolar(self):
        rep = target_visibility(2.5302, 89.264, 40.0, -105.0,
                                datetime(2026, 8, 10, 8, 0, tzinfo=timezone.utc))
        self.assertTrue(rep["circumpolar"])
        self.assertAlmostEqual(rep["max_altitude_degrees"], 40.736, places=1)

    def test_min_altitude_gate(self):
        rep = target_visibility(18.6156, 38.78, 40.0, -105.0,
                                datetime(2026, 8, 10, 8, 0, tzinfo=timezone.utc),
                                min_altitude=95.0)
        self.assertFalse(rep["observable"])


if __name__ == "__main__":
    unittest.main()