## Summary
<!-- Concisely explain what changed and why. Link the related Issue below. -->

- Related Issue: #

## Change Type
- [ ] Bug fix
- [ ] Documentation / How-To improvement
- [ ] New language reference
- [ ] New skill or rule change *(requires prior approved Issue)*
- [ ] CI / validation / repository governance

## Quality & Governance Checklist
- [ ] Changes are on a dedicated short-lived branch cut from `main`.
- [ ] Architectural / non-trivial changes were reviewed via an approved `implementation_plan.md`.
- [ ] Any new or modified module (`rules/`, `skills/*`, `tests/`) includes all **4 Mermaid diagrams** (ISO/BPMN Business Process Flow, Sequence, Component, Class).
- [ ] Root `README.md` Dependency Matrix and `docs/README.md` (if docs changed) are updated; root `README.md` remains `<= 150` lines.
- [ ] Marginal cost tier assessed (**Tier 0 / 1 / 2**) and license compatibility verified against **`MPL-2.0`**.
- [ ] **Public-Hygiene Check**: Zero secrets, private emails, local machine paths, client specifics, or internal project IDs added.
- [ ] Local validation passes:
  - `python3 -m py_compile tests/validate_plugin.py`
  - `python3 tests/validate_plugin.py`
- [ ] Commits are signed (SSH / GPG).
