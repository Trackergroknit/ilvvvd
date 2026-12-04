# Astrophotography — Exposure, Stacking & Guiding

> Methodology: **Astrophotography stacking/exposure theory** (signal-to-noise ratio optimization).
> Sources: Berry & Burnell *Handbook of Astronomical Image Processing* (2005); Covington *Digital SLR Astrophotography* (2018); Gendler & Craig *Lessons from the Masters* (2018).

## The core idea: SNR grows with the square root of total integration time

Signal accumulates **linearly** with total exposure time T; combined noise grows with **√T** in the shot/sky-limited regime, so `SNR ∝ √T`. The practical consequence: doubling SNR requires **four times** the integration. There is no shortcut — only more (or better) sub-frames, a darker sky, or a faster scope.

## Noise budget (per sub-frame, electrons)

Noise sources add in **quadrature**:
```
σ_total² = σ_signal² + σ_sky² + σ_read² + σ_dark²
         = N_signal + N_sky + RN² + (dark_current × t)
```
- **Signal shot noise** √(signal electrons) — irreducible.
- **Sky noise** √(sky electrons) — the dominant term under light pollution; reduced by darker sites and narrower filters.
- **Read noise** RN (e⁻ RMS) — per sub, fixed; reduced by longer subs and modern low-RN sensors.
- **Dark current noise** √(dark electrons) — reduced by sensor cooling and dark frames.

## Choose sub-exposure length to "swamp" read noise

The standard rule: pick `t_sub` so the sky+dark variance **exceeds** the read-noise variance by a factor (the **swamp factor**, typically 3–10; 5 is a good default):
```
(sky_rate + dark) × t_sub ≥ swamp_factor × RN²
```
Once read noise is swamped, stacking efficiency is maximal — doubling subs improves SNR by √2. If read noise dominates (very short subs, dark sky, low RN sensor), you waste dynamic range; if sky dominates, longer subs add little and risk over-saturating, so more subs are the lever.

## Stacking math

For N statistically independent sub-frames combined as a **mean (sigma-clipped)**:
```
SNR_stacked = SNR_per_sub × √N
N_required  = (target_SNR / SNR_per_sub)²
```
- Use sigma-clipping to reject satellites, cosmic rays, and wind gusts.
- **Calibration frames are mandatory:** bias/dark flats, darks, flats — they remove bias, thermal, and vignetting before stacking.
- Dither between subs so residual hot pixels and walking noise average out rather than imprint.

## Guiding basics

- **Guiding** corrects periodic-error and polar-alignment drift during long subs so stars stay round.
- **Polar alignment accuracy** sets how long you can expose unguided; with good drift alignment, unguided subs of several minutes are possible at short focal lengths.
- **Guide scope / off-axis guider:** an off-axis guider uses the main scope's light, eliminating flexure; a guide scope is simpler but can flex relative to the main scope.
- **Guide cadence** 1–3 s typical; aggressive aggression settings cause oscillation — start ~0.5–0.7 and tune.

## Planning an imaging session

1. **Choose target** by sky position and Moon (see `target-selection.md`); galaxies/nebulae need a dark Moon.
2. **Pick sub length** with the swamp-the-read-noise rule (`scripts/exposure_stack_calc.py --optimal-sub`).
3. **Decide N** for a target SNR (a sensible deep-sky target is SNR 20–50 on the object; much higher for publication-grade work).
4. **Budget total integration time** = N × t_sub; compare against the available dark window.
5. **Plan calibration frames:** flats at dusk/dawn, darks at the same sensor temperature, bias if the sensor has meaningful read noise.
6. **Sequence:** flats → darks/bias (can be pre-acquired) → light frames in the dark window, dithering every few subs.

## Worked example (sky-limited suburban site)

Signal 5 e⁻/s, sky 80 e⁻/s, read noise 2.5 e⁻, dark 0.01 e⁻/s, t_sub = 60 s:
- Per-sub signal = 300 e⁻, sky = 4800 e⁻ → noise ≈ 71.5 e⁻ → SNR ≈ 4.2 per sub (sky-limited).
- To reach SNR 50: N = (50/4.2)² ≈ 142 subs ≈ 142 × 60 s ≈ 2.37 h total integration.

## Tools

- `scripts/exposure_stack_calc.py` — per-sub SNR, stacked SNR, subs required for a target SNR, and the optimal sub length to swamp read noise.
- `scripts/tool_registry.py --run exposure_stack_calc` — invoke from the registry.

## Output contract

When the user asks for an imaging plan, return a structured object with: regime (sky/read/dark-limited), per-sub SNR, stacked SNR, N required, total integration time, calibration-frame plan, and the swamp-factor rationale. Always note the assumed rates and that real sensor data should refine the estimate.


## Sources applied

See `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`. The noise budget and stacking theory here are from [#14 Berry & Burnell 2005] and [#15 Howell 2006] (the `sigma_total^2 = N_signal + N_sky + RN^2 + N_dark` model and `SNR ~ sqrt(N)`), with sub-exposure and calibration-frame practice from [#16 Covington 2018] and modern sigma-clipping/dithering from [#17 Gendler & Craig 2018]. The `exposure_stack_calc.py` tool implements the Berry & Burnell / Howell equations directly.


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
