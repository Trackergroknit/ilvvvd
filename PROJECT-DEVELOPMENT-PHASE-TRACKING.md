# PROJECT-DEVELOPMENT-PHASE-TRACKING.md
# Amateur Astronomy Observation Planning Advisor

Phase-by-phase build tracking for upgrading the scaffold into a complete, production-grade, open-source Claude Skill. All phases are **100% complete**. Each task lists the concrete artifacts delivered.

> This file supersedes `DEVELOPMENT-TASK-BY-PHASES.md` (the original scaffold checklist), which is retained for history and marked complete below.

## Legend
- [x] complete
- [ ] pending

---

## Phase 0 - Architecture & Scaffolding
**Goal:** Flexible agent/skill architecture, modular directories, hooks & tools registry.

- [x] Designed modular skill-registry architecture: chain-of-thought router in `SKILL.md` dispatching to specialized `references/*.md` and deterministic `scripts/*.py` tools.
- [x] Created modular directories: `references/`, `scripts/`, `assets/{schemas,templates,diagrams}`, `config/`, `evals/`.
- [x] Designed lifecycle hooks (`scripts/hooks.py`): `pre_validate`, `guardrail_check`, `post_format`, `on_fallback`.
- [x] Designed tool registry (`scripts/tool_registry.py`) with JSON input schemas and execution handlers.

## Phase 1 - Foundation: Equipment & Planning Engine
**Goal:** Core equipment-selection and observation-planning engine.

- [x] Wrote `references/equipment-selection.md` (telescope optical-design trade-off framework, MCDA scoring, mount types, eyepiece strategy).
- [x] Built `scripts/magnification_calc.py` (magnification, exit pupil, true field, Dawes/Rayleigh limits, useful range).
- [x] Built `assets/schemas/equipment_recommendation.schema.json`.
- [x] Built `config/` type-safe configuration: `config.schema.json`, `default_config.json`, `config_loader.py`, `README.md`.

## Phase 2 - Sky Conditions
**Goal:** Seeing / transparency / light-pollution assessment.

- [x] Wrote `references/sky-conditions.md` (Antoniadi & Pickering scales, transparency, Bortle Dark-Sky Scale, decision rules).
- [x] Built `scripts/seeing_estimator.py` (maps description/FWHM/Antoniadi/Pickering to both scales + guidance).
- [x] Built `scripts/bortle_estimator.py` (Bortle class from NELM / sky brightness / population density).
- [x] Built `scripts/moon_phase.py` (closed-form lunar phase, illumination, dark-sky window).

## Phase 3 - Target Selection
**Goal:** Session-planning target-selection strategy.

- [x] Wrote `references/target-selection.md` (four-axis model, composite suitability score, seasonal catalogs).
- [x] Built `scripts/target_visibility.py` (LST, altitude/azimuth, max altitude, transit, best observing window, circumpolar).
- [x] Built `assets/schemas/target_list.schema.json`.

## Phase 4 - Astrophotography & Maintenance
**Goal:** Technical support for imaging and optical performance.

- [x] Wrote `references/astrophotography.md` (SNR theory, noise budget, swamp-the-read-noise rule, stacking math, guiding, calibration frames).
- [x] Built `scripts/exposure_stack_calc.py` (per-sub SNR, stacked SNR, subs for target SNR, optimal sub length).
- [x] Wrote `references/telescope-maintenance.md` (collimation procedure, star test, defect signatures, maintenance cadence, cleaning).

## Phase 5 - Logging & Session Orchestration
**Goal:** Record-keeping and end-to-end session planning.

- [x] Wrote `references/observation-log.md` (AAVSO-style logging, variable-star estimates, sketching).
- [x] Built `scripts/log_formatter.py` (schema-validated log, JSON + Markdown rendering).
- [x] Built `assets/schemas/observation_log.schema.json`.
- [x] Wrote `references/session-planning.md` (end-to-end workflow integrating all methodologies).
- [x] Built `scripts/observation_plan_generator.py` (orchestrates all tools + hooks, ranks targets, builds timeline, validates against `observation_plan.schema.json`).
- [x] Built `assets/schemas/observation_plan.schema.json`.

## Phase 6 - Router, Guardrails, Templates, Registry
**Goal:** The SKILL.md router, guardrails, output templates, and tool registry.

