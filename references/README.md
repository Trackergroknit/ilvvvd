# Reference Index — Amateur Astronomy Observation Advisor

This directory holds the domain-knowledge modules the SKILL.md router loads on demand. Each file operationalizes a named methodology from `PROJECT-detail.md` §3.2 into concrete instructions, scales, checklists, and templates. Read only the file matching the user's intent; do not load them all at once.

| Intent (router class) | Read this | Methodology applied |
|------------------------|-----------|---------------------|
| Equipment / telescope choice | `equipment-selection.md` | Telescope optical-design trade-off framework (refractor / reflector / catadioptric, aperture–focal-length theory) |
| Seeing, transparency, light pollution | `sky-conditions.md` | Antoniadi & Pickering seeing scales; Bortle Dark-Sky Scale |
| What to observe / target ranking | `target-selection.md` | Target-selection strategy (object type, sky position, moon phase, equipment match) |
| Imaging, stacking, guiding | `astrophotography.md` | Astrophotography stacking/exposure theory (SNR optimization) |
| Collimation, cleaning, optics | `telescope-maintenance.md` | Collimation and optical-performance evaluation |
| Log / record keeping | `observation-log.md` | AAVSO-style citizen-science observation-logging methodology |
| Full session plan | `session-planning.md` | End-to-end session-planning workflow integrating all of the above |
| Honesty / disclaimers (always) | `guardrails.md` | Domain guardrails |
| Output formats | `prompt-templates.md` | Structured output templates for every advisory product |

## How to use these files

1. The SKILL.md router classifies the request into one intent and names the reference file to read.
2. Read that file fully, then apply its named methodology — state the framework you are using so the reasoning is auditable.
3. Invoke the matching `scripts/` tool (see the "Tools" section of each reference file) to obtain deterministic numbers, and weave them into the structured output.
4. Every output must pass the guardrails in `guardrails.md` and follow a template in `prompt-templates.md`.

## Knowledge provenance

The operational principles here are distilled from the curated sources in `SECOND-BRAIN-KNOWLEDGE-PAPER.md`. Where a specific scale or threshold is canonical (Antoniadi I–V, Bortle 1–9, Dawes' limit), it is reproduced exactly; where the literature gives a range, the file names the source and flags the choice as a reasonable assumption.