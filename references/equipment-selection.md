# Equipment Selection — Telescope Optical-Design Trade-offs

> Methodology: **Telescope optical-design trade-off framework** (refractor / reflector / catadioptric; aperture–focal-length theory).
> Sources: Harrington *Star Ware* (2011); Kitchin *Telescopes and Techniques* (2013); Dickinson & Dyer *Backyard Astronomer's Guide* (2001); Covington *How to Use a Computerized Telescope* (2007).

## The three optical families

| Family | Strengths | Weaknesses | Best for |
|--------|-----------|------------|----------|
| **Refractor** (lens) | No central obstruction → highest per-aperture contrast; sealed tube; rugged; no collimation | Chromatic aberration in cheap achromats; cost/weight rise fast above ~120 mm | Lunar/planetary, double stars, wide-field; solar (with certified filter); astrophotography with premium apochromats |
| **Reflector** (Newtonian) | Most aperture per dollar; no chromatic aberration; large apertures affordable | Open tube (dust, dew); requires regular collimation; large secondary reduces contrast slightly | Deep-sky visual; large-aperture DSO astrophotography; Dobsonian mount for visual |
| **Catadioptric** (Schmidt-Cassegrain / Maksutov) | Compact tube for long focal length; sealed tube; versatile; goto-friendly | Long cooldown (thermal equilibrium); higher f-ratio narrows field; central obstruction lowers contrast | General-purpose; planetary and lunar at long focal length; compact goto imaging |

## Aperture–focal-length theory

- **Aperture (D)** sets light grasp (∝ D²) and resolving power. Dawes' limit: `θ = 116 / D(mm)` arcsec; Rayleigh: `138 / D(mm)` (at 550 nm).
- **Focal length (f)** sets image scale; **focal ratio** `f/D` sets photographic speed and field of view.
- **Fast scopes (f/4–f/5)** give wide fields and short exposures but demand precise collimation and correction; **slow scopes (f/10+)** give high image scale for planets with tighter tolerances.
- **Exit pupil** = `D / magnification` (mm). Match to the observer's dark-adapted pupil (~7 mm); an exit pupil larger than the eye pupil wastes light, below ~0.5 mm floaters and diffraction intrude.

## Mount types

| Mount | Pros | Cons | Use when |
|-------|------|------|----------|
| **Dobsonian (alt-az)** | Cheapest per aperture; intuitive; fast setup | No tracking; manual object location | Pure visual, large aperture |
| **Alt-az (manual/zoom)** | Simple, light | No tracking | Quick look, daytime, grab-and-go |
| **Equatorial** | Tracks the sky with one axis; good for long exposure | Heavier; needs polar alignment | Astrophotography; high-power visual tracking |
| **Goto (EQ or alt-az)** | Finds objects automatically; tracking | Cost; setup/alignment time; power dependency | Beginners; faint targets; imaging |

## Eyepiece selection strategy

1. Provide a low/medium/high trio so the observer can match magnification to **seeing**, not just push power.
2. Low power (~exit pupil near eye pupil) for finding and wide field.
3. Medium power for general deep-sky.
4. High power for planets/lunar/doubles — but only when seeing supports it (see `sky-conditions.md`).
5. Apparent field of view (AFOV) sets comfort and true field: `true_field ≈ AFOV / magnification`.

## Weighted MCDA scoring for recommendations

When choosing among candidates, score each on a 0–100 weighted multi-criteria model and **state the weights used**:

| Criterion | Suggested weight | Notes |
|-----------|------------------|-------|
| Aperture / light grasp | 0.25 | ∝ D² |
| Suitability to primary use | 0.25 | planetary vs deep-sky vs imaging |
| Portability / setup ease | 0.15 | reflects user's transport needs |
| Cost efficiency | 0.15 | aperture per dollar |
| Contrast / optical quality | 0.10 | refractor advantage at small aperture |
| Mount tracking suitability | 0.10 | only if astrophotography is a goal |

Score each criterion 0–1, multiply by weight, sum to 100. Present candidates ranked; recommend the top scorer and explain the trade-off transparently. Never present a single recommendation without showing the alternatives considered.

## Tools

- `scripts/magnification_calc.py` — computes magnification, exit pupil, true field, Dawes/Rayleigh limits, and the useful magnification range for any telescope + eyepiece set. Use it to populate `equipment_recommendation.schema.json` outputs and to flag exit-pupil problems.
- `scripts/tool_registry.py --run magnification_calc` — invoke from the registry.

## Output contract

Produce a JSON object conforming to `assets/schemas/equipment_recommendation.schema.json`: `primary_use`, `candidates[]` with scores, `recommendation`, `eyepiece_strategy`, transparent `reasoning`, and a `disclaimer`.


## Sources applied

See `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md` for full citations. The trade-offs and MCDA here draw on: [#18 Rutten & van Venrooij 1988] (optical design, obstruction/contrast), [#22 Harrington 2011] (equipment MCDA, mounts), [#21 Kitchin 2013] and [#23 Dawes 1867] / [#24 Rayleigh 1879] (resolving limits), [#28 Covington 2007] (goto/polar alignment). The `magnification_calc.py` tool implements Dawes' and Rayleigh's limits directly.
