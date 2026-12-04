# Skill Architecture

```mermaid
flowchart TD
    User[User request] --> Router{SKILL.md Router}

    Router -->|equipment / telescope choice| RefEquip[references/equipment-selection.md]
    Router -->|seeing, transparency, light pollution| RefSky[references/sky-conditions.md]
    Router -->|what to observe / ranking| RefTarget[references/target-selection.md]
    Router -->|imaging, stacking, guiding| RefPhoto[references/astrophotography.md]
    Router -->|collimation, cleaning, optics| RefMaint[references/telescope-maintenance.md]
    Router -->|log / record keeping| RefLog[references/observation-log.md]
    Router -->|full session plan| RefPlan[references/session-planning.md]

    RefEquip --> Tools[scripts/ Tool Registry]
    RefSky --> Tools
    RefTarget --> Tools
    RefPhoto --> Tools
    RefMaint --> Tools
    RefLog --> Tools
    RefPlan --> Tools

    Tools --> Magnification[moon_phase.py]
    Tools --> Vis[target_visibility.py]
    Tools --> Bortle[bortle_estimator.py]
    Tools --> Mag[magnification_calc.py]
    Tools --> SNR[exposure_stack_calc.py]
    Tools --> Plan[observation_plan_generator.py]
    Tools --> LogF[log_formatter.py]

    Tools --> Schemas[assets/schemas JSON Schemas]
    Tools --> Config[config/ Config Loader]

    subgraph Hooks[Lifecycle Hooks — scripts/hooks.py]
        H1[pre_validate]
        H2[guardrail_check]
        H3[post_format]
        H4[on_fallback]
    end

    Router --> Hooks
    Hooks --> Output[Structured advisory output]
    Output --> Guard[references/guardrails.md]
```

## Routing model

`SKILL.md` acts as a **chain-of-thought router**. It classifies the user intent into one of seven specialized advisory domains, then loads the matching `references/*.md` and invokes the relevant `scripts/*.py` tools. The lifecycle hooks in `scripts/hooks.py` enforce pre-validation, guardrail checks, output formatting, and graceful fallback at every stage.

## Tool registry

Each tool exposes a JSON input schema (documented in `SKILL.md` § Tool Registry) and an execution handler in `scripts/`. Tools are deterministic and side-effect-free unless explicitly writing a file the user requested (e.g. a log).

## Configuration

All tools read defaults and feature flags through the single validated `config/` loader, ensuring consistent behavior across the skill.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
