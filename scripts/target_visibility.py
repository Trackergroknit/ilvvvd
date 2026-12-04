#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""Target visibility / altitude-azimuth calculator.

Given a celestial object's equatorial coordinates (RA, Dec), an observer's
geographic location (latitude, longitude), and a date/time, this tool computes
the object's altitude and azimuth at that instant and its maximum altitude
on that date, using standard spherical-astronomy transforms.

Method
------
1. Compute Local Sidereal Time (LST) from UT and longitude:
   - GMST (degrees) = 280.46061837 + 360.98564736629 * d
     where d = days since J2000 (UT).
   - LST = GMST + longitude (normalized to [0, 360)).
2. Hour angle H = LST - RA (normalized).
3. Convert (H, Dec, lat) -> (altitude, azimuth) via the standard equations:
   - sin(alt) = sin(lat)*sin(dec) + cos(lat)*cos(dec)*cos(H)
   - cos(az)  = (sin(dec) - sin(alt)*sin(lat)) / (cos(alt)*cos(lat))
   - az measured from North, eastward.
4. Maximum altitude on the date occurs at meridian transit (H = 0):
   - max_alt = 90 - |lat - dec|  (for upper culmination).

Foundations: Meeus (1998) #1 (GMST eq. 12.4, transforms); Smart & Green (1977) #2. See RESEARCH-PAPER-KNOWLEDGE-BRAIN.md.

