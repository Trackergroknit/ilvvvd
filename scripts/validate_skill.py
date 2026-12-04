#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Self-validation for the amateur-astronomy observation advisor skill.

Validates that:
  * SKILL.md exists with valid YAML frontmatter (name + description).
  * All referenced reference files exist.
  * All JSON schemas in assets/schemas are valid JSON.
  * The default config validates against its schema.
  * Every script module imports without error.

Exit code 0 = all checks pass; non-zero = failures found.

CLI: python -m scripts.validate_skill
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import List, Tuple

from .utils import get_logger

_LOG = get_logger("astro-advisor.validate")

_THIS_DIR = Path(__file__).resolve().parent
_SKILL_ROOT = _THIS_DIR.parent


def _check(condition: bool, message: str, errors: List[str]) -> None:
    if not condition:
        errors.append(message)
        print(f"  FAIL: {message}")
    else:
        print(f"  ok:   {message}")


def validate_skill(skill_root: Path | None = None) -> Tuple[bool, List[str]]:
    skill_root = skill_root or _SKILL_ROOT
    errors: List[str] = []

    # 1. SKILL.md frontmatter
    skill_md = skill_root / "SKILL.md"
    _check(skill_md.exists(), "SKILL.md present", errors)
    if skill_md.exists():
        text = skill_md.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
        _check(m is not None, "SKILL.md has YAML frontmatter", errors)
        if m:
            fm = m.group(1)
            _check(re.search(r"^name:\s*\S+", fm, re.MULTILINE),
                   "frontmatter has 'name'", errors)
            _check(re.search(r"^description:\s*.+", fm, re.MULTILINE | re.DOTALL),
                   "frontmatter has 'description'", errors)

    # 2. Reference files referenced in SKILL.md exist
    if skill_md.exists():
        text = skill_md.read_text(encoding="utf-8")
        refs = re.findall(r"references/[A-Za-z0-9_\-]+\.md", text)
        for ref in sorted(set(refs)):
            _check((skill_root / ref).exists(), f"referenced file {ref} exists", errors)

    # 3. JSON schemas are valid JSON
    schemas_dir = skill_root / "assets" / "schemas"
    if schemas_dir.exists():
        for sf in schemas_dir.glob("*.json"):
            try:
                json.loads(sf.read_text(encoding="utf-8"))
                _check(True, f"schema {sf.name} is valid JSON", errors)
            except json.JSONDecodeError as exc:
                _check(False, f"schema {sf.name} is valid JSON ({exc})", errors)

    # 4. Config validates against schema
    cfg_path = skill_root / "config" / "default_config.json"
    sch_path = skill_root / "config" / "config.schema.json"
    if cfg_path.exists() and sch_path.exists():
        try:
            from .config_loader import load_config
            cfg = load_config(str(cfg_path), str(sch_path))
            _check(True, f"config validates (version {cfg.version})", errors)
        except Exception as exc:
            _check(False, f"config validates ({exc})", errors)

    # 5. Scripts import cleanly
    scripts_dir = skill_root / "scripts"
    modules = [
        "utils", "config_loader", "hooks", "moon_phase", "target_visibility",
        "bortle_estimator", "magnification_calc", "exposure_stack_calc",
        "seeing_estimator", "observation_plan_generator", "log_formatter",
        "tool_registry", "run_demo",
    ]
    # 6. tests directory exists
    _check((skill_root / "tests").is_dir(), "tests/ directory present", errors)
    # 7. research knowledge brain present
    _check((skill_root / "RESEARCH-PAPER-KNOWLEDGE-BRAIN.md").exists(),
           "RESEARCH-PAPER-KNOWLEDGE-BRAIN.md present", errors)
    import importlib
    for mod in modules:
        try:
            importlib.import_module(f"scripts.{mod}")
            _check(True, f"module scripts.{mod} imports", errors)
        except Exception as exc:
            _check(False, f"module scripts.{mod} imports ({exc})", errors)

    return (len(errors) == 0), errors


def main() -> int:
    ok, errors = validate_skill()
    print()
    if ok:
        print("ALL CHECKS PASSED")
        return 0
    print(f"{len(errors)} CHECK(S) FAILED")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())