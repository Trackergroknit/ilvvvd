# DEVELOPMENT-TRACKING.md
# Agent memory / development log - Amateur Astronomy Observation Advisor

Running memory of how the scaffold was upgraded into a complete, production-grade skill.

## Decisions

- **Architecture:** Chose a modular skill-registry + chain-of-thought router over a fixed agent hierarchy. The router in SKILL.md classifies intent into 7 domains, loads one reference, and invokes a deterministic tool. This keeps context lean (progressive disclosure) and makes the reasoning auditable.
- **Tools over prose:** Every astronomical quantity (moon phase, target altitude, Bortle class, seeing, magnification, SNR) is computed by real Python tools rather than LLM hand-waving. Tools have JSON input schemas and are invokable through a single tool registry.
- **Lifecycle hooks:** Centralized cross-cutting concerns (pre-validation, guardrails, post-format, fallback) in scripts/hooks.py so no tool duplicates them. The solar-safety guardrail auto-appends a certified-filter warning to any solar target.
- **Config:** Single type-safe config (JSON Schema-validated) with ASTRO_ env overrides and a bundled fallback validator so the skill never hard-fails on a missing optional dependency.
- **Schema-validated outputs:** Four JSON Schemas (plan, equipment, target list, log). The plan generator and log formatter validate automatically.

## What was built (artifact map)

- SKILL.md (router + registry + hooks + workflow)
- references/: README, equipment-selection, sky-conditions, target-selection, astrophotography, telescope-maintenance, observation-log, session-planning, guardrails, prompt-templates
- scripts/: utils, config_loader, hooks, tool_registry, moon_phase, target_visibility, bortle_estimator, seeing_estimator, magnification_calc, exposure_stack_calc, observation_plan_generator, log_formatter, validate_skill
- assets/: schemas (4) + templates (3) + diagrams (1)
- config/: schema + defaults + README
- evals/: evals.json + sample_request.json + sample_log.json

## Verification performed

- python -m scripts.validate_skill => ALL CHECKS PASSED
- skill-creator quick_validate.py => "Skill is valid!"
- observation_plan_generator on evals/sample_request.json => meta.validation.valid: true (jsonschema backend)
- log_formatter on evals/sample_log.json => _validation.valid: true; Markdown renders correctly
- All CLI tools spot-checked (moon_phase, bortle_estimator, magnification_calc, exposure_stack_calc, seeing_estimator, target_visibility --window, tool_registry --run)

## Encoding note

PowerShell 5.1 writes a UTF-8 BOM with Set-Content -Encoding utf8 and mangles non-cp1252 box-drawing chars in here-strings. Mitigated by: (1) stripping BOM from all files, (2) writing files via [System.IO.File]::WriteAllText with UTF8NoBom or via a Python generator script, (3) keeping SKILL.md ASCII-only so skill-creator quick_validate.py (which uses default-locale read_text) succeeds. Reference files keep correct UTF-8 (em-dash, degree, math symbols) since they are read with explicit utf-8 encoding by the tools.

## Open items

None. All phases in PROJECT-DEVELOPMENT-PHASE-TRACKING.md are 100% complete.


## Round 2 - Research provenance, tests, and production polish

User asked to confirm 100% depth, make it "wow", create RESEARCH-PAPER-KNOWLEDGE-BRAIN.md with 20+ scientist papers applied for accuracy/persuasion, and propose production-grade upgrades.

Actions:
- Audited all tools: every CLI runs correctly; astronomy math verified (Vega max_alt 88.78, Sirius 33.28, Polaris 40.74 circumpolar; moon phase vs 2025-01-13 full moon 99.6% and 2025-01-29 new moon 0.1%).
- Created RESEARCH-PAPER-KNOWLEDGE-BRAIN.md with 32 real, citable sources, each mapped to a specific tool/formula/scale.
- Applied sources: "Sources applied" footers in all 8 reference files + foundation lines in 6 tool docstrings.
- Built tests/ (61 stdlib unittest tests) proving correctness; found and fixed 3 real issues: (1) solar guardrail only fired if "solar" already present (now fires on solar-target intent, cites ISO 12312-2), (2) _h_snr registry handler computed SNR incorrectly (now uses snr_per_sub), (3) test precision/expectations.
- Added scripts/run_demo.py smoke demo (all tools pass), requirements.txt, .gitignore, CONTRIBUTING.md, CHANGELOG.md, LICENSE.
- Extended validate_skill.py to cover tests/, research brain, tool_registry, run_demo.
- Updated README, SKILL.md (provenance layer), tracking files.

Verifications: 61/61 tests pass; quick_validate "Skill is valid!"; validate_skill ALL CHECKS PASSED; run_demo ALL DEMO CHECKS PASSED; plan & log outputs schema-valid.

Honesty note: a few secondary citations carry a "verify" flag in the research brain (e.g., exact edition year) per the sourcing-honesty standard; the foundational and scale-defining works are canonical and reproducible.


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
