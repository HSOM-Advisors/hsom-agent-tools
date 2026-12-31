# Changelog

All notable changes to **HSOM Agent Tools** (`hsom-agent-tools`) are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) aligned with `version` in [plugin.json](./plugin.json).

## [Unreleased]

## [1.1.0] - 2026-12-31

### Added
- Cross-agent standard manifests synced in CI: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.cursor-plugin/plugin.json`, and `gemini-extension.json`, plus a **Cross-Agent Packaging & Support Matrix** welcoming community testers.
- Deterministic Tier 0 release packager ([scripts/build_release.py](./scripts/build_release.py) + [scripts/README.md](./scripts/README.md)) and GitHub Actions release workflow (`.github/workflows/release.yml`) emitting stripped `.tar.gz`, `.zip`, and `SHA256SUMS.txt` bundles.
- Lightweight BYOK Golden Eval harness ([tests/evals/](./tests/evals/README.md)): 9 holistic scenarios (`scenarios.json`), deterministic zero-credit Python graders (`graders.py`), CLI runner (`run_evals.py` defaulting to `--dry-run`), Contributor Testing Decision Matrix, Credit-Tuning Playbook, and manual `.github/workflows/evals.yml`.
- Diátaxis How-To guide: [Packaging, Distributing & Releasing](./docs/how-to/packaging-and-releasing.md) and root `.gitignore`.
- Community Health and governance files: [CONTRIBUTING.md](./CONTRIBUTING.md), [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md), [SECURITY.md](./SECURITY.md), `.github/CODEOWNERS`, `.github/PULL_REQUEST_TEMPLATE.md`, and `.github/ISSUE_TEMPLATE/` forms.
- Zero-dependency Python validation suite ([tests/validate_plugin.py](./tests/validate_plugin.py) + [tests/README.md](./tests/README.md)) expanded to **11 checks** (clean repo root, cross-agent manifest parity, 1:1 skill-to-eval coverage, Public-Hygiene Gate, and self-enforcing Python AST standards audit).
- GitHub Actions CI workflow (`.github/workflows/validate.yml`) running with minimal `contents: read` permissions on pushes and pull requests to `main`.
- Reusable Diátaxis How-To guide: [Preparing a Public Open-Source Repository](./docs/how-to/preparing-public-open-source-repo.md).

### Changed
- Removed root `AGENTS.md` and `GEMINI.md` symlinks so `agy plugin validate . --strict` passes with **0 errors and 0 warnings** for clean direct GitHub installs and Marketplace submission.
- Replaced manual symlink Quick Activation docs with enterprise `agy plugin install` workflows across `README.md`, `rules/README.md`, and `docs/tutorials/onboarding-a-repository.md`.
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
