#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""Moon phase calculator.

Computes the Moon's phase and illuminated fraction for any date using a
well-known low-precision algorithm suitable for amateur observation planning
(accurate to within a few percent of illumination and ~0.1 day of phase).

Method
------
1. Compute the number of days since the J2000 epoch (2000-01-01 12:00 UT).
2. Derive the mean lunar phase using the synodic month length
   (29.530588853 days) referenced to a known new moon (2000-01-06 18:14 UT).
3. Convert the phase angle into a named phase and an illuminated fraction via
   the standard ``(1 - cos(phase)) / 2`` relation.

This is intentionally a closed-form approximation — it avoids heavy
ephemeris dependencies while being more than accurate enough for planning
which night to observe which targets.

Foundations: Meeus (1998) #1 (synodic-month phase model, J2000). See RESEARCH-PAPER-KNOWLEDGE-BRAIN.md.

CLI: python -m scripts.moon_phase --date 2026-08-10
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from typing import Any, Dict

from .utils import get_logger, round_to

_LOG = get_logger("astro-advisor.moon")

# Synodic month (mean), days.
SYNODIC_MONTH = 29.530588853
# Reference new moon: 2000-01-06 18:14 UTC (J2000 epoch's first new moon).
REF_NEW_MOON = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
# J2000 epoch.
J2000 = datetime(2000, 1, 1, 12, 0, tzinfo=timezone.utc)

_PHASE_NAMES = [
    "New Moon",
    "Waxing Crescent",
    "First Quarter",
    "Waxing Gibbous",
    "Full Moon",
    "Waning Gibbous",
    "Last Quarter",
    "Waning Crescent",
]


def _days_since(dt: datetime, ref: datetime) -> float:
    return (dt - ref).total_seconds() / 86400.0


def _to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def moon_phase(dt: datetime) -> Dict[str, Any]:
    """Return moon phase info for ``dt``.

    Returns a dict with: ``phase_name``, ``illumination_percent``,
    ``phase_angle_deg``, ``age_days``, and ``next_new_moon_days``.
    """
    dt_utc = _to_utc(dt)
    days_since_new = _days_since(dt_utc, REF_NEW_MOON)
    age = days_since_new % SYNODIC_MONTH
    phase_fraction = age / SYNODIC_MONTH  # 0..1, 0 = new, 0.5 = full
    phase_angle_deg = phase_fraction * 360.0
    illumination = (1.0 - _cos_deg(phase_angle_deg)) / 2.0

    # Map fractional position to a named phase using 8 bins.
    bin_index = int(round(phase_fraction * 8.0)) % 8
    phase_name = _PHASE_NAMES[bin_index]

    next_new = SYNODIC_MONTH - age

    return {
        "datetime_utc": dt_utc.isoformat(),
        "phase_name": phase_name,
        "illumination_percent": round_to(illumination * 100.0, 1),
        "phase_angle_deg": round_to(phase_angle_deg, 2),
        "age_days": round_to(age, 3),
        "next_new_moon_days": round_to(next_new, 3),
        "synodic_month_days": SYNODIC_MONTH,
    }


def _cos_deg(deg: float) -> float:
    import math
    return math.cos(math.radians(deg))


def is_dark_sky_window(dt: datetime, threshold_percent: float = 30.0) -> Dict[str, Any]:
    """Decide whether the moon offers a dark-sky window for deep-sky work."""
    info = moon_phase(dt)
    dark = info["illumination_percent"] <= threshold_percent
    return {
        **info,
        "dark_sky_friendly": dark,
        "threshold_percent": threshold_percent,
        "guidance": (
            "Good dark-sky window: low lunar interference favors faint deep-sky targets."
            if dark else
            "Bright moon: favor lunar/planetary and double-star targets, or wait for a "
            "darker window (illumination below the threshold)."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute the Moon phase for a date.")
    parser.add_argument("--date", help="ISO date or datetime (UTC assumed if naive).")
    parser.add_argument("--threshold", type=float, default=30.0,
                        help="Illumination %% threshold for a dark-sky window (default 30).")
    args = parser.parse_args()

    if args.date:
        dt = datetime.fromisoformat(args.date)
    else:
        dt = datetime.now(timezone.utc)

    result = is_dark_sky_window(dt, args.threshold)
    print(json.dumps(result, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
