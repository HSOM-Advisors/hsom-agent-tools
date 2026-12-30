# Changelog

All notable changes to **HSOM Agent Tools** (`hsom-agent-tools`) are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) aligned with `version` in [plugin.json](./plugin.json).

## [Unreleased]

### Added
- Community Health and governance files: [CONTRIBUTING.md](./CONTRIBUTING.md), [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md), [SECURITY.md](./SECURITY.md), `.github/CODEOWNERS`, `.github/PULL_REQUEST_TEMPLATE.md`, and `.github/ISSUE_TEMPLATE/` forms.
- Zero-dependency Python validation suite ([tests/validate_plugin.py](./tests/validate_plugin.py) + [tests/README.md](./tests/README.md)) covering 9 checks including a **Public-Hygiene Gate** and a self-enforcing **Python Standards AST Check**.
- GitHub Actions CI workflow (`.github/workflows/validate.yml`) running with minimal `contents: read` permissions on pushes and pull requests to `main`.
- Reusable Diátaxis How-To guide: [Preparing a Public Open-Source Repository](./docs/how-to/preparing-public-open-source-repo.md).

### Changed
- Sanitized `skills/hsom-advisory-context/` and root `README.md` for public open-source distribution, separating confidential firm/client/principal context into a private companion plugin.
- Clarified the 20-executable-line function limit (excluding native docstrings/docblocks) in `rules/AGENTS.md` and expanded `skills/language-coding-standards/references/python.md` to full JS/TS IntelliSense docstring parity.

## [1.0.0] - 2026-12-28

### Added
- Initial Antigravity plugin manifest (`plugin.json`), `MPL-2.0` [LICENSE](./LICENSE), and SVG emblem (`assets/logo.svg`).
- Always-on universal engineering governance rules (`rules/AGENTS.md` + `rules/README.md`, symlinked as `GEMINI.md` and `AGENTS.md`).
- Six progressive-disclosure skills with 4-diagram technical `README.md` specifications:
  - `hsom-advisory-context`
  - `traceability-and-diagrams`
  - `diataxis-documentation`
  - `feature-cost-economics`
  - `language-coding-standards` (TypeScript/JS/GAS, Python, SQL/Snowflake references)
  - `multi-agent-orchestration`
- Diátaxis documentation structure under `docs/` (`tutorials/`, `how-to/`, `reference/`, `explanation/`) and root `README.md` executive index with ISO 5807 / BPMN Business Process Flow and Central Dependency Matrix.
