#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Type-safe configuration loader for the astronomy observation advisor.

Loads ``config/default_config.json``, applies ``ASTRO_``-prefixed environment
overrides, and validates the result against ``config/config.schema.json``.

A bundled fallback validator enforces the same constraints when the optional
``jsonschema`` package is unavailable, so the skill never hard-fails on a
missing optional dependency.
"""

from __future__ import annotations

import json
import os
from copy import deepcopy
from pathlib import Path
from types import MappingProxyType
from typing import Any, Dict, Mapping, Tuple

from .utils import get_logger

_LOG = get_logger("astro-advisor.config")

_THIS_DIR = Path(__file__).resolve().parent
_SKILL_ROOT = _THIS_DIR.parent
_DEFAULT_CONFIG_PATH = _SKILL_ROOT / "config" / "default_config.json"
_SCHEMA_PATH = _SKILL_ROOT / "config" / "config.schema.json"

_TRUTHY = {"1", "true", "yes", "on"}
_FALSY = {"0", "false", "no", "off"}


class ConfigError(ValueError):
    """Raised when configuration fails validation."""


class Config:
    """Immutable, attribute-addressable configuration container."""

    __slots__ = ("_data",)

    def __init__(self, data: Dict[str, Any]):
        object.__setattr__(self, "_data", data)

    def __getattr__(self, name: str) -> Any:
        try:
            value = self._data[name]
        except KeyError as exc:  # pragma: no cover - guarded by validation
            raise AttributeError(name) from exc
        if isinstance(value, dict):
            return Config(value)
        return value

    def __getitem__(self, key: str) -> Any:
        return self.__getattr__(key)

    def __contains__(self, key: str) -> bool:
        return key in self._data

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def to_dict(self) -> Mapping[str, Any]:
        return MappingProxyType(self._data)

    def __repr__(self) -> str:
        return f"Config({json.dumps(self._data, default=str)})"


def _coerce(env_value: str, spec: Dict[str, Any]) -> Any:
    """Coerce a string environment value to the type implied by the schema."""
    declared_type = spec.get("type")
    if declared_type == "integer":
        return int(float(env_value))
    if declared_type == "number":
        return float(env_value)
    if declared_type == "boolean":
        low = env_value.strip().lower()
        if low in _TRUTHY:
            return True
        if low in _FALSY:
            return False
        raise ConfigError(f"Cannot coerce {env_value!r} to boolean")
    return env_value


def _apply_env_overrides(data: Dict[str, Any],
                         schema: Dict[str, Any]) -> Dict[str, Any]:
    """Apply ASTRO_-prefixed environment overrides to a copy of ``data``."""
    result = deepcopy(data)
    properties = schema.get("properties", {})

    for env_key, raw_value in os.environ.items():
        if not env_key.startswith("ASTRO_"):
            continue
        path = env_key[len("ASTRO_"):].lower().split("__")
        node = result
        schema_node = schema
        navigated: list = []
        ok = True
        for i, part in enumerate(path):
            navigated.append(part)
            schema_props = schema_node.get("properties", {})
            if part not in schema_props:
                _LOG.debug("Ignoring unknown env override %s (no schema key %s)",
                           env_key, ".".join(navigated))
                ok = False
                break
            schema_node = schema_props[part]
            is_leaf = i == len(path) - 1
            if is_leaf:
                try:
                    coerced = _coerce(raw_value, schema_node)
                except (ValueError, TypeError) as exc:
                    _LOG.warning("Could not coerce %s=%r (%s); skipping",
                                 env_key, raw_value, exc)
                    ok = False
                    break
                node[part] = coerced
            else:
                if part not in node or not isinstance(node[part], dict):
                    _LOG.debug("Skipping %s: intermediate key %s missing",
                               env_key, ".".join(navigated))
                    ok = False
                    break
                node = node[part]
        if ok:
            _LOG.debug("Applied env override %s", env_key)

    return result


# ---------------------------------------------------------------------------
# Bundled fallback validator (used when jsonschema is unavailable)
# ---------------------------------------------------------------------------
def _fallback_validate(instance: Any, schema: Dict[str, Any],
                       path: str = "$") -> None:
    """A minimal validator covering the subset of draft-07 we use."""
    stype = schema.get("type")
    if stype is not None:
        ok = False
        if stype == "object":
            ok = isinstance(instance, dict)
        elif stype == "array":
            ok = isinstance(instance, list)
        elif stype == "string":
            ok = isinstance(instance, str)
        elif stype == "integer":
            ok = (isinstance(instance, int) and not isinstance(instance, bool)) or \
                 (isinstance(instance, float) and instance.is_integer())
        elif stype == "number":
            ok = isinstance(instance, (int, float)) and not isinstance(instance, bool)
        elif stype == "boolean":
            ok = isinstance(instance, bool)
        if not ok:
            raise ConfigError(f"{path}: expected {stype}, got {type(instance).__name__}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        for bound in ("minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum"):
            if bound in schema:
                limit = schema[bound]
                if bound == "minimum" and instance < limit:
                    raise ConfigError(f"{path}: {instance} < minimum {limit}")
                if bound == "maximum" and instance > limit:
                    raise ConfigError(f"{path}: {instance} > maximum {limit}")
                if bound == "exclusiveMinimum" and instance <= limit:
                    raise ConfigError(f"{path}: {instance} <= exclusiveMinimum {limit}")
                if bound == "exclusiveMaximum" and instance >= limit:
                    raise ConfigError(f"{path}: {instance} >= exclusiveMaximum {limit}")

    if "enum" in schema and instance not in schema["enum"]:
        raise ConfigError(f"{path}: {instance!r} not in enum {schema['enum']}")

    if "pattern" in schema and isinstance(instance, str):
        import re
        if not re.match(schema["pattern"], instance):
            raise ConfigError(f"{path}: {instance!r} does not match {schema['pattern']}")

    if schema.get("additionalProperties") is False and isinstance(instance, dict):
        allowed = set(schema.get("properties", {}).keys())
        extra = set(instance.keys()) - allowed
        if extra:
            raise ConfigError(f"{path}: unexpected properties {sorted(extra)}")

    if "required" in schema and isinstance(instance, dict):
        missing = set(schema["required"]) - set(instance.keys())
        if missing:
            raise ConfigError(f"{path}: missing required {sorted(missing)}")

    if "minItems" in schema and isinstance(instance, list):
        if len(instance) < schema["minItems"]:
            raise ConfigError(f"{path}: fewer than {schema['minItems']} items")

    if isinstance(instance, dict):
        for key, subschema in schema.get("properties", {}).items():
            if key in instance:
                _fallback_validate(instance[key], subschema, f"{path}.{key}")


def _validate(instance: Any, schema: Dict[str, Any]) -> None:
    try:
        import jsonschema  # type: ignore
    except ImportError:
        _LOG.debug("jsonschema unavailable; using bundled fallback validator")
        _fallback_validate(instance, schema)
        return
    jsonschema.validate(instance=instance, schema=schema)


def load_config(config_path: str | os.PathLike[str] | None = None,
                schema_path: str | os.PathLike[str] | None = None) -> Config:
    """Load, override, and validate configuration. Returns a frozen Config."""
    cpath = Path(config_path) if config_path else _DEFAULT_CONFIG_PATH
    spath = Path(schema_path) if schema_path else _SCHEMA_PATH

    if not cpath.exists():
        raise ConfigError(f"Config file not found: {cpath}")
    if not spath.exists():
        raise ConfigError(f"Schema file not found: {spath}")

    with cpath.open("r", encoding="utf-8") as fh:
        base = json.load(fh)
    with spath.open("r", encoding="utf-8") as fh:
        schema = json.load(fh)

    merged = _apply_env_overrides(base, schema)
    _validate(merged, schema)
    _LOG.debug("Configuration loaded and validated from %s", cpath)
    return Config(merged)


def load_config_or_default() -> Tuple[Config, str]:
    """Load config, returning it plus a human-readable source description.

    On validation failure the default config is reloaded (without overrides)
    so callers always get a usable object, and the error is logged.
    """
    try:
        cfg = load_config()
        return cfg, "default_config.json + env overrides"
    except ConfigError as exc:
        _LOG.error("Config validation failed (%s); falling back to defaults", exc)
        with _DEFAULT_CONFIG_PATH.open("r", encoding="utf-8") as fh:
            base = json.load(fh)
        return Config(base), "default_config.json (overrides rejected)"


if __name__ == "__main__":
    cfg, source = load_config_or_default()
    print(f"Loaded from: {source}")
    print(json.dumps(cfg.to_dict(), indent=2, default=str))
