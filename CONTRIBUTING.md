# Contributing to HSOM Agent Tools

Thank you for your interest in **HSOM Agent Tools** (`hsom-agent-tools`)! This project is open source under the **[Mozilla Public License 2.0 (MPL-2.0)](./LICENSE)** and operates under an **Issue-First, Maintainer-Controlled** governance model guided by HSOM Advisors' North Star of **Fairness**.

## What We Welcome
- **Cross-Agent Testing & Compatibility *(Collaborators Wanted!)*:** Only **Google Antigravity** is actively tested by maintainers. If you use **Claude Code**, **Gemini CLI**, **Cursor**, or **OpenAI Codex / VS Code**, we warmly welcome reports, manifest fixes, and workflow feedback.
- **Bug Reports**: Broken links, invalid Mermaid diagrams, rule contradictions, or validator/packager defects.
- **Documentation Improvements**: Clarifications, typo fixes, and Diátaxis guide refinements.
- **Language References**: Focused, concise additions under `skills/language-coding-standards/references/` (e.g., Go, Rust, Dart/Flutter, C#).
- **Proposed Rules & Skills** *(Issue First)*: Open a Feature/Skill Proposal issue to align on scope, token-budget impact, and Cost Tier before opening a pull request.

## Contributor Local Dev Setup (vs. End-User Install)
End users should install released versions via `agy plugin install https://github.com/HSOM-Advisors/hsom-agent-tools`. While developing `hsom-agent-tools` itself, test local edits directly with:

```shell
agy plugin install ./
# Verify zero errors and zero warnings:
agy plugin validate . --strict
```

Do **not** commit root `AGENTS.md` or `GEMINI.md` symlinks—Tier 0 Check #7 rejects them so strict validation stays warning-free.

## Testing Decision Matrix: Tier 0 Static Check vs. Golden Prompts
Use this guide to decide which tests to update without inflating eval credit costs:

| Change Type | Tier 0 (`tests/validate_plugin.py`) | Golden Evals (`tests/evals/`) |
| :--- | :--- | :--- |
| Manifest, link, byte cap, diagram count, hygiene, or packaging rule | **Yes — update Check #1–#11** | No |
| New skill added (`skills/<name>/`) | **Automated 1:1 Check #9** | **Yes — add 1 holistic scenario** |
| New rule/section inside an existing workflow | Only if file-checkable | **Update existing scenario assertions** (avoid adding a new prompt) |
| New standalone runtime guardrail or regression fix | No | **Add 1 guardrail scenario or regression assertion** |
| Typos, Diátaxis guides, or CI refactors | Existing CI covers it | No |

See [tests/evals/README.md](./tests/evals/README.md) for the full Credit-Tuning Playbook.

## Contribution Workflow (Issue-First)
1. **Open an Issue First** for any new feature, skill, or rule change using `.github/ISSUE_TEMPLATE/feature_proposal.yml`. Small typo/doc fixes and confirmed bug fixes may go straight to a PR.
2. **Fork & Branch from `main`**: Cut a dedicated, short-lived branch (`feat/<scope>`, `fix/<scope>`, or `docs/<scope>`) directly from `main`.
3. **Follow Repository Standards**:
   - Keep `rules/AGENTS.md` strictly concise (`< 24,000` bytes, no YAML frontmatter).
   - Keep root `README.md` at `<= 150` lines.
   - Include all **4 standard Mermaid diagrams** (ISO/BPMN Business Process Flow, Sequence, Component, Class) in any module `README.md` (`rules/`, `skills/*`, `scripts/`, `tests/`, `tests/evals/`).
   - Keep code adhering to HSOM clean-code limits: `<= 20` executable lines/function, `<= 3` positional arguments, `<= 120` chars/line, `<= 2` nested loops, and native PEP 257 docstrings with type hints.
   - Keep **public repositories free of secrets, private emails, local paths, client details, or internal project IDs**.
4. **Verify Locally Before Opening a PR**:
   ```shell
   python3 -m py_compile tests/validate_plugin.py scripts/build_release.py tests/evals/graders.py tests/evals/run_evals.py
   python3 tests/validate_plugin.py
   agy plugin validate . --strict
   python3 tests/evals/run_evals.py --dry-run
   python3 scripts/build_release.py --dry-run
   ```
5. **Sign Your Commits**: Verified/signed commits are required on `main` (SSH or GPG signing).
6. **Open a Pull Request**: Complete [.github/PULL_REQUEST_TEMPLATE.md](./.github/PULL_REQUEST_TEMPLATE.md). All PRs require passing CI (`Validate Plugin`) and review approval from `@ashleygarner-hsom` (`.github/CODEOWNERS`).

## Licensing of Contributions
By submitting a pull request to this repository, you agree that your contributions are licensed under the **[Mozilla Public License 2.0 (MPL-2.0)](./LICENSE)**. Improvements to existing `MPL-2.0` files remain open source.

## Questions & Security
- General inquiries: `info@hsomadvisors.com`
- Security vulnerabilities: Do **not** open a public issue. Follow [SECURITY.md](./SECURITY.md).
- Community expectations: Please follow our [Code of Conduct](./CODE_OF_CONDUCT.md).
