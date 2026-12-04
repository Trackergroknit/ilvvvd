#!/usr/bin/env python3
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Observation plan generator.

Orchestrates the other tools to build a structured, schema-validated
observation session plan. It is the deterministic backbone that the SKILL.md
router leans on: the LLM supplies the user's parameters and target
preferences, and this tool assembles a coherent plan with real geometry,
moon phase, Bortle class, equipment analysis, and a timeline.

The generator is intentionally composable Ă¢â‚¬â€ it accepts a JSON request and
returns a JSON plan, so it can be driven from the CLI or imported by other
tools. It validates the result against
``assets/schemas/observation_plan.schema.json`` using the bundled validator.

CLI: python -m scripts.observation_plan_generator --request path/to/request.json
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .bortle_estimator import estimate_bortle
from .config_loader import load_config_or_default
from .hooks import run_hook
from .moon_phase import is_dark_sky_window
from .seeing_estimator import estimate_seeing
from .target_visibility import best_observing_window, meridian_transit_max_altitude, target_visibility
from .utils import get_logger, round_to

_LOG = get_logger("astro-advisor.plan")

_THIS_DIR = Path(__file__).resolve().parent
_SKILL_ROOT = _THIS_DIR.parent
_PLAN_SCHEMA = _SKILL_ROOT / "assets" / "schemas" / "observation_plan.schema.json"


def _load_schema_validator():
    schema = json.loads(_PLAN_SCHEMA.read_text(encoding="utf-8"))
    try:
        import jsonschema  # type: ignore
        def validate(instance):
            jsonschema.validate(instance=instance, schema=schema)
        return validate, "jsonschema"
    except ImportError:
        from .config_loader import _fallback_validate
        def validate(instance):
            _fallback_validate(instance, schema)
        return validate, "fallback"


def _target_from_input(t: Dict[str, Any], lat: float, lon: float,
                       date: datetime, min_alt: float) -> Dict[str, Any]:
    ra = float(t.get("ra_hours", 0.0))
    dec = float(t.get("dec_degrees", 0.0))
    win = best_observing_window(ra, dec, lat, lon, date, min_alt)
    max_alt = meridian_transit_max_altitude(dec, lat)
    difficulty = t.get("difficulty")
    if difficulty is None:
        if max_alt < 20 or (t.get("apparent_magnitude", 10) > 11):
            difficulty = "challenging"
        elif max_alt < 40:
            difficulty = "moderate"
        else:
            difficulty = "easy"
    return {
        "name": t["name"],
        "type": t.get("type", "deep-sky"),
        "constellation": t.get("constellation"),
        "ra_hours": round_to(ra, 4),
        "dec_degrees": round_to(dec, 4),
        "apparent_magnitude": t.get("apparent_magnitude"),
        "surface_brightness_mpsas": t.get("surface_brightness_mpsas"),
        "angular_size": t.get("angular_size"),
        "best_observing_window": win["window_start_utc"] or "Not above minimum altitude",
        "max_altitude_degrees": round_to(max_alt, 2),
        "recommended_magnification": t.get("recommended_magnification"),
        "recommended_filter": t.get("recommended_filter"),
        "observation_notes": t.get("observation_notes", ""),
        "difficulty": difficulty,
    }


