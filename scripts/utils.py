#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""Shared utilities for the amateur-astronomy observation advisor tools.

Provides:
  * A structured, dependency-free logging helper.
  * Astronomical constants used across calculators.
  * Small numeric / formatting helpers.

Everything here is deliberately written with the Python standard library only,
so the skill runs in any minimal environment without extra installs.
"""

from __future__ import annotations

import json
import logging
import math
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Optional


# ---------------------------------------------------------------------------
# Astronomical constants
# ---------------------------------------------------------------------------
# Mean angular diameter of the Moon as seen from Earth, in degrees.
MOON_MEAN_ANGULAR_DIAMETER_DEG = 0.5189
# Earth equatorial radius, metres.
EARTH_EQUATORIAL_RADIUS_M = 6_378_137.0
# Mean sidereal day in solar seconds.
SIDEREAL_DAY_SECONDS = 86_164.0905
# Astronomical unit, metres.
AU_M = 149_597_870_700.0
# Obliquity of the ecliptic (mean value, degrees) — sufficient for the
# equatorial-to-horizontal transforms used by this skill.
OBLIQUITY_DEG = 23.4393


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
_LOGGER_CACHE: Dict[str, logging.Logger] = {}


def get_logger(name: str = "astro-advisor", level: str = "INFO",
               fmt: str = "json") -> logging.Logger:
    """Return a configured logger.

    A small JSON formatter is used when ``fmt == "json"``; otherwise a plain
    human-readable line is emitted. Loggers are cached so repeated calls do
    not stack duplicate handlers.
    """
    if name in _LOGGER_CACHE:
        return _LOGGER_CACHE[name]

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        if fmt.lower() == "json":
            handler.setFormatter(_JsonFormatter())
        else:
            handler.setFormatter(
                logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
            )
        logger.addHandler(handler)

    _LOGGER_CACHE[name] = logger
    return logger


class _JsonFormatter(logging.Formatter):
    """Minimal JSON log record formatter."""

    def format(self, record: logging.LogRecord) -> str:
        payload: Dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Numeric helpers
# ---------------------------------------------------------------------------
def clamp(value: float, low: float, high: float) -> float:
    """Clamp ``value`` to the inclusive ``[low, high]`` range."""
    return max(low, min(high, value))


def deg_to_rad(deg: float) -> float:
    return math.radians(deg)


def rad_to_deg(rad: float) -> float:
    return math.degrees(rad)


def normalize_hours(hours: float) -> float:
    """Normalize an hour angle / right-ascension value to [0, 24)."""
    return hours % 24.0


def normalize_deg(deg: float) -> float:
    """Normalize an angle in degrees to [0, 360)."""
    return deg % 360.0


def safe_float(value: Any, default: Optional[float] = None) -> Optional[float]:
    """Convert ``value`` to float, returning ``default`` on failure."""
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def hms_to_hours(hms: str) -> float:
    """Convert an ``"HH:MM:SS"`` (or ``"HH MM SS"``) string to decimal hours."""
    parts = hms.replace(":", " ").split()
    h = float(parts[0]) if len(parts) > 0 else 0.0
    m = float(parts[1]) if len(parts) > 1 else 0.0
    s = float(parts[2]) if len(parts) > 2 else 0.0
    return h + m / 60.0 + s / 3600.0


def dms_to_degrees(dms: str) -> float:
    """Convert a ``"DD:MM:SS"`` or ``"±DD MM SS"`` string to decimal degrees."""
    sign = 1.0
    s = dms.strip()
    if s.startswith("+"):
        s = s[1:]
    elif s.startswith("-"):
        sign = -1.0
        s = s[1:]
    parts = s.replace(":", " ").split()
    d = float(parts[0]) if len(parts) > 0 else 0.0
    m = float(parts[1]) if len(parts) > 1 else 0.0
    sec = float(parts[2]) if len(parts) > 2 else 0.0
    return sign * (d + m / 60.0 + sec / 3600.0)


def hours_to_hms(hours: float) -> str:
    """Format decimal hours as ``HH:MM:SS``."""
    hours = normalize_hours(hours)
    h = int(hours)
    m_full = (hours - h) * 60.0
    m = int(m_full)
    s = round((m_full - m) * 60.0)
    if s == 60:
        s = 0
        m += 1
    if m == 60:
        m = 0
        h += 1
    return f"{h:02d}:{m:02d}:{s:02d}"


def degrees_to_dms(deg: float) -> str:
    """Format signed decimal degrees as ``±DD:MM:SS``."""
    sign = "+" if deg >= 0 else "-"
    deg = abs(deg)
    d = int(deg)
    m_full = (deg - d) * 60.0
    m = int(m_full)
    s = round((m_full - m) * 60.0)
    if s == 60:
        s = 0
        m += 1
    if m == 60:
        m = 0
        d += 1
    return f"{sign}{d:02d}:{m:02d}:{s:02d}"


def round_to(value: float, digits: int = 2) -> float:
    return round(value, digits)


def dump_json(obj: Any, indent: int = 2) -> str:
    return json.dumps(obj, indent=indent, ensure_ascii=False, default=str)
