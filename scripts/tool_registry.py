#!/usr/bin/env python3
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Tool registry: schemas and execution handlers for advisor tools.

Each tool is described by a JSON input schema and a Python execution handler.
The SKILL.md router (and any caller) can introspect this registry to discover
available tools, validate inputs, and invoke them deterministically.

The registry is deliberately self-describing: ``list_tools()`` returns the
metadata, ``tool_schema(name)`` returns the input JSON schema, and
``invoke_tool(name, args)`` runs the handler and returns structured output.

CLI: python -m scripts.tool_registry --list
     python -m scripts.tool_registry --schema moon_phase
     python -m scripts.tool_registry --run moon_phase --args '{"dt":"2026-08-10T21:00:00"}'
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from typing import Any, Callable, Dict, List

from .bortle_estimator import estimate_bortle
from .exposure_stack_calc import (snr_after_stacking, subs_for_target_snr,
                                  optimal_sub_length, snr_per_sub)
from .hooks import run_hook
from .magnification_calc import eyepiece_analysis, telescope_summary
from .moon_phase import is_dark_sky_window, moon_phase
from .seeing_estimator import estimate_seeing
from .target_visibility import best_observing_window, target_visibility
from .utils import get_logger

_LOG = get_logger("astro-advisor.registry")


def _schema(properties: Dict[str, Any], required: List[str]) -> Dict[str, Any]:
    return {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "additionalProperties": False,
        "required": required,
        "properties": properties,
    }


# ---------------------------------------------------------------------------
# Input schemas
# ---------------------------------------------------------------------------
_MOON_PHASE_SCHEMA = _schema(
    {
        "dt": {"type": "string", "description": "ISO datetime (UTC assumed if naive)."},
        "threshold_percent": {"type": "number", "minimum": 0, "maximum": 100,
                              "description": "Illumination threshold for a dark-sky window."},
    },
    [],
)

_VISIBILITY_SCHEMA = _schema(
    {
        "ra_hours": {"type": "number", "minimum": 0, "maximum": 24},
        "dec_degrees": {"type": "number", "minimum": -90, "maximum": 90},
        "latitude": {"type": "number", "minimum": -90, "maximum": 90},
        "longitude": {"type": "number", "minimum": -180, "maximum": 180},
        "dt": {"type": "string"},
        "min_altitude": {"type": "number", "minimum": 0, "maximum": 90},
        "window": {"type": "boolean", "description": "Compute the best observing window over the date."},
    },
    ["ra_hours", "dec_degrees", "latitude", "longitude"],
)

_BORTLE_SCHEMA = _schema(
    {
        "nelm": {"type": "number"},
        "mpsas": {"type": "number"},
        "population_density_per_km2": {"type": "number"},
    },
    [],
)

_SEEING_SCHEMA = _schema(
    {
        "antoniadi": {"type": "string", "enum": ["I", "II", "III", "IV", "V"]},
        "pickering": {"type": "integer", "minimum": 1, "maximum": 10},
        "fwhm_arcsec": {"type": "number"},
        "description": {"type": "string"},
    },
    [],
)

_MAGNIFICATION_SCHEMA = _schema(
    {
        "aperture_mm": {"type": "number", "minimum": 1},
        "focal_length_mm": {"type": "number", "minimum": 1},
        "eyepieces": {"type": "array", "items": {
            "type": "object",
            "required": ["focal_length_mm"],
            "properties": {
                "focal_length_mm": {"type": "number", "minimum": 0.5},
                "apparent_field_degrees": {"type": "number", "minimum": 30, "maximum": 110},
            },
        }},
        "eye_pupil_mm": {"type": "number", "minimum": 1, "maximum": 9},
    },
    ["aperture_mm", "focal_length_mm"],
)

_SNR_SCHEMA = _schema(
    {
        "signal_rate": {"type": "number", "description": "Object signal rate (e-/s)."},
        "sky_rate": {"type": "number", "description": "Sky background rate (e-/s)."},
        "read_noise": {"type": "number", "description": "Read noise (e- RMS)."},
        "dark_current": {"type": "number", "description": "Dark current (e-/s)."},
        "t_sub": {"type": "number", "description": "Sub-exposure length (s)."},
        "n_subs": {"type": "integer", "minimum": 1},
        "target_snr": {"type": "number"},
        "optimal_sub": {"type": "boolean"},
    },
    ["signal_rate", "sky_rate", "read_noise", "t_sub"],
)


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------
def _h_moon_phase(args: Dict[str, Any]) -> Dict[str, Any]:
    dt = datetime.fromisoformat(args["dt"]) if args.get("dt") else datetime.utcnow()
    return is_dark_sky_window(dt, args.get("threshold_percent", 30.0))


def _h_visibility(args: Dict[str, Any]) -> Dict[str, Any]:
    dt = datetime.fromisoformat(args["dt"]) if args.get("dt") else datetime.utcnow()
    if args.get("window"):
        return best_observing_window(args["ra_hours"], args["dec_degrees"],
                                     args["latitude"], args["longitude"], dt,
                                     args.get("min_altitude", 30.0))
    return target_visibility(args["ra_hours"], args["dec_degrees"],
                             args["latitude"], args["longitude"], dt,
                             args.get("min_altitude", 30.0))


