# Contributing to HSOM Agent Tools

Thank you for your interest in **HSOM Agent Tools** (`hsom-agent-tools`)! This project is open source under the **[Mozilla Public License 2.0 (MPL-2.0)](./LICENSE)** and operates under an **Issue-First, Maintainer-Controlled** governance model guided by HSOM Advisors' North Star of **Fairness**.

## What We Welcome
- **Bug Reports**: Broken links, invalid Mermaid diagrams, rule contradictions, or validator defects.
- **Documentation Improvements**: Clarifications, typo fixes, and Diátaxis guide refinements.
- **Language References**: Focused, concise additions under `skills/language-coding-standards/references/` (e.g., Go, Rust, Dart/Flutter, C#).
- **Proposed Rules & Skills** *(Issue First)*: Open a Feature/Skill Proposal issue to align on scope, token-budget impact, and Cost Tier before opening a pull request.

## Contribution Workflow (Issue-First)
1. **Open an Issue First** for any new feature, skill, or rule change using `.github/ISSUE_TEMPLATE/feature_proposal.yml`. Small typo/doc fixes and bug fixes for confirmed issues may go straight to a PR.
2. **Fork & Branch from `main`**: Cut a dedicated, short-lived branch (`feat/<scope>`, `fix/<scope>`, or `docs/<scope>`) directly from `main`.
3. **Follow Repository Standards**:
   - Keep `rules/AGENTS.md` strictly concise (`< 24,000` bytes, no YAML frontmatter) — put detailed workflows in `skills/` or `docs/`.
   - Keep root `README.md` at `<= 150` lines.
   - Include all **4 standard Mermaid diagrams** (ISO 5807 / BPMN Business Process Flow, Sequence, Component, and Class) in any new or modified module `README.md` (`rules/`, `skills/*`, `tests/`).
   - Keep code adhering to HSOM universal clean-code limits: `<= 20` lines/function, `<= 3` positional arguments, `<= 120` chars/line, `<= 2` nested loops, and native docstrings (`PEP 257` + type hints for Python).
   - Keep **public repositories free of secrets, private emails, local paths, client details, or internal project IDs**.
4. **Verify Locally Before Opening a PR**:
   ```shell
   python3 -m py_compile tests/validate_plugin.py
   python3 tests/validate_plugin.py
   ```
5. **Sign Your Commits**: Verified/signed commits are required on `main` (SSH or GPG signing).
6. **Open a Pull Request**: Complete the checklist in [.github/PULL_REQUEST_TEMPLATE.md](./.github/PULL_REQUEST_TEMPLATE.md). All PRs require passing CI (`Validate Plugin`) and review approval from `@ashleygarner-hsom` (`.github/CODEOWNERS`).

## Licensing of Contributions
By submitting a pull request to this repository, you agree that your contributions are licensed under the **[Mozilla Public License 2.0 (MPL-2.0)](./LICENSE)**. Improvements to existing `MPL-2.0` files remain open source.

## Questions & Security
- General inquiries: `info@hsomadvisors.com`
- Security vulnerabilities: Do **not** open a public issue. Follow [SECURITY.md](./SECURITY.md).
- Community expectations: Please follow our [Code of Conduct](./CODE_OF_CONDUCT.md).
