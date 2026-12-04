#!/usr/bin/env python3
"""Astrophotography exposure / stacking / SNR calculator.

Helps plan sub-exposure length and the number of sub-frames to stack for a
target signal-to-noise ratio (SNR), using the standard additive-noise model
that underlies image stacking theory (Berry & Burnell 2005; Covington 2018).

Model
-----
Per-sub-frame noise sources add in quadrature:
  sigma_total^2 = sigma_signal^2 + sigma_sky^2 + sigma_read^2 + sigma_dark^2
where:
  sigma_signal = sqrt(N_signal)        (Poisson shot noise of the object)
  sigma_sky    = sqrt(N_sky)           (Poisson sky background)
  sigma_read   = read_noise            (per sub, electrons RMS)
  sigma_dark   = sqrt(dark_current * t)(thermal)

Signal grows linearly with total integration time T = N * t_sub; combined
noise grows with sqrt(T) for sky/shot-limited regimes, so SNR ~ sqrt(T).
This tool computes:
  * per-sub SNR for a chosen sub length,
  * total SNR after stacking N subs (sigma-clipped mean noise scales 1/sqrt(N)),
  * the N required to reach a target SNR.

All rates are in electrons per second unless noted.

Foundations: Berry & Burnell (2005) #14, Howell (2006) #15. See RESEARCH-PAPER-KNOWLEDGE-BRAIN.md.

CLI: python -m scripts.exposure_stack_calc --signal-rate 5 --sky-rate 80 --read-noise 2.5 --dark 0.01 --sub 60 --target-snr 50
"""

from __future__ import annotations

import argparse
import json
import math
from typing import Any, Dict

from .utils import get_logger, round_to

_LOG = get_logger("astro-advisor.snrcalc")


def per_sub_noise(signal_e: float, sky_e: float, read_noise: float,
                  dark_e: float) -> float:
    """Total noise (electrons RMS) for one sub-frame."""
    return math.sqrt(signal_e + sky_e + read_noise ** 2 + dark_e)


def snr_per_sub(signal_rate: float, sky_rate: float, read_noise: float,
                dark_current: float, t_sub: float) -> Dict[str, Any]:
    signal_e = signal_rate * t_sub
    sky_e = sky_rate * t_sub
    dark_e = dark_current * t_sub
    noise = per_sub_noise(signal_e, sky_e, read_noise, dark_e)
    snr = signal_e / noise if noise > 0 else 0.0
    return {
        "t_sub_seconds": t_sub,
        "signal_electrons": round_to(signal_e, 2),
        "sky_electrons": round_to(sky_e, 2),
        "dark_electrons": round_to(dark_e, 4),
        "total_noise_electrons": round_to(noise, 4),
        "snr_per_sub": round_to(snr, 2),
        "regime": _regime(signal_e, sky_e, read_noise, dark_e),
    }


def snr_after_stacking(signal_rate: float, sky_rate: float, read_noise: float,
                       dark_current: float, t_sub: float,
                       n_subs: int) -> Dict[str, Any]:
    per = snr_per_sub(signal_rate, sky_rate, read_noise, dark_current, t_sub)
    total_t = n_subs * t_sub
    # Stacked (mean) noise scales as 1/sqrt(N) for independent subs.
    stacked_noise = per["total_noise_electrons"] / math.sqrt(n_subs)
    total_signal = signal_rate * total_t / n_subs  # mean sub signal
    snr = (signal_rate * t_sub * math.sqrt(n_subs)) / per["total_noise_electrons"]
    return {
        "n_subs": n_subs,
        "t_sub_seconds": t_sub,
        "total_integration_seconds": total_t,
        "total_integration_hours": round_to(total_t / 3600.0, 3),
        "stacked_snr": round_to(snr, 2),
        "per_sub": per,
    }