def _h_bortle(args: Dict[str, Any]) -> Dict[str, Any]:
    return estimate_bortle(nelm=args.get("nelm"), mpsas=args.get("mpsas"),
                           population_density_per_km2=args.get("population_density_per_km2"))


def _h_seeing(args: Dict[str, Any]) -> Dict[str, Any]:
    return estimate_seeing(antoniadi=args.get("antoniadi"),
                           pickering=args.get("pickering"),
                           fwhm_arcsec=args.get("fwhm_arcsec"),
                           description=args.get("description"))


def _h_magnification(args: Dict[str, Any]) -> Dict[str, Any]:
    summary = telescope_summary(args["aperture_mm"], args["focal_length_mm"],
                                args.get("eye_pupil_mm", 7.0))
    eps = args.get("eyepieces", [])
    analysis = eyepiece_analysis(args["aperture_mm"], args["focal_length_mm"],
                                 eps, args.get("eye_pupil_mm", 7.0))
    return {"telescope": summary, "eyepieces": analysis}


def _h_snr(args: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    out["per_sub"] = snr_per_sub(args["signal_rate"], args["sky_rate"],
                                 args["read_noise"], args.get("dark_current", 0.01),
                                 args["t_sub"])
    if args.get("n_subs"):
        out["stacked"] = snr_after_stacking(args["signal_rate"], args["sky_rate"],
                                            args["read_noise"],
                                            args.get("dark_current", 0.01),
                                            args["t_sub"], args["n_subs"])
    if args.get("target_snr"):
        out["target_plan"] = subs_for_target_snr(args["signal_rate"], args["sky_rate"],
                                                 args["read_noise"],
                                                 args.get("dark_current", 0.01),
                                                 args["t_sub"], args["target_snr"])
    if args.get("optimal_sub"):
        out["optimal_sub_length"] = optimal_sub_length(args["sky_rate"], args["read_noise"],
                                                       args.get("dark_current", 0.01))
    return out


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------
TOOLS: Dict[str, Dict[str, Any]] = {
    "moon_phase": {
        "description": "Compute the Moon's phase, illumination, and dark-sky suitability for a date.",
        "input_schema": _MOON_PHASE_SCHEMA,
        "handler": _h_moon_phase,
        "output": "moon phase dict",
    },
    "target_visibility": {
        "description": "Compute altitude/azimuth, max altitude, and observing window for a target.",
        "input_schema": _VISIBILITY_SCHEMA,
        "handler": _h_visibility,
        "output": "visibility report dict",
    },
    "bortle_estimator": {
        "description": "Estimate the Bortle Dark-Sky class of a site from NELM, sky brightness, or population density.",
        "input_schema": _BORTLE_SCHEMA,
        "handler": _h_bortle,
        "output": "Bortle class dict",
    },
    "seeing_estimator": {
        "description": "Estimate atmospheric seeing on the Antoniadi and Pickering scales.",
        "input_schema": _SEEING_SCHEMA,
        "handler": _h_seeing,
        "output": "seeing class dict",
    },
    "magnification_calc": {
        "description": "Analyze telescope magnification range, exit pupils, and true fields for a set of eyepieces.",
        "input_schema": _MAGNIFICATION_SCHEMA,
        "handler": _h_magnification,
        "output": "telescope + eyepiece analysis dict",
    },
    "exposure_stack_calc": {
        "description": "Compute astrophotography SNR per sub, after stacking, and subs required for a target SNR.",
        "input_schema": _SNR_SCHEMA,
        "handler": _h_snr,
        "output": "SNR / stacking plan dict",
    },
}


def list_tools() -> List[Dict[str, Any]]:
    return [{"name": name, "description": t["description"]}
            for name, t in TOOLS.items()]


def tool_schema(name: str) -> Dict[str, Any]:
    if name not in TOOLS:
        raise KeyError(f"Unknown tool: {name}")
    return TOOLS[name]["input_schema"]


def invoke_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if name not in TOOLS:
        raise KeyError(f"Unknown tool: {name}")
    # Pre-validate the invocation.
    pre = run_hook("pre_validate", {"intent": "tool", "inputs": args,
                                    "tool": name})
    try:
        result = TOOLS[name]["handler"](pre.payload["inputs"])
    except Exception as exc:
        _LOG.error("tool %s failed: %s", name, exc)
        fb = run_hook("on_fallback", {"tool": name, "error": str(exc)})
        return {"_fallback": True, "tool": name, "error": str(exc),
                "result": fb.payload.get("result")}
    return {"_fallback": False, "tool": name, "result": result}


def main() -> int:
    p = argparse.ArgumentParser(description="Inspect and invoke the advisor tool registry.")
    p.add_argument("--list", action="store_true", help="List all tools.")
    p.add_argument("--schema", help="Print the input schema of a tool.")
    p.add_argument("--run", help="Invoke a tool by name.")
    p.add_argument("--args", help="JSON arguments for --run.")
    args = p.parse_args()

    if args.list:
        print(json.dumps(list_tools(), indent=2))
        return 0
    if args.schema:
        print(json.dumps(tool_schema(args.schema), indent=2))
        return 0
    if args.run:
        a = json.loads(args.args) if args.args else {}
        print(json.dumps(invoke_tool(args.run, a), indent=2, default=str))
        return 0
    print(json.dumps(list_tools(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())