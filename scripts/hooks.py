#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Lifecycle hooks for the astronomy observation advisor.

Hooks let the skill centralize cross-cutting concerns â€” request validation,
guardrail enforcement, output formatting, and graceful fallback â€” in one
place instead of scattering them across tools. Each hook is a small, pure,
side-effect-free function registered in a registry; the SKILL.md router and
the tool handlers call ``run_hook(name, payload)`` at the relevant stage.

Hook lifecycle (in order):
  1. ``pre_validate``   â€” sanity-check incoming request fields before work.
  2. ``guardrail_check``â€” enforce domain honesty / disclaimer guardrails.
  3. ``post_format``    â€” normalize a finished structured output.
  4. ``on_fallback``    â€” emit a safe degraded output when a stage fails.

Hooks are intentionally lightweight so they can be composed and re-used by
every tool without duplicating logic.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

from .utils import get_logger

_LOG = get_logger("astro-advisor.hooks")

HookFn = Callable[[Dict[str, Any]], Dict[str, Any]]


@dataclass
class HookResult:
    """Outcome of running a hook."""
    ok: bool
    payload: Dict[str, Any]
    messages: List[str] = field(default_factory=list)
    fallback_used: bool = False


class HookRegistry:
    """A tiny registry mapping hook names to ordered handlers."""

    def __init__(self) -> None:
        self._hooks: Dict[str, List[HookFn]] = {}

    def register(self, name: str, fn: HookFn) -> None:
        self._hooks.setdefault(name, []).append(fn)

    def run(self, name: str, payload: Dict[str, Any]) -> HookResult:
        """Run all handlers registered under ``name`` in order."""
        messages: List[str] = []
        current = dict(payload)
        ok = True
        for fn in self._hooks.get(name, []):
            try:
                result = fn(current)
            except Exception as exc:  # never let a hook crash a tool
                ok = False
                messages.append(f"hook {fn.__name__} raised: {exc}")
                _LOG.error("hook %s in '%s' failed: %s", fn.__name__, name, exc)
                continue
            if isinstance(result, dict):
                current = result
            messages.append(f"hook {fn.__name__} ok")
        return HookResult(ok=ok, payload=current, messages=messages)


REGISTRY = HookRegistry()


