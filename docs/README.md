# HSOM Agent Tools — Documentation Index (Diátaxis)

All repository-level guides follow the **Diátaxis framework**, keeping each file focused on one reader mode. Module-level technical designs and 4-diagram Mermaid specs live directly alongside each capability (`rules/README.md` and `skills/*/README.md`), indexed from the root [README.md](../README.md).

## Tutorials *(Learning-Oriented)*
- [Onboarding a Repository to HSOM Agent Tools](./tutorials/onboarding-a-repository.md) — Step-by-step walkthrough to link the plugin, create a lean local `GEMINI.md`, configure optional deterministic indexing, and bootstrap a Central Dependency Matrix.

## How-To Guides *(Task-Oriented)*
- [Packaging, Distributing & Releasing](./how-to/packaging-and-releasing.md) — Installing/upgrading via `agy plugin install`, building checksummed release bundles, running BYOK Golden Evals, and installing on community-tested harnesses.
- [Adding Language and Domain Skills](./how-to/adding-language-and-domain-skills.md) — Recipe for adding a new language reference file or authoring a new skill with its 4-diagram `README.md` and Dependency Matrix row.
- [Preparing a Public Open-Source Repository](./how-to/preparing-public-open-source-repo.md) — Checklist for separating private context, adding GitHub Community Health files, enabling Public-Hygiene CI, and configuring branch rulesets and repository security.

## Reference *(Information-Oriented)*
- [Customization, Matrix & Diagram Contracts](./reference/customization-and-matrix-contracts.md) — Authoritative schemas for `plugin.json`, the 6-column Dependency Matrix, ISO 5807 / BPMN Mermaid shapes, Tier 0–2 Cost Table, and deterministic indexing opt-in conventions.

## Explanation *(Understanding-Oriented)*
- [Progressive Disclosure, Licensing & Blast-Radius Architecture](./explanation/progressive-disclosure-architecture.md) — Why HSOM uses modular skills, compact rules, `MPL-2.0` file-level copyleft, deterministic indexing over prose symbol maps, and read-only subagent context isolation.
