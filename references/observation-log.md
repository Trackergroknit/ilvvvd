# Observation Log — Citizen-Science Record Keeping

> Methodology: **Systematic observation-log methodology** (AAVSO-style).
> Sources: AAVSO *Observing Manual and Data Submission Standards* (2020); Sherrod & Koed *A Complete Manual of Amateur Astronomy* (2003); North & James *Observational Astronomy* (2014).

## Why log at all?

A good log turns a night's looking into a *record*: it enables progress tracking (variable-star estimates, comet magnitude follow-up), supports citizen-science submissions, and reveals patterns in your own site's seeing and transparency. The discipline of recording also sharpens observing skill — you see more when you must describe it.

## The minimum recordable fields (AAVSO-aligned)

Every observation entry should capture:
- **Date & time** (local and UT).
- **Observer** name and experience level.
- **Site** name, coordinates, and **Bortle class**.
- **Conditions:** seeing (Antoniadi I–V), transparency, temperature, wind, **moon phase**.
- **Equipment:** telescope type, aperture, focal length, eyepieces, filters used.
- **Per target:** name, type, time, magnification, filter, **seeing at target**, a written description, sketch or image reference, and a 1–5 rating.

## Description quality

A useful description is **specific and comparative**, not generic:
- Weak: "M51 looked nice."
- Strong: "M51: both nuclei held steadily with averted vision at 180×; spiral arms hinted in moments of good seeing (Antoniadi II); no bridge to NGC 5195 detected. UHC filter dimmed the core with no gain in arms."

Use **averted vision** notes (direct vs averted, steady vs glimpsed) — this is the language of deep-sky observing and is reproducible across observers.

## Variable-star estimates (AAVSO method)

For variable-star work, record magnitude **estimates** using the comparison-star method:
- Pick two comparison stars bracketing the variable's brightness.
- Use the fractional method or Pogson step method to interpolate.
- Record the comparison-star sequence/chart ID, the estimate, and the comparison stars used.
- Submit to AAVSO via their WebObs system with date, time (UT to 0.1 day), magnitude, comparison stars, and chart ID.

## Sketching

A field sketch (circle = the eyepiece field) with cardinal orientation, the brightest stars plotted first, then the object, captures detail photography often misses and is the gold standard of visual record. Note field orientation (north/up, east/left for a Newtonian with a diagonal) and the eyepiece/FOV used.

## Template

Use `assets/templates/observation_log_template.md` and `assets/schemas/observation_log.schema.json`. The schema enforces the minimum fields; `scripts/log_formatter.py` builds and validates entries and renders Markdown.

## Tools

- `scripts/log_formatter.py --input entry.json --format markdown` — builds a schema-validated log and renders it.
- `scripts/seeing_estimator.py`, `scripts/bortle_estimator.py`, `scripts/moon_phase.py` — populate the conditions block accurately rather than guessing.

## Output contract

Produce a JSON object conforming to `assets/schemas/observation_log.schema.json`, optionally rendered to Markdown. Each observation row must carry seeing-at-target, magnification, filter, and a written description; the whole entry must pass the guardrails (honest uncertainty, no fabricated precision).


## Sources applied

See `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`. The logging methodology follows [#30 AAVSO 2020] (minimum fields, comparison-star estimation, WebObs submission) and [#31 North 1997] (systematic observing programs). Condition fields are populated using the seeing/Bortle/moon tools, which are themselves sourced from [#3-#4] and [#8] / [#12].


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
