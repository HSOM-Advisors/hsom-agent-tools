# Reference: Customization, Dependency Matrix & Diagram Contracts

Authoritative specifications enforced across repositories consuming `hsom-agent-tools`.

## 1. Plugin Manifest (`plugin.json`) Allowed Fields
Only documented top-level keys are honored by the Antigravity loader (unknown keys are silently discarded):

| Field | Type | Required | Constraint |
| :--- | :--- | :--- | :--- |
| `name` | `string` | Yes | Global unique kebab-case identifier (not install dir name). |
| `displayName` | `string` | No | Human-readable title shown in UI headers and cards. |
| `version` | `string` | No | Semantic version string (`MAJOR.MINOR.PATCH`). |
| `description` | `string` | No | 1–2 sentence summary matched by Marketplace search. |
| `logo` | `string` | No | Relative path (`.svg`, `.png`, `.jpg`, `.jpeg`, `.webp`); ≥128×128 square recommended. |
| `author` | `string \| object` | No | Name string or `{ "name": "...", "url": "https://..." }`. |
| `homepage` | `string` | No | External `https://` documentation URL. |
| `repository` | `string \| object` | No | Source repo URL or `{ "type": "git", "url": "https://..." }`. |
| `suggestedPrompts` | `string[]` | No | Up to 3 starter prompts displayed in plugin card/detail views. |
| `disabled` | `boolean` | No | Optional default-disabled flag (`config.json` user choice always wins). |

## 2. Central Capability & Data-Source Dependency Matrix Schema
Every HSOM repository root `README.md` (or `docs/ARCHITECTURE.md`) maintains one compact table with **one row per module/capability**:

| Column | Required Content |
| :--- | :--- |
| `Capability / Module` | Unique name of the module, skill, worker, or service. |
| `Category` | Classification (e.g., `Always-On Rule`, `Skill`, `Sync`, `Webhook`, `API`, `ETL`). |
| `Reads From` | External data sources, DB tables, Notion Data Sources, Sheets tabs, or upstream files read. |
| `Writes To` | External data sources, mutated properties/schemas, or generated outputs written. |
| `Shared Modules / Contracts` | Reusable utilities, interfaces, or sibling skills coupled to this module. |
| `Technical Spec` | Relative clickable link to the module's co-located `README.md`. |

## 3. Standard ISO 5807 / BPMN Mermaid Business Process Flow Shapes

| Concept | Mermaid Syntax | Shape | Usage Rule |
| :--- | :--- | :--- | :--- |
| Start / End Terminal | `id([Label])` | Stadium | Trigger event or terminal business outcome. |
| Human Input / Output | `id[/Label/]` | Parallelogram | Prompt, review, approval request, or manual I/O. |
| Process Step | `id[Label]` | Rectangle | Standard operational or engineering activity. |
| Subroutine / Capability | `id[[Label]]` | Double-framed rectangle | Automated capability, helper module, or invoked skill/subagent. |
| Decision / Gate | `id{Label?}` | Diamond | Branching logic or human approval gateway. |
| Data / Repo Store | `id[(Label)]` | Cylinder | Database, sheet, repository, or artifact store. |

> Always quote labels containing parentheses, brackets, or slashes (e.g., `parse["Parse Payload (JSON)"]`).

## 4. `implementation_plan.md` Required Sections
1. **Business & Process Impact** (including ISO 5807 / BPMN Business Process Flow).
2. **Cost, Licensing & Marginal Footprint Impact** (Tier 0 / Tier 1 / Tier 2 + dependency licenses).
3. **Cross-Feature Blast Radius & Invariant Check** (derived from Central Dependency Matrix + coupled sibling `README.md` inspection).
4. **Technical Design & Schematics** (Component `flowchart`, `sequenceDiagram`, `classDiagram`, and interface/file layout).
5. **End-to-End Traceability Matrix** (Tier 3 Business/Process ↔ Tier 2 Technical Spec ↔ Tier 1 Code Symbols).
6. **Step-by-Step Execution & Verification Plan**.

## 5. Deterministic Indexing Opt-In Convention
To opt a repository into automated symbol indexing, declare the exact command in the repo's local `GEMINI.md` (and wire it in `package.json` / `Makefile`):
- `Indexing Command`: e.g., `npm run docs:index` or `python3 scripts/build_symbol_index.py`
- `Generated Output`: e.g., `.agents/symbol-index.json` (git-ignored or CI-verified; **never** hand-edited by an agent).

## 6. Antigravity Rules Budget Constraints
- **Per-File Cap**: `24,000` bytes (`rules/AGENTS.md` after expanding any `@[label](path)` includes).
- **Global Aggregate Budget**: `20,000` tokens across all always-on and global rules.
- **Root `README.md` Target**: `≤150` lines to preserve on-demand reading efficiency.

## 7. Cross-Agent Manifest Parity Contracts
All companion manifests must mirror `plugin.json`'s canonical `name` and `version` (enforced by Tier 0 Check #8 in `tests/validate_plugin.py`):

| Harness | Manifest Path | Required Synced Fields | Support Status |
| :--- | :--- | :--- | :--- |
| Antigravity | `plugin.json` | Canonical `name`, `version` (10 allowed keys) | Native / Actively Tested |
| Claude Code | `.claude-plugin/plugin.json` | `name`, `version`, `skills: "./skills"` | Packaged / Community-Tested |
| Claude Marketplace | `.claude-plugin/marketplace.json` | `plugins[0].name`, `plugins[0].source: "./"` | Packaged / Community-Tested |
| Cursor | `.cursor-plugin/plugin.json` | `name`, `version`, `logo: "assets/logo.svg"` | Packaged / Community-Tested |
| Gemini CLI | `gemini-extension.json` | `name`, `version`, `contextFileName: "rules/AGENTS.md"` | Packaged / Community-Tested |

Root `AGENTS.md` and `GEMINI.md` files/symlinks are intentionally excluded (Check #7) so `agy plugin validate --strict` passes with zero warnings.

## 8. Golden Eval Scenario Schema (`tests/evals/scenarios.json`)
Every entry in `scenarios[]` declares `id`, `target_capability`, `category` (`skill` or `rule_guardrail`), `credit_budget` (`low` or `medium`), `fixture_note`, `prompt`, and `graders[]` (`{"kind": "<registered_grader>", "params": {...}}`). Tier 0 Check #9 enforces 1:1 skill coverage across `skills/*`, at least 3 `rule_guardrail` scenarios, and valid registered graders.
