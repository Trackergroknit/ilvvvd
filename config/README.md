# Configuration

The `config/` directory provides **type-safe, schema-validated configuration** for the astronomy observation advisor. The configuration governs LLM parameters, system-wide feature flags, domain defaults, structured logging, and domain guardrails.

## Files

| File | Purpose |
|------|---------|
| `config.schema.json` | JSON Schema (draft-07) defining every allowed configuration key, type, and bound. |
| `default_config.json` | Production-safe default values loaded when no user overrides are supplied. |
| `README.md` | This file. |

## Loading configuration

Configuration is loaded and validated by `scripts/config_loader.py`, which is consumed by every tool in `scripts/`. The loader:

1. Reads `default_config.json`.
2. Overrides any value from environment variables prefixed with `ASTRO_` (see mapping below).
3. Validates the merged object against `config.schema.json` using `jsonschema` (or the built-in fallback validator when the dependency is absent, so the skill never hard-fails on a missing optional package).
4. Returns a frozen, attribute-addressable `Config` object.

### Environment-variable mapping

Environment variables use the `ASTRO_` prefix and map to nested config keys with double-underscore (`__`) separators:

| Environment variable | Config key |
|----------------------|------------|
| `ASTRO_LLM__MODEL` | `llm.model` |
| `ASTRO_LLM__TEMPERATURE` | `llm.temperature` |
| `ASTRO_LLM__TIMEOUT_SECONDS` | `llm.timeout_seconds` |
| `ASTRO_LLM__RETRIES` | `llm.retries` |
| `ASTRO_FEATURES__ASTROPHOTOGRAPHY` | `features.astrophotography` |
| `ASTRO_FEATURES__LIGHT_POLLUTION_ESTIMATION` | `features.light_pollution_estimation` |
| `ASTRO_DEFAULTS__OBSERVER_LATITUDE` | `defaults.observer_latitude` |
| `ASTRO_DEFAULTS__OBSERVER_LONGITUDE` | `defaults.observer_longitude` |
| `ASTRO_DEFAULTS__TIMEZONE` | `defaults.timezone` |
| `ASTRO_DEFAULTS__BORTLE_CLASS` | `defaults.bortle_class` |
| `ASTRO_DEFAULTS__SEEING_SCALE` | `defaults.seeing_scale` |
| `ASTRO_LOGGING__LEVEL` | `logging.level` |
| `ASTRO_LOGGING__FORMAT` | `logging.format` |

Booleans accept `1`, `true`, `yes`, `on` (case-insensitive) as truthy and `0`, `false`, `no`, `off` as falsy. Numeric and integer fields are coerced; unknown env vars are ignored with a debug log entry.

## Design rationale

- **Single source of truth.** Defaults live in one JSON file; overrides flow through one loader, so no tool reads raw environment state ad hoc.
- **Fail-safe validation.** If the optional `jsonschema` package is missing, the loader falls back to an internal validator that enforces the same constraints, so the skill keeps running in minimal environments.
- **Immutability.** The returned `Config` is frozen to prevent tools from silently mutating shared state mid-session.
