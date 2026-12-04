#!/usr/bin/env python3
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Integration tests: observation_plan_generator + log_formatter end-to-end."""

import json
import unittest
from pathlib import Path

from scripts.observation_plan_generator import generate_plan
from scripts.log_formatter import build_log, render_markdown

_SKILL_ROOT = Path(__file__).resolve().parent.parent


def _sample_request():
    return {
        "date": "2026-08-11T04:00:00",
        "observer": {"latitude": 40.0, "longitude": -105.0,
                     "timezone": "America/Denver", "experience_level": "intermediate"},
        "site": {"bortle_class": 4},
        "conditions": {"seeing": "III", "transparency": "good"},
        "targets": [
            {"name": "M57", "type": "planetary_nebula", "ra_hours": 18.8836,
             "dec_degrees": 33.0292, "apparent_magnitude": 8.8},
            {"name": "M13", "type": "globular_cluster", "ra_hours": 16.6946,
             "dec_degrees": 36.4603, "apparent_magnitude": 5.8},
        ],
        "equipment": {"telescope": {"optical_type": "reflector", "aperture_mm": 203,
                                    "focal_length_mm": 1200, "mount_type": "dobsonian"}},
    }


class TestPlanGenerator(unittest.TestCase):

    def test_plan_structure_and_validation(self):
        plan = generate_plan(_sample_request())
        self.assertIn("plan_id", plan)
        self.assertEqual(plan["conditions"]["seeing_scale"], "III")
        self.assertEqual(plan["site"]["bortle_class"], 4)
        self.assertGreaterEqual(len(plan["targets"]), 2)
        self.assertTrue(plan["safety_and_disclaimer"])
        # Targets are ranked 1..N and carry max altitude.
        ranks = [t["rank"] for t in plan["targets"]]
        self.assertEqual(sorted(ranks), list(range(1, len(ranks) + 1)))
        for t in plan["targets"]:
            self.assertIn("max_altitude_degrees", t)
            self.assertIn("best_observing_window", t)
        # Schema validation reported.
        self.assertIn("meta", plan)
        self.assertIn("validation", plan["meta"])

    def test_plan_timeline_has_bookends(self):
        plan = generate_plan(_sample_request())
        activities = [e["activity"] for e in plan["timeline"]]
        self.assertTrue(any("twilight" in a.lower() or "dark adaptation" in a.lower()
                            for a in activities))
        self.assertTrue(any("log" in a.lower() for a in activities))

    def test_moon_phase_in_plan(self):
        plan = generate_plan(_sample_request())
        self.assertIn(plan["conditions"]["moon_phase"]["phase_name"],
                      {"New Moon", "Waxing Crescent", "First Quarter", "Waxing Gibbous",
                       "Full Moon", "Waning Gibbous", "Last Quarter", "Waning Crescent"})
        self.assertGreaterEqual(plan["conditions"]["moon_phase"]["illumination_percent"], 0)


class TestLogFormatter(unittest.TestCase):

    def _entry(self):
        return {
            "date": "2026-08-11",
            "observer": {"name": "Tester", "experience_level": "intermediate"},
            "site": {"name": "Backyard", "latitude": 40.0, "longitude": -105.0,
                     "bortle_class": 5},
            "conditions": {"seeing_scale": "III", "transparency": "good"},
            "observations": [
                {"target": "M13", "type": "globular_cluster", "time_local": "22:30",
                 "description": "resolved", "rating": 4}
            ],
            "notes": "good night",
        }

    def test_build_log_valid(self):
        log = build_log(self._entry())
        self.assertEqual(log["date"], "2026-08-11")
        self.assertTrue(log["safety_and_disclaimer"])
        self.assertTrue(log["_validation"]["valid"])

    def test_render_markdown(self):
        log = build_log(self._entry())
        md = render_markdown(log)
        self.assertIn("# Observation Log", md)
        self.assertIn("M13", md)
        self.assertIn("Bortle 5", md)


if __name__ == "__main__":
    unittest.main()