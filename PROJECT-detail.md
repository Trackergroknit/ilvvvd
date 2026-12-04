# PROJECT-detail.md â€” Amateur Astronomy Observation Planning Advisor

## 1. Problem Statement

A skill supporting amateur astronomers in planning telescope observation sessions, grounded in established observational-astronomy methodology (equipment selection, seeing/transparency assessment, target-selection strategy) and astrophotography technical principles.

## 2. Target Users

Primary user personas: (1) **Hobbyist visual observers** planning what to view on a given night and choosing/assessing equipment; (2) **Beginner-to-intermediate astrophotographers** designing imaging runs (sub-exposure, stacking, guiding); (3) **Citizen-science contributors** (e.g., AAVSO variable-star observers) who need disciplined logging; (4) **Astronomy students and outreach educators** needing methodology-grounded explanations of seeing, light pollution, and optical trade-offs.

## 3. Functional Specification

### 3.1 Core Capabilities

- Support equipment-selection guidance (telescope aperture/focal-length trade-offs, mount types, eyepiece selection)
- Explain atmospheric-seeing and transparency assessment principles for planning observation sessions
- Support target-selection strategy based on object type, current sky position, moon phase, and equipment capability
- Explain dark-sky/light-pollution assessment (Bortle scale) relevant to site selection
- Support basic astrophotography technical guidance (exposure/stacking principles, guiding basics)
- Explain collimation and telescope-maintenance principles relevant to optical performance
- Support observation-log/record-keeping methodology used in amateur astronomy

### 3.2 Key Methodologies & Frameworks Applied

- **Telescope optical-design trade-off framework (refractor/reflector/catadioptric aperture-focal length theory)**
- **Antoniadi/Pickering seeing-scale assessment methodology**
- **Bortle Dark-Sky Scale for light-pollution assessment**
- **Astrophotography stacking/exposure theory (signal-to-noise ratio optimization)**
- **Systematic observation-log methodology used in amateur/citizen astronomy**

Each framework above should be operationalized as a concrete step, checklist, or template inside the skill's SKILL.md and reference files once this scaffold is turned into a runnable skill (see `DEVELOPMENT-TASK-BY-PHASES.md`).

### 3.3 Expected Input

Typical user requests this skill handles (see `evals/evals.json` for verifiable test prompts):

- "I'm in Boulder (lat 40, lon -105) with an 8-inch Dob under Bortle 4 skies; plan a deep-sky session for 2026-08-11." -> structured session plan
- "I have $800 for suburban astrophotography of galaxies/nebulae; what scope, mount, and eyepieces, with trade-offs?" -> weighted MCDA equipment recommendation
- "Read noise 2.5e-, sky 80e-/s, signal 5e-/s, 60s subs; how many subs for SNR 50 and total integration time?" -> astrophotography stacking plan
- "Stars twinkling strongly, NELM ~5.0; what's my seeing and Bortle class, and what should I target?" -> seeing + Bortle assessment
- "My 10-inch Newtonian stars look soft/flared; how do I check and fix collimation, and is it the optics or the air?" -> collimation + star-test guidance

### 3.4 Expected Output Format

Structured output formats (JSON Schemas in `assets/schemas/`, templates in `assets/templates/`, formats in `references/prompt-templates.md`):

- **Observation Session Plan** (`observation_plan.schema.json`): observer, site (Bortle), conditions (seeing/transparency/moon), ranked targets with max altitude + recommended magnification/filter + difficulty, equipment, transit-ordered timeline, safety/disclaimer, meta (guidance + validation status).
- **Equipment Recommendation** (`equipment_recommendation.schema.json`): primary use, MCDA-scored candidates, top recommendation, eyepiece strategy, transparent reasoning, disclaimer.
- **Target List** (`target_list.schema.json`): selection criteria, ranked targets with composite suitability score + rationale, named methodology, disclaimer.
- **Observation Log** (`observation_log.schema.json`): AAVSO-style entry with conditions, equipment, per-target rows (seeing-at-target, magnification, filter, description, rating).

Every output names the methodology applied and passes the guardrails in `references/guardrails.md`.

## 4. Out of Scope / Guardrails

General guardrails apply â€” remain factual, avoid unsupported certainty, and encourage professional consultation where the topic genuinely warrants it.

## 5. Knowledge Base Dependency

This skill's reasoning quality depends on the research foundations catalogued in `SECOND-BRAIN-KNOWLEDGE-PAPER.md`. When building the actual skill (SKILL.md + references/), extract the operational principles from each paper into concrete reference files rather than leaving them as a flat reading list.

## 6. Success Criteria

- Output correctly applies the named methodologies rather than generic reasoning.
- Output is well-structured and consistent across repeated runs on similar inputs.
- Domain-appropriate guardrails/disclaimers are respected in every response.
- Test prompts (see `DEVELOPMENT-TASK-BY-PHASES.md`, Phase 5) produce outputs a subject-matter-competent reviewer would rate as sound.