def subs_for_target_snr(signal_rate: float, sky_rate: float, read_noise: float,
                        dark_current: float, t_sub: float,
                        target_snr: float) -> Dict[str, Any]:
    """How many subs of length t_sub are needed to reach target_snr?"""
    per = snr_per_sub(signal_rate, sky_rate, read_noise, dark_current, t_sub)
    if per["snr_per_sub"] <= 0:
        return {"target_snr": target_snr, "n_subs_required": None,
                "note": "Signal too low to compute."}
    # snr_stack = snr_per_sub * sqrt(N)  ->  N = (target/snr_per_sub)^2
    n = math.ceil((target_snr / per["snr_per_sub"]) ** 2)
    n = max(1, n)
    detail = snr_after_stacking(signal_rate, sky_rate, read_noise, dark_current,
                                t_sub, n)
    return {
        "target_snr": target_snr,
        "n_subs_required": n,
        "t_sub_seconds": t_sub,
        "total_integration_seconds": n * t_sub,
        "total_integration_hours": round_to(n * t_sub / 3600.0, 3),
        "achieved_snr": detail["stacked_snr"],
        "regime": per["regime"],
        "guidance": _stacking_guidance(per["regime"], t_sub, n),
    }


def _regime(signal_e: float, sky_e: float, read_noise: float,
            dark_e: float) -> str:
    sky_var = sky_e
    read_var = read_noise ** 2
    dark_var = dark_e
    dominant = max(sky_var, read_var, dark_var)
    if dominant == sky_var:
        return "sky-limited"
    if dominant == read_var:
        return "read-noise-limited"
    return "dark-current-limited"


def _stacking_guidance(regime: str, t_sub: float, n: int) -> str:
    if regime == "read-noise-limited":
        return ("Read noise dominates — use longer sub-exposures (if sky allows) to "
                "swamp read noise, then stack fewer subs; many short subs waste "
                "dynamic range on read noise.")
    if regime == "sky-limited":
        return (f"Sky background dominates — sub length of ~{t_sub}s is reasonable; "
                f"SNR improves with sqrt(N), so stacking {n} subs yields the target. "
                "Consider a narrower filter or darker site to reduce sky noise.")
    return ("Dark current dominates — cool the sensor more and/or use dark frames; "
            "longer subs help less than reducing dark current.")


def optimal_sub_length(sky_rate: float, read_noise: float,
                       dark_current: float,
                       swamp_factor: float = 5.0) -> Dict[str, Any]:
    """Heuristic 'swamp the read noise' sub length.

    Choose t_sub so that sky+dark variance >= swamp_factor * read_noise^2.
    This is the standard rule for sky-limited imaging: make the background
    swamp the read noise so stacking efficiency is high.
    """
    target_var = swamp_factor * read_noise ** 2
    rate = sky_rate + dark_current  # e-/s of accumulating variance
    if rate <= 0:
        return {"optimal_t_sub_seconds": None,
                "note": "No sky/dark rate supplied; cannot estimate."}
    t = target_var / rate
    return {
        "optimal_t_sub_seconds": round_to(t, 1),
        "swamp_factor": swamp_factor,
        "rationale": (f"Sub length so sky+dark variance ~= {swamp_factor}x read-noise "
                      "variance, placing the rig in the sky-limited regime where "
                      "stacking is most efficient."),
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Astrophotography exposure/stacking/SNR calculator.")
    p.add_argument("--signal-rate", type=float, required=True, help="Object signal rate (e-/s).")
    p.add_argument("--sky-rate", type=float, required=True, help="Sky background rate (e-/s).")
    p.add_argument("--read-noise", type=float, required=True, help="Read noise (e- RMS).")
    p.add_argument("--dark", type=float, default=0.01, help="Dark current (e-/s, default 0.01).")
    p.add_argument("--sub", type=float, required=True, help="Sub-exposure length (s).")
    p.add_argument("--n", type=int, default=1, help="Number of subs to stack.")
    p.add_argument("--target-snr", type=float, help="Target stacked SNR; computes required N.")
    p.add_argument("--optimal-sub", action="store_true", help="Print optimal sub length to swamp read noise.")
    args = p.parse_args()

    out: Dict[str, Any] = {}
    out["per_sub"] = snr_per_sub(args.signal_rate, args.sky_rate, args.read_noise,
                                 args.dark, args.sub)
    out["stacked"] = snr_after_stacking(args.signal_rate, args.sky_rate,
                                        args.read_noise, args.dark, args.sub, args.n)
    if args.target_snr:
        out["target_plan"] = subs_for_target_snr(args.signal_rate, args.sky_rate,
                                                 args.read_noise, args.dark,
                                                 args.sub, args.target_snr)
    if args.optimal_sub:
        out["optimal_sub_length"] = optimal_sub_length(args.sky_rate, args.read_noise,
                                                       args.dark)
    print(json.dumps(out, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
