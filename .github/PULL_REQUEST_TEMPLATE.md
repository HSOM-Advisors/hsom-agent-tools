## Summary
<!-- Concisely explain what changed and why. Link the related Issue below. -->

- Related Issue: #

## Change Type
- [ ] Bug fix
- [ ] Documentation / How-To improvement
- [ ] New language reference
- [ ] Cross-agent manifest / compatibility fix
- [ ] New skill or rule change *(requires prior approved Issue)*
- [ ] CI / validation / packaging / eval harness

## Quality & Governance Checklist
- [ ] Changes are on a dedicated short-lived branch cut from `main`.
- [ ] Architectural / non-trivial changes were reviewed via an approved `implementation_plan.md`.
- [ ] Any new or modified module (`rules/`, `skills/*`, `scripts/`, `tests/`, `tests/evals/`) includes all **4 Mermaid diagrams** (ISO/BPMN Business Process Flow, Sequence, Component, Class).
- [ ] Root `README.md` Dependency Matrix and `docs/README.md` (if docs changed) are updated; root `README.md` remains `<= 150` lines.
- [ ] Version parity maintained across `plugin.json`, `.claude-plugin/`, `.cursor-plugin/`, and `gemini-extension.json` (if bumping version).
- [ ] Testing Decision Matrix followed (Tier 0 static check vs. Golden Eval assertion/scenario in `tests/evals/`).
- [ ] Marginal cost tier assessed (**Tier 0 / 1 / 2**) and license compatibility verified against **`MPL-2.0`**.
- [ ] **Public-Hygiene Check**: Zero secrets, private emails, local machine paths, client specifics, or internal project IDs added.
- [ ] Local verification passes:
  - `python3 -m py_compile tests/validate_plugin.py scripts/build_release.py tests/evals/graders.py tests/evals/run_evals.py`
  - `python3 tests/validate_plugin.py`
  - `agy plugin validate . --strict`
  - `python3 tests/evals/run_evals.py --dry-run`
  - `python3 scripts/build_release.py --dry-run`
- [ ] Commits are signed (SSH / GPG).
