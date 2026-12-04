# Observation Log — {{date}}

**Observer:** {{observer.name}} ({{observer.experience_level}})
**Site:** {{site.name}} ({{site.latitude}}°, {{site.longitude}}°) — Bortle {{site.bortle_class}}
**Session ID:** {{session_id}}

## Conditions
| Factor | Value |
|--------|-------|
| Seeing (Antoniadi) | {{conditions.seeing_scale}} |
| Transparency | {{conditions.transparency}} |
| Temperature | {{conditions.temperature_c}} °C |
| Wind | {{conditions.wind}} |
| Moon phase | {{conditions.moon_phase}} |

## Equipment
- Telescope: {{equipment.telescope}} ({{equipment.aperture_mm}}mm / {{equipment.focal_length_mm}}mm)
- Eyepieces: {{equipment.eyepieces}}
- Filters: {{equipment.filters}}

## Observations
| # | Target | Type | Time | Mag | Filter | Seeing | Rating | Description |
|---|--------|------|------|-----|--------|--------|--------|-------------|
{{#each observations}}| {{@index}} | {{target}} | {{type}} | {{time_local}} | {{magnification}} | {{filter}} | {{seeing_at_target}} | {{rating}} | {{description}} |
{{/each}}

## Notes
{{notes}}


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
