#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""Atmospheric seeing estimator (Antoniadi & Pickering scales).

Maps qualitative or quantitative seeing descriptions onto the two standard
amateur seeing scales:

  * Antoniadi scale (I–V): the most common visual scale, used in the AAVSO
    observing manual.
  * Pickering scale (1–10): a finer 10-step scale based on star diffraction
    patterns, originally for Mars observation.

The tool accepts either:
  * a qualitative description ("steady", "boiling", etc.),
  * a measured/estimated FWHM seeing in arcseconds, or
  * an explicit Antoniadi (I–V) or Pickering (1–10) value,
and returns the matching class on both scales plus observing implications.

Foundations: Antoniadi (1930) #3, Pickering (1902) #4, Sarazin & Roddier (1990) #7 (FWHM). See RESEARCH-PAPER-KNOWLEDGE-BRAIN.md.

CLI: python -m scripts.seeing_estimator --antoniadi III
     python -m scripts.seeing_estimator --fwhm 1.5
     python -m scripts.seeing_estimator --description "stars twinkling strongly"
"""

from __future__ import annotations

import argparse
import json
import re
from typing import Any, Dict, List, Optional

from .utils import clamp, get_logger

_LOG = get_logger("astro-advisor.seeing")

ANTONIADI: List[Dict[str, Any]] = [
    {"class": "I", "label": "Perfect",
     "fwhm_arcsec_max": 1.0,
     "description": "Image steady; perfect seeing, diffraction patterns steady."},
    {"class": "II", "label": "Slight undulations",
     "fwhm_arcsec_max": 1.8,
     "description": "Slight undulations with moments of calm."},
    {"class": "III", "label": "Moderate seeing",
     "fwhm_arcsec_max": 3.0,
     "description": "Moderate undulations; details blurred at high power."},
    {"class": "IV", "label": "Poor seeing",
     "fwhm_arcsec_max": 5.0,
     "description": "Image constantly disturbed; fine details impossible."},
    {"class": "V", "label": "Very bad",
     "fwhm_arcsec_max": 99.0,
     "description": "Image so disturbed that no useful work possible even at low power."},
]

PICKERING: List[Dict[str, Any]] = [
    {"class": 1, "label": "Worst", "antoniadi": "V",
     "description": "Star image 2x larger than diffraction rings; constantly moving."},
    {"class": 2, "label": "", "antoniadi": "V",
     "description": "Disk occasionally split by diffraction rings."},
    {"class": 3, "label": "", "antoniadi": "IV",
     "description": "Disk visible, rings barely glimpsed."},
    {"class": 4, "label": "", "antoniadi": "IV",
     "description": "Disk and rings intermittent."},
    {"class": 5, "label": "", "antoniadi": "IV",
     "description": "Rings sometimes complete, disk always visible."},
    {"class": 6, "label": "", "antoniadi": "III",
     "description": "Disk and rings always visible but shifting."},
    {"class": 7, "label": "", "antoniadi": "III",
     "description": "Rings somewhat broken but disk steady."},
    {"class": 8, "label": "", "antoniadi": "II",
     "description": "Rings complete but in motion."},
    {"class": 9, "label": "", "antoniadi": "II",
     "description": "Rings stationary, disk shifts slowly."},
    {"class": 10, "label": "Best", "antoniadi": "I",
     "description": "Perfect: disk and rings completely steady."},
]

_DESC_KEYWORDS = {
    "perfect": ("I", 10),
    "steady": ("I", 9),
    "calm": ("II", 8),
    "slight": ("II", 8),
    "undulation": ("III", 6),
    "moderate": ("III", 6),
    "boil": ("III", 6),
    "twinkl": ("IV", 4),
    "poor": ("IV", 4),
    "bad": ("V", 2),
    "terrible": ("V", 1),
    "impossible": ("V", 1),
}


def antoniadi_to_pickering(antoniadi: str) -> int:
    """Map Antoniadi I–V to a representative Pickering class."""
    for p in PICKERING:
        if p["antoniadi"] == antoniadi:
            return p["class"]
    return 5


def pickering_to_antoniadi(pickering: int) -> str:
    for p in PICKERING:
        if p["class"] == pickering:
            return p["antoniadi"]
    return "III"


def from_fwhm(fwhm_arcsec: float) -> str:
    """Estimate Antoniadi class from a FWHM seeing value (arcsec)."""
    for entry in ANTONIADI:
        if fwhm_arcsec <= entry["fwhm_arcsec_max"]:
            return entry["class"]
    return "V"


def from_description(desc: str) -> str:
    """Infer Antoniadi class from a free-text seeing description."""
    low = desc.lower()
    best = "III"
    for kw, (ant, _pick) in _DESC_KEYWORDS.items():
        if kw in low:
            best = ant
            break
    return best


def estimate_seeing(antoniadi: Optional[str] = None,
                    pickering: Optional[int] = None,
                    fwhm_arcsec: Optional[float] = None,
                    description: Optional[str] = None) -> Dict[str, Any]:
    """Estimate seeing from whichever signal is supplied."""
    if antoniadi is None and pickering is None and fwhm_arcsec is None and description is None:
        raise ValueError("Provide antoniadi, pickering, fwhm_arcsec, or description.")

    if antoniadi:
        ant = antoniadi.upper().strip()
        if ant not in {"I", "II", "III", "IV", "V"}:
            raise ValueError(f"Invalid Antoniadi class {antoniadi!r}")
        pick = antoniadi_to_pickering(ant)
        signal = f"Antoniadi {ant}"
    elif pickering is not None:
        pick = clamp(int(pickering), 1, 10)
        ant = pickering_to_antoniadi(pick)
        signal = f"Pickering {pick}"
    elif fwhm_arcsec is not None:
        ant = from_fwhm(fwhm_arcsec)
        pick = antoniadi_to_pickering(ant)
        signal = f"FWHM {fwhm_arcsec}\""
    else:
        ant = from_description(description or "")
        pick = antoniadi_to_pickering(ant)
        signal = f"description {description!r}"

    a_entry = next(e for e in ANTONIADI if e["class"] == ant)
    p_entry = next(e for e in PICKERING if e["class"] == pick)

    guidance = _guidance(ant)
    return {
        "antoniadi_class": ant,
        "antoniadi_label": a_entry["label"],
        "antoniadi_description": a_entry["description"],
        "pickering_class": pick,
        "pickering_description": p_entry["description"],
        "recommended_max_magnification": _max_mag(ant),
        "best_targets": _best_targets(ant),
        "guidance": guidance,
        "input_signal": signal,
        "methodology": "Antoniadi (1930) & Pickering (1902) seeing scales",
    }


def _max_mag(ant: str) -> str:
    return {
        "I": "No practical limit; push to the telescope's optical ceiling.",
        "II": "Up to ~1.5x aperture(mm); fine planetary detail accessible.",
        "III": "~0.8x–1x aperture(mm); moderate powers still useful.",
        "IV": "~0.5x aperture(mm); favor lower power and bright targets.",
        "V": "Essentially low power only; defer high-resolution work.",
    }[ant]


def _best_targets(ant: str) -> str:
    return {
        "I": "Planets, Moon, tight double stars, planetary nebulae at high power.",
        "II": "Planets, lunar features, doubles, globular cluster cores.",
        "III": "Globular clusters, bright nebulae, large galaxies, the Moon.",
        "IV": "Open clusters, large nebulae, wide double stars, comets.",
        "V": "Bright open clusters, the Moon (low power), wide-field sweeps.",
    }[ant]


def _guidance(ant: str) -> str:
    return {
        "I": "Excellent seeing: prioritize high-resolution planetary/lunar and tight doubles.",
        "II": "Good seeing: solid for most targets including planets at moderate-high power.",
        "III": "Moderate seeing: deep-sky and moderate-power lunar/planetary work fine.",
        "IV": "Poor seeing: avoid high power; switch to deep-sky and wide-field targets.",
        "V": "Very poor seeing: best to reschedule or limit to bright, low-power targets.",
    }[ant]


def reference() -> Dict[str, Any]:
    return {"antoniadi": ANTONIADI, "pickering": PICKERING}


def main() -> int:
    p = argparse.ArgumentParser(description="Estimate atmospheric seeing class.")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--antoniadi", help="Antoniadi class I-V.")
    g.add_argument("--pickering", type=int, help="Pickering class 1-10.")
    g.add_argument("--fwhm", type=float, help="FWHM seeing in arcseconds.")
    g.add_argument("--description", help="Free-text seeing description.")
    p.add_argument("--table", action="store_true", help="Print full reference table.")
    args = p.parse_args()

    if args.table:
        print(json.dumps(reference(), indent=2, default=str))
        return 0

    kwargs: Dict[str, Any] = {}
    if args.antoniadi:
        kwargs["antoniadi"] = args.antoniadi
    elif args.pickering is not None:
        kwargs["pickering"] = args.pickering
    elif args.fwhm is not None:
        kwargs["fwhm_arcsec"] = args.fwhm
    else:
        kwargs["description"] = args.description
    print(json.dumps(estimate_seeing(**kwargs), indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