def _rank_targets(targets: List[Dict[str, Any]], moon_illum: float,
                  bortle: int) -> List[Dict[str, Any]]:
    """Composite suitability score for ordering targets.

    Combines max altitude, magnitude contrast vs. sky, and moon interference.
    Higher is better.
    """
    ranked = []
    for t in targets:
        max_alt = t.get("max_altitude_degrees", 0) or 0
        mag = t.get("apparent_magnitude")
        # Altitude score: 0 below horizon, 1 at 60+ deg.
        alt_score = max(0.0, min(1.0, (max_alt - 10) / 50.0))
        # Brightness score: brighter (lower mag) is better; cap.
        if mag is not None:
            bright_score = max(0.0, min(1.0, (12.0 - mag) / 10.0))
        else:
            bright_score = 0.5
        # Moon penalty: faint deep-sky suffers under a bright moon.
        type_ = t.get("type", "")
        deep_sky = type_ in {"nebula", "galaxy", "globular_cluster", "open_cluster",
                             "planetary_nebula", "supernova_remnant"}
        moon_factor = 1.0 - (moon_illum / 100.0) * (0.6 if deep_sky else 0.1)
        # Bortle penalty for faint extended objects.
        bortle_factor = 1.0 - max(0.0, (bortle - 4) / 10.0) if deep_sky else 1.0
        score = 100.0 * (0.4 * alt_score + 0.35 * bright_score
                         + 0.15 * moon_factor + 0.1 * bortle_factor)
        t = dict(t)
        t["_score"] = round_to(score, 1)
        ranked.append(t)
    ranked.sort(key=lambda x: x["_score"], reverse=True)
    return ranked


def _build_timeline(date: datetime, targets: List[Dict[str, Any]],
                    timezone_name: str) -> List[Dict[str, Any]]:
    """Order targets by their best window start and emit a simple timeline."""
    timeline: List[Dict[str, Any]] = []
    timeline.append({"time_local": "astronomical twilight end",
                     "activity": "Dark adaptation; polar align; collimation; seeing check."})
    sortable = [t for t in targets if t.get("best_observing_window")
                and t["best_observing_window"] != "Not above minimum altitude"]
    sortable.sort(key=lambda t: t["best_observing_window"])
    for t in sortable:
        timeline.append({
            "time_local": t["best_observing_window"],
            "activity": f"Observe {t['name']} ({t['type']}); max alt ~{t['max_altitude_degrees']}Ă‚Â°.",
        })
    timeline.append({"time_local": "session end",
                     "activity": "Complete observation log; cap optics; allow dew to dry."})
    return timeline