CLI: python -m scripts.target_visibility --ra 5.79 --dec 5.36 --lat 40 --lon -105 --date 2026-08-10T21:00:00
"""

from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from .utils import (
    clamp, degrees_to_dms, get_logger, hms_to_hours, normalize_deg, round_to,
)

_LOG = get_logger("astro-advisor.visibility")

J2000 = datetime(2000, 1, 1, 12, 0, tzinfo=timezone.utc)


def _to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _days_since_j2000(dt_utc: datetime) -> float:
    return (dt_utc - J2000).total_seconds() / 86400.0


def greenwich_mean_sidereal_time_deg(dt_utc: datetime) -> float:
    """Greenwich Mean Sidereal Time in degrees [0, 360)."""
    d = _days_since_j2000(dt_utc)
    gmst = 280.46061837 + 360.98564736629 * d
    return normalize_deg(gmst)


def local_sidereal_time_deg(dt_utc: datetime, longitude_deg: float) -> float:
    """Local Sidereal Time in degrees [0, 360), east longitude positive."""
    return normalize_deg(greenwich_mean_sidereal_time_deg(dt_utc) + longitude_deg)


def equatorial_to_horizontal(ra_deg: float, dec_deg: float, lat_deg: float,
                             lst_deg: float) -> Tuple[float, float]:
    """Convert equatorial (RA, Dec) to horizontal (alt, az) at a given LST.

    Returns (altitude_deg, azimuth_deg) where azimuth is measured from North
    toward East (0=N, 90=E, 180=S, 270=W).
    """
    hour_angle_deg = normalize_deg(lst_deg - ra_deg)
    ha = math.radians(hour_angle_deg)
    dec = math.radians(dec_deg)
    lat = math.radians(lat_deg)

    sin_alt = (math.sin(lat) * math.sin(dec)
               + math.cos(lat) * math.cos(dec) * math.cos(ha))
    sin_alt = clamp(sin_alt, -1.0, 1.0)
    alt = math.asin(sin_alt)

    cos_alt = math.cos(alt)
    if abs(cos_alt) < 1e-12:
        az_deg = 180.0 if sin_alt > 0 else 0.0
    else:
        cos_az = (math.sin(dec) - sin_alt * math.sin(lat)) / (cos_alt * math.cos(lat))
        cos_az = clamp(cos_az, -1.0, 1.0)
        az = math.acos(cos_az)
        # acos returns [0, pi]. The object is on the western side of the
        # meridian when the hour angle is in (0, 180) (it has passed transit
        # and is setting), which places azimuth in the west (180..360). When
        # the hour angle is in (180, 360) (equivalently negative, rising
        # before transit), azimuth is in the east (0..180).
        if hour_angle_deg > 180.0:
            az = (2.0 * math.pi) - az
        az_deg = normalize_deg(math.degrees(az))
    return math.degrees(alt), az_deg


def meridian_transit_max_altitude(dec_deg: float, lat_deg: float) -> float:
    """Maximum altitude at upper culmination: 90 - |lat - dec|."""
    return 90.0 - abs(lat_deg - dec_deg)


def transit_time_utc(ra_deg: float, longitude_deg: float,
                     date: datetime) -> Optional[datetime]:
    """Approximate UT of meridian transit (H = 0) on the given date."""
    date_utc = _to_utc(date)
    # Search at 1-hour resolution then refine at 1-minute.
    base = date_utc.replace(hour=0, minute=0, second=0, microsecond=0)
    best: Optional[datetime] = None
    best_ha = None
    for minutes in range(0, 24 * 60, 1):
        t = base + __import__("datetime").timedelta(minutes=minutes)
        lst = local_sidereal_time_deg(t, longitude_deg)
        ha = normalize_deg(lst - ra_deg)
        ha_signed = ha if ha <= 180 else ha - 360
        if best is None or abs(ha_signed) < abs(best_ha):
            best = t
            best_ha = ha_signed
    return best


def target_visibility(ra_hours: float, dec_deg: float, lat_deg: float,
                      lon_deg: float, dt: datetime,
                      min_altitude: float = 30.0) -> Dict[str, Any]:
    """Full visibility report for a single target at a single instant."""
    dt_utc = _to_utc(dt)
    ra_deg = normalize_deg(ra_hours * 15.0)
    lst = local_sidereal_time_deg(dt_utc, lon_deg)
    alt, az = equatorial_to_horizontal(ra_deg, dec_deg, lat_deg, lst)
    max_alt = meridian_transit_max_altitude(dec_deg, lat_deg)
    transit = transit_time_utc(ra_deg, lon_deg, dt_utc)
    above_horizon = alt > 0.0
    observable = alt >= min_altitude

    # Circumpolarity: the object never sets when max altitude at lower
    # culmination is positive, i.e. |lat + dec| > 90 with same sign.
    circumpolar = (lat_deg > 0 and dec_deg > (90.0 - lat_deg)) or \
                  (lat_deg < 0 and dec_deg < (-90.0 - lat_deg))

    return {
        "datetime_utc": dt_utc.isoformat(),
        "ra_hours": round_to(ra_hours, 5),
        "dec_degrees": round_to(dec_deg, 4),
        "latitude": lat_deg,
        "longitude": lon_deg,
        "lst_degrees": round_to(lst, 4),
        "altitude_degrees": round_to(alt, 3),
        "azimuth_degrees": round_to(az, 3),
        "max_altitude_degrees": round_to(max_alt, 3),
        "meridian_transit_utc": transit.isoformat() if transit else None,
        "above_horizon": above_horizon,
        "observable": observable,
        "min_altitude_degrees": min_altitude,
        "circumpolar": bool(circumpolar),
        "altitude_str": degrees_to_dms(alt),
    }


def best_observing_window(ra_hours: float, dec_deg: float, lat_deg: float,
                          lon_deg: float, date: datetime,
                          min_altitude: float = 30.0) -> Dict[str, Any]:
    """Find the best observing window (altitude >= min) on a given date."""
    dt_utc = _to_utc(date).replace(hour=0, minute=0, second=0, microsecond=0)
    from datetime import timedelta
    samples: List[Dict[str, Any]] = []
    for minutes in range(0, 24 * 60, 15):
        t = dt_utc + timedelta(minutes=minutes)
        rep = target_visibility(ra_hours, dec_deg, lat_deg, lon_deg, t, min_altitude)
        samples.append({"time_utc": t.isoformat(), "alt": rep["altitude_degrees"]})

    observable = [s for s in samples if s["alt"] >= min_altitude]
    if not observable:
        return {
            "date_utc": dt_utc.date().isoformat(),
            "observable": False,
            "window_start_utc": None,
            "window_end_utc": None,
            "peak_altitude": max(s["alt"] for s in samples),
            "guidance": "Target does not reach the minimum altitude on this date.",
        }
    return {
        "date_utc": dt_utc.date().isoformat(),
        "observable": True,
        "window_start_utc": observable[0]["time_utc"],
        "window_end_utc": observable[-1]["time_utc"],
        "peak_altitude": max(s["alt"] for s in samples),
        "samples": samples,
        "guidance": (
            f"Target is at or above {min_altitude}° between the window start and end; "
            "observe nearest the peak for the best contrast."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute target visibility.")
    parser.add_argument("--ra", required=True, help="Right ascension in hours (e.g. 5.79 or '05:35:17').")
    parser.add_argument("--dec", required=True, help="Declination in degrees (e.g. 5.36 or '+05:21:57').")
    parser.add_argument("--lat", type=float, required=True, help="Observer latitude (deg).")
    parser.add_argument("--lon", type=float, required=True, help="Observer longitude (deg, east +).")
    parser.add_argument("--date", help="ISO datetime (UTC assumed if naive).")
    parser.add_argument("--min-alt", type=float, default=30.0, help="Minimum altitude (deg).")
    parser.add_argument("--window", action="store_true", help="Compute best observing window over the date.")
    args = parser.parse_args()

    if ":" in args.ra or " " in args.ra:
        ra = hms_to_hours(args.ra)
    else:
        ra = float(args.ra)

    if ":" in args.dec or " " in args.dec:
        from .utils import dms_to_degrees
        dec = dms_to_degrees(args.dec)
    else:
        dec = float(args.dec)

    dt = datetime.fromisoformat(args.date) if args.date else datetime.now(timezone.utc)

    if args.window:
        result = best_observing_window(ra, dec, args.lat, args.lon, dt, args.min_alt)
    else:
        result = target_visibility(ra, dec, args.lat, args.lon, dt, args.min_alt)
    print(json.dumps(result, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



