# Contributing

Thank you for considering a contribution to the Amateur Astronomy Observation Planning Advisor.

## Development setup

```bash
python -m venv .venv
. .venv/Scripts/activate      # Windows
# source .venv/bin/activate    # macOS/Linux
pip install -r requirements.txt
```

## Running checks

```bash
# Self-validate the skill structure, schemas, config, and imports
python -m scripts.validate_skill

# Run the full test suite (stdlib unittest, no pytest required)
python -m unittest discover -s tests -p "test_*.py" -v

# Smoke-test every tool end to end
python -m scripts.run_demo
```

## Where to make changes

- **Domain knowledge / methodology:** `references/*.md`. Each file operationalizes a named methodology and lists the applied sources from `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`. Keep the citations in sync.
- **Deterministic calculations:** `scripts/*.py`. Every astronomical quantity is computed here, not in prose. If you change a formula, update the matching test in `tests/` and cite the source.
- **Output contracts:** `assets/schemas/*.json`. Any change to a structured output must update the schema and the corresponding template in `assets/templates/`.
- **Configuration:** `config/default_config.json` + `config/config.schema.json`. Defaults and their constraints must stay in sync.
- **Guardrails:** `references/guardrails.md` + `scripts/hooks.py`. Solar safety (ISO 12312-2) is mandatory and must never be weakened.

## Adding a new tool

1. Implement the handler in `scripts/` (stdlib only; side-effect-free unless writing a user-requested file).
2. Register it in `scripts/tool_registry.py` with an input JSON schema and a `TOOLS` entry.
3. Reference it from `SKILL.md` Step 3 and the relevant `references/*.md` file.
4. Add tests in `tests/`.
5. Run `python -m scripts.validate_skill` and the test suite.

## Sourcing standard

This skill grounds advice in named, citable sources. New claims must cite a real, verifiable source in `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`. Do not fabricate citations; flag uncertain details as in that file. Quantitative methods must be reproducible from the cited source.

## Style

- Stdlib-only Python (3.9+); `jsonschema` is the only optional dependency.
- No placeholders, stubs, or TODOs in committed code.
- Keep `SKILL.md` ASCII and under the skill-creator length limits (description <= 1024 chars).

---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
