# Observation Session Plan: {{plan_id}}

**Generated:** {{generated_at}}  **Site:** Bortle {{site.bortle_class}} — {{site.bortle_label}}

## Observer
- Location: {{observer.latitude}}°, {{observer.longitude}}° ({{observer.timezone}})
- Experience: {{observer.experience_level}}

## Conditions
| Factor | Value |
|--------|-------|
| Seeing (Antoniadi) | {{conditions.seeing_scale}} — {{conditions.seeing_description}} |
| Transparency | {{conditions.transparency}} |
| Moon | {{conditions.moon_phase.phase_name}} ({{conditions.moon_phase.illumination_percent}}% illuminated) |

## Targets (ranked)
{{#each targets}}
### {{rank}}. {{name}} ({{type}})
- Constellation: {{constellation}} | Mag: {{apparent_magnitude}} | Max altitude: {{max_altitude_degrees}}°
- Difficulty: {{difficulty}} | Recommended magnification: {{recommended_magnification}} | Filter: {{recommended_filter}}
- Window: {{best_observing_window}}
- Notes: {{observation_notes}}
{{/each}}

## Equipment
- Telescope: {{equipment.telescope.optical_type}}, {{equipment.telescope.aperture_mm}}mm aperture, {{equipment.telescope.focal_length_mm}}mm focal length (f/{{equipment.telescope.focal_ratio}}), {{equipment.telescope.mount_type}} mount
- Rationale: {{equipment.telescope.rationale}}

## Timeline
| Time (local) | Activity |
|--------------|----------|
{{#each timeline}}| {{time_local}} | {{activity}} |
{{/each}}

## Safety & Disclaimer
{{safety_and_disclaimer}}


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
