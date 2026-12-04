#!/usr/bin/env python3
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Tests for hooks.py, config_loader.py, tool_registry.py — lifecycle & registry."""

import os
import unittest

from scripts.hooks import run_hook
from scripts.config_loader import load_config, ConfigError
from scripts.tool_registry import list_tools, tool_schema, invoke_tool, TOOLS


class TestHooks(unittest.TestCase):

    def test_pre_validate_fills_defaults(self):
        r = run_hook("pre_validate", {"intent": "plan"})
        self.assertTrue(r.ok)
        self.assertEqual(r.payload["intent"], "plan")
        self.assertIn("inputs", r.payload)
        self.assertIn("received_at", r.payload)

    def test_guardrail_injects_disclaimer(self):
        payload = {
            "result": {"site": {"bortle_class": 4}},
            "guardrails": {"disclaimer_required": True,
                           "uncertainty_reporting": True,
                           "professional_referral": True},
        }
        r = run_hook("guardrail_check", payload)
        self.assertTrue(r.payload["result"]["safety_and_disclaimer"])

    def test_guardrail_solar_warning(self):
        payload = {
            "result": {"targets": [{"type": "sun", "name": "Sun", "observation_notes": ""}]},
            "guardrails": {"disclaimer_required": True,
                           "uncertainty_reporting": True,
                           "professional_referral": True},
        }
        r = run_hook("guardrail_check", payload)
        notes = r.payload["result"]["targets"][0]["observation_notes"]
        self.assertIn("solar filter", notes.lower())

    def test_post_format_stamps_id(self):
        payload = {"result": {"site": {"bortle_class": 4}}}
        r = run_hook("post_format", payload)
        self.assertTrue(r.payload["result"]["plan_id"].startswith("astro-"))
        self.assertIn("generated_at", r.payload["result"])

    def test_on_fallback_safe_output(self):
        r = run_hook("on_fallback", {"error": "boom"})
        self.assertEqual(r.payload["result"]["status"], "degraded")
        self.assertIn("safety_and_disclaimer", r.payload["result"])


class TestConfig(unittest.TestCase):

    def test_load_default(self):
        cfg = load_config()
        self.assertEqual(cfg.version, "1.0.0")
        self.assertTrue(cfg.features.astrophotography)

    def test_env_override(self):
        os.environ["ASTRO_DEFAULTS__BORTLE_CLASS"] = "3"
        try:
            cfg = load_config()
            self.assertEqual(cfg.defaults.bortle_class, 3)
        finally:
            del os.environ["ASTRO_DEFAULTS__BORTLE_CLASS"]

    def test_env_override_boolean(self):
        os.environ["ASTRO_FEATURES__ASTROPHOTOGRAPHY"] = "no"
        try:
            cfg = load_config()
            self.assertFalse(cfg.features.astrophotography)
        finally:
            del os.environ["ASTRO_FEATURES__ASTROPHOTOGRAPHY"]


class TestToolRegistry(unittest.TestCase):

    def test_list_tools_nonempty(self):
        names = [t["name"] for t in list_tools()]
        self.assertIn("moon_phase", names)
        self.assertIn("bortle_estimator", names)
        self.assertGreaterEqual(len(names), 6)

    def test_schema_has_type(self):
        s = tool_schema("moon_phase")
        self.assertEqual(s["type"], "object")

    def test_invoke_moon_phase(self):
        from datetime import datetime
        r = invoke_tool("moon_phase", {"dt": "2025-01-13T22:00:00"})
        self.assertFalse(r["_fallback"])
        self.assertEqual(r["result"]["phase_name"], "Full Moon")

    def test_invoke_unknown_raises(self):
        with self.assertRaises(KeyError):
            tool_schema("does_not_exist")

    def test_invoke_fallback_on_error(self):
        r = invoke_tool("bortle_estimator", {})  # no signal supplied -> handler raises
        self.assertTrue(r["_fallback"])
        self.assertEqual(r["result"]["status"], "degraded")


if __name__ == "__main__":
    unittest.main()