# Prompt Templates — Structured Output Formats

These templates align every advisory product with the methodologies so outputs stay consistent and evaluable. Each maps to a JSON schema in `assets/schemas/`.

## 1. Observation Session Plan

Schema: `assets/schemas/observation_plan.schema.json`. Markdown template: `assets/templates/observation_plan_template.md`.

Produce the JSON object first (via `scripts/observation_plan_generator.py`); render Markdown only on request. Required top-level sections: `observer`, `site` (Bortle), `conditions` (seeing/transparency/moon), `targets[]` (ranked, with max altitude, recommended magnification & filter, difficulty, window), `equipment`, `timeline`, `safety_and_disclaimer`, `meta`.

### Prose header pattern
```
# Observation Plan — <date>, <site> (Bortle <n>)
Methodologies applied: Antoniadi seeing, Bortle Dark-Sky Scale, four-axis target
selection, weighted composite suitability scoring.
```

## 2. Equipment Recommendation

Schema: `assets/schemas/equipment_recommendation.schema.json`.

Required: `primary_use`, `candidates[]` (each with optical type, aperture, focal length, mount, strengths/weaknesses, 0–100 score), `recommendation`, `eyepiece_strategy`, `reasoning` (state the MCDA weights), `disclaimer`.

### Prose pattern
```
## Recommendation
Using a weighted MCDA model (aperture 0.25, use-suitability 0.25, portability 0.15,
cost-efficiency 0.15, contrast 0.10, mount-tracking 0.10), the top scorer is …
because … The alternatives considered were …
```

## 3. Target List

Schema: `assets/schemas/target_list.schema.json`.

Required: `selection_criteria` (Bortle, moon illumination, seeing, min altitude, aperture, object types), ranked `targets[]` with `score` and `rationale`, `methodology` (named), `disclaimer`.

### Prose pattern
```
## Target ranking
Composite suitability score = 100 × (0.40·alt + 0.35·brightness + 0.15·moon + 0.10·bortle).
1. <name> — score <n>: <rationale>
…
```

## 4. Observation Log

Schema: `assets/schemas/observation_log.schema.json`. Markdown template: `assets/templates/observation_log_template.md`.

Required: `date`, `observer`, `site` (Bortle), `conditions` (seeing/transparency/temp/wind/moon), `equipment`, `observations[]` (target, type, time, magnification, filter, seeing-at-target, description, rating), `notes`.

## 5. Astrophotography imaging plan

No dedicated schema; return a structured object with: regime (sky/read/dark-limited), per-sub SNR, stacked SNR, N required, total integration time, calibration-frame plan (flats/darks/bias), guiding notes, and the swamp-factor rationale. Always state assumed rates.

## 6. Concise Q&A answers

For narrow questions ("what's the Bortle class at NELM 6.5?", "what magnification for a 200mm Dob at 1200mm with a 10mm eyepiece?"), give the tool's structured output plus one or two sentences of interpretation naming the methodology. Do not wrap simple answers in a full report.