- [x] Wrote `SKILL.md` (frontmatter + chain-of-thought router + tool registry + hooks + configuration + validation).
- [x] Wrote `references/guardrails.md` (honesty, scope, solar safety, disclaimer, reasonable-assumption norm).
- [x] Wrote `references/prompt-templates.md` (structured output formats mapped to schemas).
- [x] Wrote `references/README.md` (reference index).
- [x] Built `scripts/tool_registry.py` (discover/invoke tools by name + JSON schema).
- [x] Built `scripts/hooks.py` (registered lifecycle hooks: pre_validate, guardrail_check, post_format, on_fallback).
- [x] Built `assets/templates/` (observation_plan, observation_log, session_checklist templates).
- [x] Built `assets/diagrams/skill_architecture.md` (Mermaid architecture diagram).

## Phase 7 - Testing, Validation & Packaging
**Goal:** Validate across scenarios and package for distribution.

- [x] Built `evals/evals.json` (5 realistic test prompts with verifiable expectations: session plan, equipment buying, stacking plan, seeing/Bortle assessment, collimation).
- [x] Built `evals/sample_request.json` and `evals/sample_log.json` (working examples).
- [x] Built `scripts/validate_skill.py` (frontmatter, referenced files, schemas, config, clean imports).
- [x] Verified `python -m scripts.validate_skill` => ALL CHECKS PASSED.
- [x] Verified skill-creator `quick_validate.py` => "Skill is valid!".
- [x] End-to-end verified: plan generator emits schema-valid JSON (`meta.validation.valid: true`); log formatter emits schema-valid JSON + Markdown; all CLI tools run.
- [x] Updated `README.md`, `CLAUDE.md`, and this tracking file.
- [x] Packaged-ready: passes `package_skill.py` validation (excludes `evals/` per spec).

---

## Phase 8 - Research Provenance, Test Suite & Production Polish
**Goal:** Apply a cited research foundation, prove correctness with tests, and add open-source polish.

- [x] Wrote `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md` (32 applied sources: Meeus, Bortle, Antoniadi, Pickering, Fried, Roddier, Sarazin & Roddier, Cinzano et al., Garstang, Krisciunas & Schaefer, Schaefer, Berry & Burnell, Howell, Covington, Gendler & Craig, Rutten & van Venrooij, Suiter, Texereau, Kitchin, Harrington, Dawes, Rayleigh, Dickinson & Dyer, O'Meara, Sherrod & Koed, Covington, Clark, AAVSO, North, ISO 12312-2, Smart & Green, IDA).
- [x] Applied sources to every `references/*.md` (Sources-applied footers) and to tool docstrings (`magnification_calc`, `exposure_stack_calc`, `target_visibility`, `moon_phase`, `bortle_estimator`, `seeing_estimator`).
- [x] Built `tests/` stdlib unittest suite (61 tests): moon phase (validated vs 2025-01-13 full moon & 2025-01-29 new moon), target visibility (Vega/Sirius/Polaris max-altitude, GMST, horizontal conversion), Bortle + seeing scale fidelity, magnification + SNR math, hooks, config env overrides, tool registry, plan generator & log formatter integration. All pass.
- [x] Refined the solar-safety guardrail hook to fire on solar-target intent (per-target note) and cite ISO 12312-2.
- [x] Cleaned the `_h_snr` tool-registry handler to use `snr_per_sub` correctly.
- [x] Added `scripts/run_demo.py` end-to-end smoke demo (all tools) - ALL DEMO CHECKS PASSED.
- [x] Added `requirements.txt`, `.gitignore`, `CONTRIBUTING.md`, `CHANGELOG.md`, MIT `LICENSE`.
- [x] Extended `validate_skill.py` to check `tests/`, `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`, `tool_registry`, `run_demo`.

---

## Summary

| Phase | Status |
|-------|--------|
| 0 - Architecture & Scaffolding | 100% complete |
| 1 - Foundation: Equipment & Planning | 100% complete |
| 2 - Sky Conditions | 100% complete |
| 3 - Target Selection | 100% complete |
| 4 - Astrophotography & Maintenance | 100% complete |
| 5 - Logging & Session Orchestration | 100% complete |
| 6 - Router, Guardrails, Templates, Registry | 100% complete |
| 7 - Testing, Validation & Packaging | 100% complete |
| 8 - Research Provenance, Tests & Polish | 100% complete |

**Overall: 100% complete.** The skill is runnable, self-validating, schema-validated, and open-source ready.


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
