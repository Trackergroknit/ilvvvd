# Sky Conditions — Seeing, Transparency & Light Pollution

> Methodology: **Antoniadi/Pickering seeing scales** and **Bortle Dark-Sky Scale**.
> Sources: Antoniadi *La Planète Mars* (1930); Pickering *Report on Mars* (1902); Bortle *Introducing the Bortle Dark-Sky Scale*, Sky & Telescope (2001); Mallia-Parfitt *Seeing and Transparency*, JBAA (2016); IDA Light Pollution Standards (2020).

## Two distinct atmospheric properties — do not conflate them

- **Seeing** = the steadiness of the image, set by high-altitude turbulence; limits **angular resolution** (fine planetary/lunar detail, splitting doubles).
- **Transparency** = the clarity of the air, set by aerosols, humidity, and dust; limits **faint-object contrast** (how deep you can see).

Good transparency often coincides with poorer seeing (a crisp cold front brings clear air but turbulent flow); a hazy, stable night can have superb seeing yet poor transparency. Always assess and report **both**.

## Antoniadi seeing scale (I–V) — the standard visual scale

| Class | Label | Description |
|-------|-------|-------------|
| I | Perfect | Image perfectly steady; diffraction pattern stationary. |
| II | Slight undulations | Moments of calm with slight undulations. |
| III | Moderate | Moderate undulations; fine detail blurred at high power. |
| IV | Poor | Image constantly disturbed; fine detail impossible. |
| V | Very bad | Image so disturbed that no useful work is possible even at low power. |

**How to estimate:** Focus a bright star at high power and judge the diffraction pattern / steadiness over a minute or two. Antoniadi is coarse; for finer work use the Pickering 1–10 scale.

## Pickering seeing scale (1–10) — finer, diffraction-pattern based

1 = worst (star image twice the diffraction size, constantly moving) … 10 = perfect (diffraction disk and rings completely stationary). Each step maps to an Antoniadi class (1–2→V, 3–5→IV, 6–7→III, 8–9→II, 10→I).

## Practical consequences of seeing

| Seeing | Recommended max magnification | Best targets |
|--------|-------------------------------|--------------|
| I | telescope's optical ceiling (~2× aperture mm) | Planets, Moon, tight doubles |
| II | ~1.5× aperture mm | Planets, lunar, doubles, globular cores |
| III | ~0.8–1× aperture mm | Globulars, bright nebulae, galaxies, Moon |
| IV | ~0.5× aperture mm | Open clusters, large nebulae, wide doubles |
| V | low power only | Bright open clusters, Moon (low), wide field |

**Key principle:** magnification beyond what the seeing supports is *empty magnification* — the image gets bigger but not sharper. Always match magnification to the seeing, not to the telescope's theoretical limit.

## Transparency assessment

Estimate transparency from:
- **Naked-eye limiting magnitude (NELM):** count the faintest stars visible near the zenith in a known test star field. NELM ≈ 6.5+ = excellent; < 5.0 = poor.
- **Presence of milky sky background**, distant light domes, and whether the Milky Way is structured (good) or merely hinted (poor).

## Bortle Dark-Sky Scale (1–9) — light-pollution / sky-brightness

| Class | Label | NELM | mag/arcsec² | What is visible |
|-------|-------|------|-------------|-----------------|
| 1 | Excellent dark sky | 7.6–8.0 | ≥22.0 | M33 direct vision; zodiacal light casts shadows |
| 2 | Truly dark | 7.1–7.5 | 21.8–21.99 | M33 easy averted vision; Milky Way structured |
| 3 | Rural sky | 6.6–7.0 | 21.6–21.79 | Milky Way structured; some horizon light domes |
| 4 | Rural/suburban transition | 6.1–6.5 | 21.3–21.59 | Milky Way well visible; obvious light domes |
| 5 | Suburban sky | 5.6–6.0 | 20.8–21.29 | Milky Way faint overhead; M33 hard |
| 6 | Bright suburban | 5.1–5.5 | 20.3–20.79 | Milky Way hinted; M33 invisible |
| 7 | Suburban/urban transition | 4.6–5.0 | 19.5–20.29 | Milky Way invisible; only bright Messiers |
| 8 | City sky | 4.1–4.5 | 18.5–19.49 | Sky brightly lit; Pleiades + bright clusters |
| 9 | Inner-city sky | ≤4.0 | ≤18.49 | Entire sky lit; deep-sky impossible |

### Decision rules from Bortle class

- **Bortle 1–4:** favorable for faint extended deep-sky; maximize aperture and dark adaptation; narrowband filters help marginally.
- **Bortle 5:** marginal — favor bright clusters, globulars, planetary nebulae; an LPR/narrowband filter materially helps.
- **Bortle 6–9:** deep-sky severely limited — favor Moon, planets, double stars, bright open clusters. **Recommend traveling to a darker site** when the user's goal is faint DSOs.

## Reporting format

For every session plan, record in `conditions`:
- `seeing_scale` (Antoniadi I–V) + `seeing_description`
- `transparency` (excellent / good / moderate / poor)
- `moon_phase` (from the moon-phase tool — see below)

and in `site` the `bortle_class` and (if known) `sky_brightness_mpsas`.

## Tools

- `scripts/seeing_estimator.py` — maps a qualitative description, FWHM (arcsec), Antoniadi, or Pickering value to both scales plus observing guidance and a max-magnification recommendation.
- `scripts/bortle_estimator.py` — estimates the Bortle class from NELM, sky brightness (mag/arcsec²), or a population-density proxy, and returns the canonical description and deep-sky favorability.
- `scripts/moon_phase.py` — computes Moon illumination and names the phase, deciding whether the window is dark-sky friendly.

Use these to populate the `conditions` and `site` blocks of `observation_plan.schema.json`.


## Sources applied

See `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`. [#3 Antoniadi 1930] (Antoniadi I-V, verbatim), [#4 Pickering 1902] (Pickering 1-10 + mapping), [#5 Fried 1966] / [#6 Roddier 1981] (seeing vs transparency independence, empty-magnification ceiling), [#7 Sarazin & Roddier 1990] (FWHM->seeing), [#8 Bortle 2001] (Bortle 1-9 table, verbatim), [#9 Cinzano et al. 2001] (sky-brightness thresholds), [#10 Garstang 1989] (population-density proxy), [#11 IDA 2020] (dark-sky preservation), [#12 Krisciunas & Schaefer 1991] + [#13 Schaefer 1993] (moonlight/limiting-magnitude). The `seeing_estimator.py` and `bortle_estimator.py` tools reproduce these scales directly.
