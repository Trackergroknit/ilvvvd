#!/usr/bin/env python3
"""End-to-end smoke demo: exercise every tool and report a one-line verdict.

Runs each calculator, the plan generator, the log formatter, the tool registry,
and the self-validator, printing compact results. Intended for contributors to
confirm the whole skill is wired together after a change.

CLI: python -m scripts.run_demo
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .bortle_estimator import estimate_bortle
from .exposure_stack_calc import subs_for_target_snr
from .hooks import run_hook
from .log_formatter import build_log, render_markdown
from .magnification_calc import eyepiece_analysis, telescope_summary
from .moon_phase import is_dark_sky_window
from .observation_plan_generator import generate_plan
from .seeing_estimator import estimate_seeing
from .target_visibility import target_visibility
from .tool_registry import invoke_tool, list_tools
from .utils import get_logger

_LOG = get_logger("astro-advisor.demo")


def _section(title: str) -> None:
    print(f"\n=== {title} ===")


def main() -> int:
    failures: list[str] = []

    _section("moon_phase")
    moon = is_dark_sky_window(datetime(2026, 8, 10, 21, 0, tzinfo=timezone.utc))
    print(f"  phase={moon['phase_name']} illum={moon['illumination_percent']}% dark={moon['dark_sky_friendly']}")

    _section("target_visibility (Vega)")
    vis = target_visibility(18.6156, 38.78, 40.0, -105.0,
                            datetime(2026, 8, 10, 8, 0, tzinfo=timezone.utc))
    print(f"  max_alt={vis['max_altitude_degrees']} circumpolar={vis['circumpolar']}")
    if abs(vis["max_altitude_degrees"] - 88.78) > 0.1:
        failures.append("target_visibility max_alt off")

    _section("bortle_estimator")
    bortle = estimate_bortle(nelm=6.5)
    print(f"  bortle={bortle['bortle_class']} ({bortle['label']}) deep_sky={bortle['deep_sky_favorable']}")

    _section("seeing_estimator")
    seeing = estimate_seeing(antoniadi="III")
    print(f"  antoniadi={seeing['antoniadi_class']} pickering={seeing['pickering_class']}")

    _section("magnification_calc")
    summary = telescope_summary(203, 1200)
    eps = eyepiece_analysis(203, 1200,
                            [{"focal_length_mm": 25, "apparent_field_degrees": 60},
                             {"focal_length_mm": 9, "apparent_field_degrees": 55}], 7.0)
    print(f"  f/{summary['focal_ratio']} dawes={summary['dawes_limit_arcsec']}\" "
          f"useful={summary['useful_magnification_range']['min_useful']}-"
          f"{summary['useful_magnification_range']['max_useful']}x "
          f"eyepieces={[e['magnification'] for e in eps]}")

    _section("exposure_stack_calc")
    plan_snr = subs_for_target_snr(5, 80, 2.5, 0.01, 60, 50)
    print(f"  regime={plan_snr['regime']} N={plan_snr['n_subs_required']} "
          f"t={plan_snr['total_integration_hours']}h snr={plan_snr['achieved_snr']}")

    _section("tool_registry")
    tools = list_tools()
    print(f"  {len(tools)} tools: {[t['name'] for t in tools]}")
    reg = invoke_tool("moon_phase", {"dt": "2025-01-13T22:00:00"})
    if reg["_fallback"] or reg["result"]["phase_name"] != "Full Moon":
        failures.append("registry moon_phase wrong")

    _section("hooks")
    fb = run_hook("on_fallback", {"error": "demo"}).payload
    print(f"  fallback status={fb['result']['status']}")
    if fb["result"]["status"] != "degraded":
        failures.append("on_fallback not degraded")

    _section("observation_plan_generator")
    req = json.loads((Path(__file__).resolve().parent.parent / "evals" / "sample_request.json")
                     .read_text(encoding="utf-8"))
    plan = generate_plan(req)
    valid = plan["meta"]["validation"]["valid"]
    print(f"  plan_id={plan['plan_id']} targets={len(plan['targets'])} valid={valid}")
    if not valid:
        failures.append("plan schema invalid")

    _section("log_formatter")
    log_entry = json.loads((Path(__file__).resolve().parent.parent / "evals" / "sample_log.json")
                           .read_text(encoding="utf-8"))
    log = build_log(log_entry)
    print(f"  log date={log['date']} obs={len(log['observations'])} valid={log['_validation']['valid']}")
    md = render_markdown(log)
    if "Observation Log" not in md:
        failures.append("log markdown missing header")

    _section("verdict")
    if failures:
        print(f"  {len(failures)} FAILURE(S): {failures}")
        return 1
    print("  ALL DEMO CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())