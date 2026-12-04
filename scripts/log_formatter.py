#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Observation log formatter.

Produces structured, schema-validated observation log entries following
AAVSO-style citizen-science logging methodology, and renders them to either
JSON or a Markdown table (using the template in assets/templates/).

CLI: python -m scripts.log_formatter --input log_input.json --format markdown
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .hooks import run_hook
from .utils import get_logger

_LOG = get_logger("astro-advisor.log")

_THIS_DIR = Path(__file__).resolve().parent
_SKILL_ROOT = _THIS_DIR.parent
_LOG_SCHEMA = _SKILL_ROOT / "assets" / "schemas" / "observation_log.schema.json"


def _load_schema_validator():
    schema = json.loads(_LOG_SCHEMA.read_text(encoding="utf-8"))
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


def build_log(entry: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize and validate a log entry dict."""
    pre = run_hook("pre_validate", {"intent": "log", "inputs": entry})
    entry = pre.payload["inputs"]

    log: Dict[str, Any] = {
        "date": entry.get("date", datetime.now(timezone.utc).date().isoformat()),
        "session_id": entry.get("session_id"),
        "observer": {
            "name": entry.get("observer", {}).get("name", "Anonymous"),
            "experience_level": entry.get("observer", {}).get(
                "experience_level", "intermediate"),
        },
        "site": entry.get("site", {"bortle_class": 5}),
        "conditions": entry.get("conditions", {"seeing_scale": "III"}),
        "equipment": entry.get("equipment", {}),
        "observations": entry.get("observations", []),
        "notes": entry.get("notes", ""),
    }

    payload = {
        "intent": "log",
        "result": log,
        "guardrails": {
            "disclaimer_required": True,
            "uncertainty_reporting": True,
            "professional_referral": True,
        },
    }
    payload = run_hook("guardrail_check", payload).payload
    payload = run_hook("post_format", payload).payload
    log = payload["result"]

    try:
        validate, backend = _load_schema_validator()
        validate(log)
        log["_validation"] = {"valid": True, "backend": backend}
    except Exception as exc:
        _LOG.warning("Log schema validation failed: %s", exc)
        log["_validation"] = {"valid": False, "error": str(exc)}
    return log


def render_markdown(log: Dict[str, Any]) -> str:
    """Render a validated log entry to a Markdown report."""
    obs_rows: List[str] = []
    for i, o in enumerate(log.get("observations", []), start=1):
        obs_rows.append(
            f"| {i} | {o.get('target','')} | {o.get('type','')} | "
            f"{o.get('time_local','')} | {o.get('magnification','')} | "
            f"{o.get('filter','')} | {o.get('seeing_at_target','')} | "
            f"{o.get('rating','')} | {o.get('description','')} |"
        )

    site = log.get("site", {})
    cond = log.get("conditions", {})
    eq = log.get("equipment", {})
    lines = [
        f"# Observation Log — {log.get('date','')}",
        "",
        f"**Observer:** {log.get('observer',{}).get('name','')} "
        f"({log.get('observer',{}).get('experience_level','')})",
        f"**Site:** {site.get('name','')} "
        f"({site.get('latitude','')}, {site.get('longitude','')}) "
        f"— Bortle {site.get('bortle_class','')}",
        f"**Session ID:** {log.get('session_id','')}",
        "",
        "## Conditions",
        f"- Seeing (Antoniadi): {cond.get('seeing_scale','')}",
        f"- Transparency: {cond.get('transparency','')}",
        f"- Temperature: {cond.get('temperature_c','')} °C",
        f"- Wind: {cond.get('wind','')}",
        f"- Moon phase: {cond.get('moon_phase','')}",
        "",
        "## Equipment",
        f"- Telescope: {eq.get('telescope','')} "
        f"({eq.get('aperture_mm','')}mm / {eq.get('focal_length_mm','')}mm)",
        f"- Eyepieces: {', '.join(eq.get('eyepieces', [])) or '—'}",
        f"- Filters: {', '.join(eq.get('filters', [])) or '—'}",
        "",
        "## Observations",
        "| # | Target | Type | Time | Mag | Filter | Seeing | Rating | Description |",
        "|---|--------|------|------|-----|--------|--------|--------|-------------|",
    ]
    lines.extend(obs_rows)
    lines.append("")
    lines.append("## Notes")
    lines.append(log.get("notes", "") or "—")
    return "\n".join(lines)


def main() -> int:
    p = argparse.ArgumentParser(description="Format an observation log.")
    p.add_argument("--input", required=True, help="Path to a JSON log entry.")
    p.add_argument("--format", choices=["json", "markdown"], default="json")
    p.add_argument("--out", help="Optional output path.")
    args = p.parse_args()

    entry = json.loads(Path(args.input).read_text(encoding="utf-8"))
    log = build_log(entry)
    if args.format == "markdown":
        text = render_markdown(log)
    else:
        text = json.dumps(log, indent=2, default=str)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Log written to {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())