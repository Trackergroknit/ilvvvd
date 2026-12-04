> 📡 **free trading signals — daily picks** · [open →](https://194-242-56-10.sslip.io/m/gh)

# Amateur Astronomy Observation Planning Advisor

> A production-grade Claude Skill for planning amateur telescope observation sessions. It is grounded in established observational-astronomy methodology and ships real, deterministic computational tools.

**Category:** Amateur Astronomy / Observational Science
**Status:** Complete and runnable. Self-validating (`python -m scripts.validate_skill`) and skill-creator-valid (`quick_validate.py`).

## Overview

This skill helps amateur astronomers plan telescope observation sessions. It turns six named methodologies into concrete reference files, deterministic Python tools, JSON-Schema-validated outputs, and lifecycle hooks:

- **Telescope optical-design trade-off framework** (refractor / reflector / catadioptric; aperture-focal-length theory)
- **Antoniadi/Pickering seeing scales** + **Bortle Dark-Sky Scale** for sky-condition assessment
- **Four-axis target-selection strategy** with a composite suitability score (object type, sky position, moon phase, equipment match)
- **Astrophotography stacking/exposure theory** (SNR optimization, swamp-the-read-noise rule)
- **Collimation and optical-performance evaluation** (star testing)
- **AAVSO-style citizen-science observation logging**

## Architecture

The skill uses a **modular skill registry** and a **chain-of-thought router** in `SKILL.md`. The router classifies the user intent, loads exactly one domain reference, invokes the matching deterministic tool, and assembles a structured, schema-validated answer. **Lifecycle hooks** enforce pre-validation, guardrails, formatting, and graceful fallback. See `assets/diagrams/skill_architecture.md` for the full flow diagram.

```
amateur-astronomy-observation-advisor/
+-- SKILL.md                  # chain-of-thought router + tool registry + hooks
+-- references/               # domain knowledge (load on demand)
+-- scripts/                  # deterministic tools (real, executable Python)
+-- assets/
|   +-- schemas/              # JSON Schemas for every structured output
|   +-- templates/            # Markdown templates + pre-flight checklist
|   +-- diagrams/             # architecture diagram
+-- config/                   # type-safe config (schema + defaults + env overrides)
+-- evals/                    # test prompts and sample requests
```

## Core capabilities

- Equipment-selection guidance (telescope aperture/focal-length trade-offs, mount types, eyepiece selection) via a weighted MCDA model
- Atmospheric-seeing (Antoniadi/Pickering) and transparency assessment for session planning
- Dark-sky / light-pollution assessment (Bortle scale) for site selection
- Target-selection strategy by object type, sky position, moon phase, and equipment
- Basic astrophotography technical guidance (exposure/stacking SNR, guiding, calibration frames)
- Collimation and telescope-maintenance principles (star testing)
- Observation-log / record-keeping methodology (AAVSO-style)

## Tools (scripts/)

All tools are real, side-effect-free, and have JSON input schemas invokable through `scripts/tool_registry.py`:

| Tool | Computes |
|------|----------|
| `moon_phase` | Moon phase name, illumination %, dark-sky window |
| `target_visibility` | altitude/azimuth, max altitude, meridian transit, best observing window, circumpolar flag |
| `bortle_estimator` | Bortle class + deep-sky favorability + guidance |
| `seeing_estimator` | Antoniadi + Pickering class + max-magnification guidance |
| `magnification_calc` | magnification, exit pupil, true field, Dawes/Rayleigh limits, useful range |
| `exposure_stack_calc` | per-sub SNR, stacked SNR, subs for target SNR, optimal sub length |
| `observation_plan_generator` | full schema-validated session plan (orchestrates all tools + hooks) |
| `log_formatter` | schema-validated observation log (JSON or Markdown) |

Run `python -m scripts.tool_registry --list`, `--schema <tool>`, or `--run <tool> --args '<json>'`.

## Quick start

```bash
# Self-validate the whole skill
python -m scripts.validate_skill

# Generate a session plan from a request
python -m scripts.observation_plan_generator --request evals/sample_request.json

# Quick tool calls
python -m scripts.moon_phase --date 2026-08-10T21:00:00
python -m scripts.bortle_estimator --nelm 6.5
python -m scripts.magnification_calc --aperture 203 --focal 1200 --eyepieces 25,14,9
python -m scripts.exposure_stack_calc --signal-rate 5 --sky-rate 80 --read-noise 2.5 --sub 60 --target-snr 50

# Run the full test suite (stdlib unittest, 61 tests)
python -m unittest discover -s tests -p "test_*.py" -v

# End-to-end smoke demo of every tool
python -m scripts.run_demo
```

## Configuration

Defaults and feature flags live in `config/default_config.json`, validated against `config/config.schema.json`. Override any value with `ASTRO_`-prefixed environment variables (see `config/README.md`).

## Project files

| File / Dir | Purpose |
|------------|---------|
| `SKILL.md` | The skill: chain-of-thought router, tool registry, hooks, workflow |
| `references/` | Domain knowledge modules operationalizing each methodology |
| `scripts/` | Deterministic computational tools + hooks + config loader + validator |
| `assets/schemas/` | JSON Schemas for plan, equipment, target list, observation log |
| `assets/templates/` | Markdown templates + session pre-flight checklist |
| `config/` | Type-safe configuration (schema, defaults, env overrides) |
| `evals/evals.json` | Test prompts with verifiable expectations |
| `PROJECT-detail.md` | Functional and technical specification |
| `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` | Phase-by-phase build tracking (100% complete) |
| `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md` | Applied research foundation (32 sources mapped to tools/references) |
| `SECOND-BRAIN-KNOWLEDGE-PAPER.md` | Curated research foundation |
| `tests/` | Stdlib unittest suite (61 tests) validating astronomy math and lifecycle |
| `CONTRIBUTING.md` | How to develop and extend the skill |
| `CHANGELOG.md` | Notable changes |
| `requirements.txt` | Optional dependency (jsonschema) |
| `CLAUDE.md` | Operating instructions for Claude when running this skill |

## Knowledge provenance

Methodologies are distilled from the curated sources in `SECOND-BRAIN-KNOWLEDGE-PAPER.md` (Sherrod & Koed; Covington; Antoniadi; Pickering; Bortle; Berry & Burnell; Suiter; O'Meara; Harrington; Dickinson; AAVSO; et al.). The skill applies their operational principles rather than citing them as a flat reading list.

## License

Provided as open-source under the MIT License (see `LICENSE`).


---

### 📡 Follow

free trading signals — daily picks → https://194-242-56-10.sslip.io/m/gh
