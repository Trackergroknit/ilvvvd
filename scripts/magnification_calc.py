#!/usr/bin/env python3
"""Telescope magnification, exit pupil, and true-field calculator.

Given a telescope (aperture, focal length) and a set of eyepieces (focal
length, apparent field of view), this tool computes the useful magnification
range, the magnification and exit pupil for each eyepiece, and the resulting
true field of view. It also flags when an exit pupil exceeds the observer's
pupil (wasted light) or falls below the diffraction/floaters regime.

Formulas
--------
  magnification = telescope_focal_length / eyepiece_focal_length
  exit_pupil   = aperture / magnification  (mm)
  true_field   = apparent_field / magnification  (deg)
  max_useful_mag ~ 2 * aperture_mm (Dawes-ish practical limit)
  min_useful_mag gives exit_pupil <= observer eye pupil (~7 mm for dark sky)

Foundations: Dawes (1867) #23, Rayleigh (1879) #24, Kitchin (2013) #21. See RESEARCH-PAPER-KNOWLEDGE-BRAIN.md.

CLI: python -m scripts.magnification_calc --aperture 203 --focal 1200 --eyepieces 25,14,9,6
"""

from __future__ import annotations

import argparse
import json
from typing import Any, Dict, List, Optional

from .utils import clamp, get_logger, round_to

_LOG = get_logger("astro-advisor.magnification")


def magnification(telescope_focal_length_mm: float,
                  eyepiece_focal_length_mm: float) -> float:
    return telescope_focal_length_mm / eyepiece_focal_length_mm


def exit_pupil(aperture_mm: float, magnification_value: float) -> float:
    return aperture_mm / magnification_value


def true_field(apparent_field_deg: float, magnification_value: float) -> float:
    return apparent_field_deg / magnification_value


def useful_magnification_range(aperture_mm: float,
                               eye_pupil_mm: float = 7.0) -> Dict[str, float]:
    """Practical useful magnification range for a telescope of given aperture.

    Minimum magnification keeps the exit pupil at or below the eye pupil so no
    light is wasted; maximum is roughly 2x aperture in mm (a widely used
    practical ceiling, above which empty magnification dominates).
    """
    min_mag = aperture_mm / eye_pupil_mm
    max_mag = 2.0 * aperture_mm
    return {"min_useful": round_to(min_mag, 1),
            "max_useful": round_to(max_mag, 1),
            "eye_pupil_mm": eye_pupil_mm}


def eyepiece_analysis(aperture_mm: float, telescope_focal_length_mm: float,
                      eyepieces: List[Dict[str, Any]],
                      eye_pupil_mm: float = 7.0) -> List[Dict[str, Any]]:
    """Analyze a list of eyepieces against a telescope.

    Each eyepiece dict requires ``focal_length_mm`` and ``apparent_field_degrees``.
    """
    useful = useful_magnification_range(aperture_mm, eye_pupil_mm)
    results: List[Dict[str, Any]] = []
    for ep in eyepieces:
        fl = float(ep["focal_length_mm"])
        afov = float(ep.get("apparent_field_degrees", 60.0))
        mag = magnification(telescope_focal_length_mm, fl)
        ep_pupil = exit_pupil(aperture_mm, mag)
        tfov = true_field(afov, mag)
        flags: List[str] = []
        if ep_pupil > eye_pupil_mm:
            flags.append(
                f"Exit pupil {round_to(ep_pupil,1)}mm exceeds eye pupil {eye_pupil_mm}mm; "
                "light wasted — too low a power for this scope.")
        if mag > useful["max_useful"]:
            flags.append(
                f"Magnification {round_to(mag,0)}x exceeds practical max "
                f"{useful['max_useful']}x; likely empty magnification.")
        if ep_pupil < 0.5:
            flags.append(
                "Exit pupil below 0.5mm: floaters and diffraction effects become intrusive.")
        results.append({
            "focal_length_mm": fl,
            "apparent_field_degrees": afov,
            "magnification": round_to(mag, 1),
            "exit_pupil_mm": round_to(ep_pupil, 2),
            "true_field_degrees": round_to(tfov, 3),
            "use_case": _use_case(mag, useful),
            "flags": flags,
        })
    return results


def _use_case(mag: float, useful: Dict[str, float]) -> str:
    if mag < useful["min_useful"] * 1.05:
        return "Rich-field / wide-field sweeps; finder-like views."
    if mag < (useful["min_useful"] + useful["max_useful"]) / 3.0:
        return "General deep-sky and large open clusters."
    if mag < (useful["min_useful"] + useful["max_useful"]) * 2.0 / 3.0:
        return "Globular clusters, planetary nebulae, smaller galaxies."
    return "Planetary and lunar detail; tight double stars (when seeing allows)."


def telescope_summary(aperture_mm: float, telescope_focal_length_mm: float,
                      eye_pupil_mm: float = 7.0) -> Dict[str, Any]:
    useful = useful_magnification_range(aperture_mm, eye_pupil_mm)
    focal_ratio = telescope_focal_length_mm / aperture_mm
    # Dawes' limit (arcsec) = 116 / aperture_mm.
    dawes = 116.0 / aperture_mm
    # Resolving power (Rayleigh) arcsec = 138 / aperture_mm (lambda~550nm).
    rayleigh = 138.0 / aperture_mm
    # Light grasp relative to dark-adapted eye (7mm pupil): (D/d)^2.
    grasp = (aperture_mm / eye_pupil_mm) ** 2
    return {
        "aperture_mm": aperture_mm,
        "focal_length_mm": telescope_focal_length_mm,
        "focal_ratio": round_to(focal_ratio, 2),
        "dawes_limit_arcsec": round_to(dawes, 3),
        "rayleigh_limit_arcsec": round_to(rayleigh, 3),
        "light_grasp_vs_eye": round_to(grasp, 1),
        "useful_magnification_range": useful,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Telescope magnification and eyepiece analyzer.")
    parser.add_argument("--aperture", type=float, required=True, help="Aperture in mm.")
    parser.add_argument("--focal", type=float, required=True, help="Focal length in mm.")
    parser.add_argument("--eyepieces", help="Comma list of eyepiece focal lengths in mm (e.g. 25,14,9).")
    parser.add_argument("--afov", default="60", help="Comma list of apparent FOV degrees matching eyepieces.")
    parser.add_argument("--eye-pupil", type=float, default=7.0, help="Observer eye pupil in mm (default 7).")
    args = parser.parse_args()

    summary = telescope_summary(args.aperture, args.focal, args.eye_pupil)
    eps: List[Dict[str, Any]] = []
    if args.eyepieces:
        fls = [float(x) for x in args.eyepieces.split(",") if x.strip()]
        afovs = [float(x) for x in args.afov.split(",") if x.strip()]
        while len(afovs) < len(fls):
            afovs.append(60.0)
        eps = [{"focal_length_mm": fl, "apparent_field_degrees": af}
               for fl, af in zip(fls, afovs)]
    analysis = eyepiece_analysis(args.aperture, args.focal, eps, args.eye_pupil)

    print(json.dumps({"telescope": summary, "eyepieces": analysis}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
