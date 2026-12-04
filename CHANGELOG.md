# Changelog

All notable changes to the Amateur Astronomy Observation Planning Advisor.

## [1.0.0] - 2026-08-10
### Added
- Complete modular skill-registry architecture with chain-of-thought router (`SKILL.md`).
- Deterministic tools: `moon_phase`, `target_visibility`, `bortle_estimator`, `seeing_estimator`, `magnification_calc`, `exposure_stack_calc`, `observation_plan_generator`, `log_formatter`.
- Tool registry (`tool_registry.py`) with JSON input schemas and execution handlers.
- Lifecycle hooks (`hooks.py`): pre_validate, guardrail_check (incl. mandatory solar-filter warning), post_format, on_fallback.
- Type-safe configuration (`config/`) with JSON-Schema validation and `ASTRO_` env overrides.
- JSON Schemas for plan, equipment, target list, and observation log outputs (`assets/schemas/`).
- Markdown templates and a session pre-flight checklist (`assets/templates/`).
- Domain references operationalizing six named methodologies (`references/`).
- Research foundation: `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md` (32 applied sources) and `SECOND-BRAIN-KNOWLEDGE-PAPER.md`.
- Test suite (`tests/`, 61 tests, stdlib `unittest`) validating astronomy math and lifecycle behavior.
- Self-validation (`validate_skill.py`) and skill-creator `quick_validate.py` compliance.
- MIT `LICENSE`, `CONTRIBUTING.md`, `requirements.txt`, `.gitignore`.
- Evaluation prompts (`evals/evals.json`) with verifiable expectations.

### Verified
- Moon phase validated against 2025-01-13 full moon and 2025-01-29 new moon.
- Target visibility validated against Vega, Sirius, and Polaris max-altitude cases.
- SNR stacking validated against the `SNR ~ sqrt(N)` relation.
- Plan generator and log formatter produce schema-valid output.

---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