def generate_plan(request: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a structured observation plan from a request dict.

    Request fields (all optional except where noted):
      date           ISO datetime (default: now)
      observer       {latitude, longitude, timezone, experience_level}
      site           {bortle_class | nelm | mpsas}
      conditions     {seeing (Antoniadi I-V | fwhm | description), transparency}
      targets        list of {name, type, ra_hours, dec_degrees, magnitude, ...}
      equipment      {telescope: {optical_type, aperture_mm, focal_length_mm, mount_type},
                      eyepieces: [...]}
    """
    cfg, source = load_config_or_default()

    # --- Pre-validation hook
    pre = run_hook("pre_validate", {"intent": "plan", "inputs": request})
    request = pre.payload["inputs"]

    date_str = request.get("date") or datetime.now(timezone.utc).isoformat()
    date = datetime.fromisoformat(date_str)

    observer = request.get("observer", {}) or {}
    lat = float(observer.get("latitude", cfg.defaults.observer_latitude))
    lon = float(observer.get("longitude", cfg.defaults.observer_longitude))
    tz = observer.get("timezone", cfg.defaults.timezone)
    experience = observer.get("experience_level", "intermediate")

    # --- Site / Bortle
    site_req = request.get("site", {}) or {}
    if "bortle_class" in site_req:
        bortle = estimate_bortle(nelm=_nelm_from_bortle(site_req["bortle_class"]))
    elif "nelm" in site_req:
        bortle = estimate_bortle(nelm=site_req["nelm"])
    elif "mpsas" in site_req:
        bortle = estimate_bortle(mpsas=site_req["mpsas"])
    else:
        bortle = estimate_bortle(nelm=_nelm_from_bortle(cfg.defaults.bortle_class))

    # --- Conditions / seeing
    cond_req = request.get("conditions", {}) or {}
    seeing_in = cond_req.get("seeing") or cond_req.get("seeing_scale") or cfg.defaults.seeing_scale
    seeing_kwargs: Dict[str, Any] = {}
    if isinstance(seeing_in, str) and seeing_in in {"I", "II", "III", "IV", "V"}:
        seeing_kwargs["antoniadi"] = seeing_in
    elif isinstance(seeing_in, (int, float)):
        seeing_kwargs["fwhm_arcsec"] = float(seeing_in)
    elif isinstance(seeing_in, str):
        seeing_kwargs["description"] = seeing_in
    else:
        seeing_kwargs["antoniadi"] = cfg.defaults.seeing_scale
    seeing = estimate_seeing(**seeing_kwargs)

    # --- Moon phase
    moon = is_dark_sky_window(date, threshold_percent=30.0)

    # --- Targets
    min_alt = float(request.get("min_altitude_degrees", cfg.defaults.min_altitude_degrees))
    raw_targets = request.get("targets", []) or []
    targets = [_target_from_input(t, lat, lon, date, min_alt) for t in raw_targets]
    ranked = _rank_targets(targets, moon["illumination_percent"], bortle["bortle_class"])
    # strip internal score, attach rank
    for i, t in enumerate(ranked, start=1):
        t["rank"] = i

    # --- Equipment
    equipment = request.get("equipment", {}) or {}

    plan = {
        "plan_id": None,  # filled by post_format hook
        "generated_at": None,
        "observer": {
            "latitude": lat, "longitude": lon, "timezone": tz,
            "experience_level": experience,
        },
        "site": {
            "bortle_class": bortle["bortle_class"],
            "bortle_label": bortle["label"],
            "sky_brightness_mpsas": site_req.get("mpsas"),
        },
        "conditions": {
            "seeing_scale": seeing["antoniadi_class"],
            "seeing_description": seeing["antoniadi_description"],
            "transparency": cond_req.get("transparency", "good"),
            "moon_phase": {
                "phase_name": moon["phase_name"],
                "illumination_percent": moon["illumination_percent"],
            },
        },
        "targets": [{k: v for k, v in t.items() if k != "_score"} for t in ranked],
        "equipment": equipment,
        "timeline": _build_timeline(date, ranked, tz),
        "safety_and_disclaimer": None,  # filled by guardrail hook
        "meta": {
            "config_source": source,
            "seeing_guidance": seeing["guidance"],
            "bortle_guidance": bortle["guidance"],
            "moon_guidance": moon["guidance"],
        },
    }

    # --- Guardrail + post-format hooks
    payload = {
        "intent": "plan",
        "result": plan,
        "guardrails": {
            "disclaimer_required": cfg.guardrails.disclaimer_required,
            "uncertainty_reporting": cfg.guardrails.uncertainty_reporting,
            "professional_referral": cfg.guardrails.professional_referral,
        },
    }
    payload = run_hook("guardrail_check", payload).payload
    payload = run_hook("post_format", payload).payload
    plan = payload["result"]

    # --- Validate against schema
    try:
        validate, backend = _load_schema_validator()
        validate(plan)
        plan["meta"]["validation"] = {"valid": True, "backend": backend}
    except Exception as exc:
        _LOG.warning("Plan schema validation failed: %s", exc)
        plan["meta"]["validation"] = {"valid": False, "error": str(exc)}

    return plan


def _nelm_from_bortle(bortle_class: int) -> float:
    table = {1: 7.8, 2: 7.3, 3: 6.8, 4: 6.3, 5: 5.8, 6: 5.3, 7: 4.8, 8: 4.3, 9: 4.0}
    return table.get(int(bortle_class), 5.8)


def main() -> int:
    p = argparse.ArgumentParser(description="Generate a structured observation plan.")
    p.add_argument("--request", required=True, help="Path to a JSON request file.")
    p.add_argument("--out", help="Optional path to write the plan JSON.")
    args = p.parse_args()

    req = json.loads(Path(args.request).read_text(encoding="utf-8"))
    plan = generate_plan(req)
    out = json.dumps(plan, indent=2, default=str)
    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        print(f"Plan written to {args.out}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
