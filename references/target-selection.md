# Target Selection Strategy

> Methodology: **Target-selection strategy** based on object type, current sky position, moon phase, and equipment capability.
> Sources: O'Meara *Deep-Sky Companions* (2011); Levy *Guide to Observing and Discovering Comets* (2001); Dickinson *NightWatch* (2006); Learner *Astronomy Through the Telescope* (2010).

## The four-axis selection model

A target is suitable only when it passes all four filters. Score and rank by a composite suitability score (the plan generator implements this).

### 1. Sky position (observability geometry)
- The target must be above the minimum altitude (default 30°) during darkness.
- Observe objects **east of the meridian while rising** (before transit) and **west while setting**; near transit (max altitude) contrast and steadiness are best.
- Use `scripts/target_visibility.py` to compute max altitude, current altitude/azimuth, and the best observing window for the date.
- Circumpolar targets (|lat + dec| > 90, same hemisphere) are available all night; never-rising targets (|lat − dec| > 90) are impossible — exclude them.

### 2. Object type vs. conditions
| Object type | Seeing-sensitive? | Transparency-sensitive? | Moon-sensitive? | Bortle-sensitive? |
|-------------|-------------------|--------------------------|------------------|--------------------|
| Planets, Moon | High | Low | Low | Low |
| Double stars | High | Low | Low | Low |
| Open clusters | Low | Moderate | Moderate | Moderate |
| Globular clusters | Moderate | Moderate | Low–Moderate | Moderate |
| Planetary nebulae | Moderate | Moderate | Low (compact) | Low (filterable) |
| Bright nebulae | Low | High | High (extended) | High |
| Galaxies | Low | High | High | High |
| Comets / meteors | Low | High | High | High |

**Rule:** match the target type to tonight's limiting factor. On a poor-seeing but transparent dark night, chase faint extended DSOs; on a superb-seeing moonlit suburban night, chase planets and doubles.

### 3. Moon phase interference
- Bright moonlight (illumination > ~30%, especially near Full) washes out faint extended objects (nebulae, galaxies).
- Under a bright Moon, **switch to**: the Moon itself, planets, double stars, bright open clusters, and variable-star estimates (AAVSO programs thrive in moonlight).
- Use `scripts/moon_phase.py` to quantify illumination; the plan generator penalizes faint DSO scores under a bright Moon.
- Near **New Moon** is the premium window for galaxies and faint nebulae — plan those sessions around the dark window.

### 4. Equipment capability match
- **Aperture** determines the faintest magnitude reachable and the resolving power.
- **Focal ratio** determines field of view and image scale; wide-field needs short focal length, planetary needs long.
- **Filters:** use OIII/UHC for emission & planetary nebulae, narrowband/LPR for suburban nebulae, color/neutral-density for planets, a certified solar filter for the Sun (mandatory).
- **Exit pupil:** match eyepiece to target — large exit pupil for faint extended, small for planets.

## Composite suitability score (0–100)

For each candidate target compute:
```
score = 100 * (0.40 * alt_score + 0.35 * brightness_score
               + 0.15 * moon_factor + 0.10 * bortle_factor)
```
- `alt_score` = clamp((max_alt − 10) / 50, 0, 1)
- `brightness_score` = clamp((12 − mag) / 10, 0, 1)
- `moon_factor` = 1 − (illum/100) * (0.6 if deep-sky else 0.1)
- `bortle_factor` = 1 − max(0, (bortle − 4)/10) for deep-sky, else 1

Rank descending; present the top candidates with rationale. **State the scoring model** so the ranking is auditable. The plan generator implements exactly this.

## Seasonal and "tonight" catalogs

- For general sessions, lean on the Messier and Caldwell catalogs and O'Meara's *Deep-Sky Companions* descriptions for "what to expect."
- For a specific date, generate candidates by RA near the local sidereal time at midnight (objects transiting around midnight are best placed).
- Always include at least one "easy" target for guaranteed success and one "challenging" target matched to the site/equipment.

## Tools

- `scripts/target_visibility.py` — altitude/azimuth, max altitude, meridian transit time, best observing window, circumpolar flag.
- `scripts/observation_plan_generator.py` — ranks targets by the composite score and emits a `target_list` / plan.
- `scripts/moon_phase.py` — Moon illumination for the moon factor.

## Output contract

Produce a JSON object conforming to `assets/schemas/target_list.schema.json`: `selection_criteria`, ranked `targets[]` with `score` and `rationale`, the named `methodology`, and a `disclaimer`.


## Sources applied

See `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`. The four-axis model and composite score draw on: [#25 Dickinson & Dyer 2001] and [#27 Sherrod & Koed 2003] (session workflow), [#26 O'Meara 1998-2011] (target expectations/seasonal catalogs), [#29 Clark 1990] (contrast/averted-vision limits behind the brightness and Bortle factors), [#12 Krisciunas & Schaefer 1991] (the moon-interference penalty). The `target_visibility.py` tool uses [#1 Meeus 1998] for the LST and altitude geometry.
