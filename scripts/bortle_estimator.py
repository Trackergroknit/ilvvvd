#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Bortle Dark-Sky Scale estimator and reference.

Estimates the Bortle class of an observing site from one of several signals:
  * naked-eye limiting magnitude (NELM),
  * sky brightness in magnitudes per square arcsecond (mag/arcsec^2), or
  * a population-density / distance proxy.

The Bortle scale (Bortle 2001, Sky & Telescope) classifies sky quality from
class 1 (darkest natural skies) to class 9 (inner-city sky). This tool maps
the three input signals onto the canonical scale and returns the class, a
descriptive label, what is visible, and observing implications.

Foundations: Bortle (2001) #8 (scale), Cinzano et al. (2001) #9 (sky brightness), Garstang (1989) #10 (pop-density proxy). See RESEARCH-PAPER-KNOWLEDGE-BRAIN.md.

CLI: python -m scripts.bortle_estimator --nelm 6.5
     python -m scripts.bortle_estimator --mpsas 21.8
"""

from __future__ import annotations

import argparse
import json
from typing import Any, Dict, List, Optional

from .utils import clamp, get_logger

_LOG = get_logger("astro-advisor.bortle")

# Canonical Bortle scale table. Columns: class, label, NELM range, sky
# brightness (mag/arcsec^2) range, color description, what is visible.
_BORTLE_TABLE: List[Dict[str, Any]] = [
    {
        "class": 1, "label": "Excellent dark sky",
        "nelm_min": 7.6, "nelm_max": 8.0,
        "mpsas_min": 22.0, "mpsas_max": 22.0,
        "color": "Black",
        "visible": "M33 direct vision, zodiacal light and gegenschein obvious, Milky Way casts shadows.",
        "deep_sky_favorable": True,
    },
    {
        "class": 2, "label": "Truly dark",
        "nelm_min": 7.1, "nelm_max": 7.5,
        "mpsas_min": 21.8, "mpsas_max": 21.99,
        "color": "Gray",
        "visible": "M33 easy with averted vision, zodiacal light visible, Milky Way structured.",
        "deep_sky_favorable": True,
    },
    {
        "class": 3, "label": "Rural sky",
        "nelm_min": 6.6, "nelm_max": 7.0,
        "mpsas_min": 21.6, "mpsas_max": 21.79,
        "color": "Gray",
        "visible": "Milky Way shows structure; M33 visible with averted vision; some light domes on horizon.",
        "deep_sky_favorable": True,
    },
    {
        "class": 4, "label": "Rural/suburban transition",
        "nelm_min": 6.1, "nelm_max": 6.5,
        "mpsas_min": 21.3, "mpsas_max": 21.59,
        "color": "Gray-green",
        "visible": "Milky Way visible well above horizon; light domes obvious in several directions.",
        "deep_sky_favorable": True,
    },
    {
        "class": 5, "label": "Suburban sky",
        "nelm_min": 5.6, "nelm_max": 6.0,
        "mpsas_min": 20.8, "mpsas_max": 21.29,
        "color": "Blue-gray",
        "visible": "Milky Way faintly visible near zenith; M33 hard; scattered light domes.",
        "deep_sky_favorable": "marginal",
    },
    {
        "class": 6, "label": "Bright suburban sky",
        "nelm_min": 5.1, "nelm_max": 5.5,
        "mpsas_min": 20.3, "mpsas_max": 20.79,
        "color": "Blue",
        "visible": "Milky Way only hinted at overhead; M33 invisible; constellations simple.",
        "deep_sky_favorable": False,
    },
    {
        "class": 7, "label": "Suburban/urban transition",
        "nelm_min": 4.6, "nelm_max": 5.0,
        "mpsas_min": 19.5, "mpsas_max": 20.29,
        "color": "Blue-white",
        "visible": "Milky Way invisible; light domes in many directions; only brighter Messier objects.",
        "deep_sky_favorable": False,
    },
    {
        "class": 8, "label": "City sky",
        "nelm_min": 4.1, "nelm_max": 4.5,
        "mpsas_min": 18.5, "mpsas_max": 19.49,
        "color": "White",
        "visible": "Sky brightly lit; only the Pleiades and bright clusters glimpsed; constellations obvious.",
        "deep_sky_favorable": False,
    },
    {
        "class": 9, "label": "Inner-city sky",
        "nelm_min": 4.0, "nelm_max": 4.0,
        "mpsas_min": 18.0, "mpsas_max": 18.49,
        "color": "White",
        "visible": "Entire sky lit; few stars visible; deep-sky observation essentially impossible.",
        "deep_sky_favorable": False,
    },
]


def _from_nelm(nelm: float) -> Optional[Dict[str, Any]]:
    for entry in _BORTLE_TABLE:
        if entry["nelm_min"] <= nelm <= entry["nelm_max"]:
            return entry
    if nelm >= 7.6:
        return _BORTLE_TABLE[0]
    if nelm <= 4.0:
        return _BORTLE_TABLE[-1]
    return None


def _from_mpsas(mpsas: float) -> Optional[Dict[str, Any]]:
    for entry in _BORTLE_TABLE:
        if entry["mpsas_min"] <= mpsas <= entry["mpsas_max"]:
            return entry
    if mpsas >= 22.0:
        return _BORTLE_TABLE[0]
    if mpsas <= 18.0:
        return _BORTLE_TABLE[-1]
    return None


def _from_population_density(density_per_km2: float) -> Dict[str, Any]:
    """Rough proxy: rural < 50, suburban 50-500, urban 500-5000, city > 5000."""
    if density_per_km2 < 50:
        return _BORTLE_TABLE[2]
    if density_per_km2 < 150:
        return _BORTLE_TABLE[4]
    if density_per_km2 < 500:
        return _BORTLE_TABLE[5]
    if density_per_km2 < 5000:
        return _BORTLE_TABLE[7]
    return _BORTLE_TABLE[8]


def estimate_bortle(nelm: Optional[float] = None,
                    mpsas: Optional[float] = None,
                    population_density_per_km2: Optional[float] = None
                    ) -> Dict[str, Any]:
    """Estimate the Bortle class from whichever signal is supplied.

    Preference: sky brightness (mpsas) > NELM > population-density proxy.
    """
    entry: Optional[Dict[str, Any]] = None
    signal = None
    if mpsas is not None:
        entry = _from_mpsas(mpsas)
        signal = f"sky brightness {mpsas} mag/arcsec^2"
    elif nelm is not None:
        entry = _from_nelm(nelm)
        signal = f"NELM {nelm}"
    elif population_density_per_km2 is not None:
        entry = _from_population_density(population_density_per_km2)
        signal = f"population density {population_density_per_km2}/km^2 (proxy)"
    else:
        raise ValueError("Provide one of nelm, mpsas, or population_density_per_km2")

    if entry is None:
        # Should not happen given clamping, but keep a safe default.
        entry = _BORTLE_TABLE[4]
        _LOG.warning("Bortle estimate fell outside known ranges; defaulted to class 5")

    favorable = entry["deep_sky_favorable"]
    guidance = (
        "Excellent for faint deep-sky work; maximize aperture and dark adaptation."
        if favorable is True else
        "Marginal for deep-sky: favor bright clusters, globulars, and planetary nebulae; "
        "use narrowband/LPR filters."
        if favorable == "marginal" else
        "Deep-sky is severely limited: favor the Moon, planets, double stars, and "
        "bright open clusters. Consider traveling to a darker site."
    )

    return {
        "bortle_class": entry["class"],
        "label": entry["label"],
        "sky_color": entry["color"],
        "nelm_range": [entry["nelm_min"], entry["nelm_max"]],
        "mpsas_range": [entry["mpsas_min"], entry["mpsas_max"]],
        "what_is_visible": entry["visible"],
        "deep_sky_favorable": favorable,
        "guidance": guidance,
        "input_signal": signal,
        "methodology": "Bortle Dark-Sky Scale (Bortle 2001, Sky & Telescope)",
    }


def bortle_reference() -> List[Dict[str, Any]]:
    """Return the full canonical Bortle scale table."""
    return [
        {
            "class": e["class"], "label": e["label"], "color": e["color"],
            "nelm_range": [e["nelm_min"], e["nelm_max"]],
            "mpsas_range": [e["mpsas_min"], e["mpsas_max"]],
            "what_is_visible": e["visible"],
        }
        for e in _BORTLE_TABLE
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Estimate the Bortle Dark-Sky class of a site.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--nelm", type=float, help="Naked-eye limiting magnitude.")
    group.add_argument("--mpsas", type=float, help="Sky brightness in mag/arcsec^2.")
    group.add_argument("--pop-density", type=float, help="Population density per km^2 (proxy).")
    parser.add_argument("--table", action="store_true", help="Print the full Bortle reference table instead.")
    args = parser.parse_args()

    if args.table:
        print(json.dumps(bortle_reference(), indent=2, default=str))
        return 0

    if args.nelm is not None:
        result = estimate_bortle(nelm=args.nelm)
    elif args.mpsas is not None:
        result = estimate_bortle(mpsas=args.mpsas)
    else:
        result = estimate_bortle(population_density_per_km2=args.pop_density)
    print(json.dumps(result, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