# ---------------------------------------------------------------------------
# pre_validate
# ---------------------------------------------------------------------------
def _pre_validate_required(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure required top-level fields are present; coerce common omissions."""
    request = dict(payload)
    request.setdefault("intent", "unknown")
    request.setdefault("inputs", {})
    if not isinstance(request["inputs"], dict):
        request["inputs"] = {"raw": request["inputs"]}
    request.setdefault("received_at", datetime.now(timezone.utc).isoformat())
    return request


# ---------------------------------------------------------------------------
# guardrail_check
# ---------------------------------------------------------------------------
_DISCLAIMER = (
    "Observational-astronomy guidance is advisory. Weather, seeing, and "
    "equipment performance vary; verify conditions before any session and "
    "never observe the Sun without a certified solar filter."
)


def _guardrail_disclaimer(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Inject the standard disclaimer when it is required and missing."""
    out = dict(payload)
    flags = out.get("guardrails", {}) or {}
    if flags.get("disclaimer_required", True):
        result = out.get("result", {})
        if isinstance(result, dict) and not result.get("safety_and_disclaimer"):
            result["safety_and_disclaimer"] = _DISCLAIMER
            out["result"] = result
    return out


def _guardrail_uncertainty(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Flag any output that makes an unqualified certainty claim."""
    out = dict(payload)
    flags = out.get("guardrails", {}) or {}
    if not flags.get("uncertainty_reporting", True):
        return out
    result = out.get("result", {})
    if not isinstance(result, dict):
        return out
    text_blob = json.dumps(result, ensure_ascii=False, default=str).lower()
    overconfident = ["will definitely", "guaranteed to", "absolutely certain"]
    flagged = [phrase for phrase in overconfident if phrase in text_blob]
    if flagged:
        result.setdefault("uncertainty_notes", []).extend(
            [f"Avoided over-confident phrasing: {p}" for p in flagged]
        )
        out["result"] = result
    return out


def _guardrail_solar(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure solar observation guidance always mentions a certified filter.

    If any target is typed as the Sun and no "solar filter" warning is already
    present, append the mandatory ISO 12312-2 certified-filter note to that
    target and to the disclaimer. This fires on intent (a solar target), not on
    the coincidental presence of the word "sun".
    """
    out = dict(payload)
    result = out.get("result", {})
    if not isinstance(result, dict):
        return out
    targets = result.get("targets", []) or []
    has_solar = any(isinstance(t, dict) and t.get("type") == "sun" for t in targets)
    if not has_solar:
        return out
    note = "Mandatory: use a certified, undamaged full-aperture solar filter (ISO 12312-2)."
    changed = False
    for tgt in targets:
        if isinstance(tgt, dict) and tgt.get("type") == "sun":
            existing = (tgt.get("observation_notes") or "").lower()
            if "solar filter" not in existing:
                tgt["observation_notes"] = (
                    (tgt.get("observation_notes", "") + " " + note).strip()
                )
                changed = True
    # Ensure the global disclaimer also carries solar safety.
    disc = (result.get("safety_and_disclaimer") or "")
    if "solar filter" not in disc.lower():
        result["safety_and_disclaimer"] = (disc + " " + _DISCLAIMER).strip()
        changed = True
    if changed:
        out["result"] = result
    return out


# ---------------------------------------------------------------------------
# post_format
# ---------------------------------------------------------------------------
def _post_format_id(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure every structured output carries a stable plan/log id."""
    out = dict(payload)
    result = out.get("result", {})
    if isinstance(result, dict):
        has_plan_id = result.get("plan_id")
        has_session_id = result.get("session_id")
        if not has_plan_id and not has_session_id:
            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            site = (result.get("site", {}) or {}).get("bortle_class", "x")
            result["plan_id"] = f"astro-{ts}-b{site}"
            out["result"] = result
    return out


def _post_format_timestamp(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Stamp generated_at when missing."""
    out = dict(payload)
    result = out.get("result", {})
    if isinstance(result, dict) and not result.get("generated_at"):
        result["generated_at"] = datetime.now(timezone.utc).isoformat()
        out["result"] = result
    return out


# ---------------------------------------------------------------------------
# on_fallback
# ---------------------------------------------------------------------------
def _on_fallback_safe(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Produce a minimal, safe output when an upstream stage failed."""
    out = dict(payload)
    error = out.get("error", "unspecified upstream failure")
    fallback = {
        "plan_id": "astro-fallback",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "degraded",
        "error": str(error),
        "guidance": (
            "Could not complete the full advisory pipeline. Provide or verify "
            "site coordinates, date, and equipment, then retry."
        ),
        "safety_and_disclaimer": _DISCLAIMER,
    }
    out["result"] = fallback
    return out


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------
REGISTRY.register("pre_validate", _pre_validate_required)
REGISTRY.register("guardrail_check", _guardrail_disclaimer)
REGISTRY.register("guardrail_check", _guardrail_uncertainty)
REGISTRY.register("guardrail_check", _guardrail_solar)
REGISTRY.register("post_format", _post_format_id)
REGISTRY.register("post_format", _post_format_timestamp)
REGISTRY.register("on_fallback", _on_fallback_safe)


def run_hook(name: str, payload: Optional[Dict[str, Any]] = None) -> HookResult:
    """Convenience wrapper to run a registered hook."""
    return REGISTRY.run(name, payload or {})


if __name__ == "__main__":
    sample = {
        "intent": "plan",
        "inputs": {},
        "guardrails": {"disclaimer_required": True, "uncertainty_reporting": True},
        "result": {"site": {"bortle_class": 4}},
    }
    for stage in ("pre_validate", "guardrail_check", "post_format"):
        res = run_hook(stage, sample)
        sample = res.payload
        print(f"--- {stage} ok={res.ok} ---")
        print(json.dumps(sample, indent=2, default=str))
