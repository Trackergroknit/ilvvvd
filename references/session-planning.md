# Session Planning — End-to-End Workflow

> Methodology: integrates equipment selection, sky-conditions assessment, target selection, and logging into one auditable session plan.
> Sources: Dickinson *NightWatch* (2006); Learner *Astronomy Through the Telescope* (2010); Sherrod & Koed *A Complete Manual of Amateur Astronomy* (2003).

## The planning workflow (in order)

1. **Define the goal.** Visual or imaging? Planets/lunar, deep-sky, comets, variable stars? What aperture and site are available?
2. **Assess the date & Moon.** Run `scripts/moon_phase.py` for the night. If faint DSOs are the goal and the Moon is > ~30% illuminated, either switch target type (planets/doubles/variables) or pick a darker night.
3. **Assess the site.** Determine the Bortle class (`scripts/bortle_estimator.py`) from NELM or sky brightness. This decides whether faint extended objects are realistic.
4. **Assess seeing.** Use the forecast or a quick test-star assessment, map to Antoniadi (`scripts/seeing_estimator.py`). This sets the magnification ceiling and target-type match.
5. **Select & rank targets.** Apply the four-axis model in `target-selection.md`; use `scripts/target_visibility.py` to confirm each target is above the minimum altitude in the dark window. Rank by the composite suitability score.
6. **Match equipment.** Confirm eyepiece set gives useful magnifications for the seeing and exit pupils in range (`scripts/magnification_calc.py`).
7. **Build a timeline.** Order targets by their best observing window (transit-time order); bookend with setup (polar align, collimation, dark adaptation) and teardown (log, cap optics, dry dew).
8. **Produce the plan.** Emit a `observation_plan.schema.json` object via `scripts/observation_plan_generator.py`.
9. **Observe & log.** During the session, record conditions and per-target data; afterward produce the log via `scripts/log_formatter.py`.

## The pre-flight checklist

Use `assets/templates/session_checklist_template.md` verbatim. It covers: pre-departure (forecast, moon, site, batteries, optics), arrival (thermal equilibrium, collimation, star test, seeing/ transparency assessment), during-session (transit order, averted vision, dark adaptation, dew control), and teardown (cap, dry, backup data, complete log).

## Context-window & token discipline

When generating a plan the LLM should:
- Load only the reference file for the matched intent (progressive disclosure).
- Invoke the deterministic tool once per distinct quantity (moon, seeing, Bortle, each target's visibility) rather than re-deriving by hand.
- Return the structured JSON plan; render Markdown only if the user asked for a readable report.
- Keep prose explanation tied to the named methodologies — do not pad.

## Error handling & fallback

The plan generator and tool registry run the lifecycle hooks (`scripts/hooks.py`): `pre_validate` ensures required fields, `guardrail_check` injects disclaimers and strips over-confident phrasing, `post_format` stamps IDs/timestamps, and `on_fallback` emits a safe degraded plan if a tool fails. If a tool raises, the registry returns a `_fallback: true` result with a safe message rather than crashing.

## Output contract

The session plan is a JSON object conforming to `assets/schemas/observation_plan.schema.json` with: observer, site (Bortle), conditions (seeing/transparency/moon), ranked targets with max altitude and recommended magnification/filter, equipment, timeline, safety/disclaimer, and a `meta` block of guidance strings and validation status.


## Sources applied

See `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`. The integrated workflow draws on [#25 Dickinson & Dyer 2001], [#27 Sherrod & Koed 2003], and [#28 Covington 2007], with each sub-step sourced to its own reference file (equipment [#18/#22], sky [#3-#13], targets [#26/#29], imaging [#14-#17], maintenance [#19/#20], logging [#30]).


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
