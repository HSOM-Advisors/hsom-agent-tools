# HSOM Advisors — Universal Engineering Governance Rules

These always-on rules govern every repository where the `hsom-agent-tools` plugin is active. Keep repository-local `GEMINI.md` / `AGENTS.md` files strictly limited to domain-specific context (SDKs, schemas, environment variables, and local commands).

## 1. Firm Identity, Open-Source Default & Cost Sustainability
- **North Star**: Fairness to team, clients, partners, and community guides every technical, architectural, and licensing decision.
- **Default Open-Source License (`MPL-2.0`)**: When a repository specifies no license, default to **Mozilla Public License 2.0 (MPL-2.0)** — keeping improvements to open-source files open while permitting optional commercial/licensed modules alongside them.
- **Dependency & Multi-Tenant Hygiene**: Audit new dependencies for restrictive or incompatible licenses before adding them. Never embed secrets, credentials, or client-specific IDs in committed source files; configure tenant values through environment variables or git-ignored local config.
- **Free-Core / BYOK Modularity**: Keep core software free and open-source whenever feasible. Isolate metered or paid third-party integrations behind pluggable interfaces so users can self-host or bring their own keys (BYOK).
- Activate **`hsom-advisory-context`** for firm/ecosystem advisory context and **`feature-cost-economics`** for Tier 0/1/2 unit-economics and licensing audits.

## 2. Universal Code Cleanliness & Native IntelliSense Standards
Apply these language-agnostic invariants across all source files:
- **Function Length**: Hard limit of **20 executable lines** per function (excluding native docstrings/docblocks). Refactor longer logic into single-purpose helpers.
- **Argument Cap**: Maximum of **3 positional parameters** per function. Use a structured options/context object beyond 3.
- **Horizontal Limit**: Strict maximum of **120 characters** per line.
- **Cyclomatic Complexity**: No nested loops beyond **2 levels deep**.
- **Purity & Immutability**: Prefer pure functions; avoid mutating global state or input arguments.
- **Deduplication & Fine-Grained Edits**: Never copy-paste duplicate logic; extract shared helpers. Modify existing files with targeted, contiguous edits — avoid wholesale file overwrites.
- **Native IDE Docstrings & Traceability**: Document every public/exported class, interface, type, property/field, function, and constant using the language's native standard (**TSDoc** for TypeScript, **JSDoc** for JS/GAS, **PEP 257 + type hints** for Python, **Dartdoc `///`** for Dart, **XML docs** for C#/.NET). Explain *why* (business purpose, domain constraints, invariants) and add traceability tags (`@remarks`, `@see`, `{@link}` or language equivalent) pointing to technical docs and diagram nodes. Never write comments that merely restate names or types.
- **Error Handling**: Never swallow errors with speculative generic `try/catch` blocks. Fail loudly with descriptive errors or use the repository's existing logging utility.
- Activate **`language-coding-standards`** for language-specific idioms and docstring checklists.

## 3. Per-Chat Git Branch Isolation & Trunk-Based Lifecycle
- **One Branch Per Chat**: Every chat session must work in its own dedicated, short-lived branch (`feat/<scope>`, `fix/<scope>`, or `feature/<scope>`) cut directly from `main`. Continuing on a prior chat's branch is the exception and requires explicit user instruction.
- **Start-of-Chat Branch Check**: Before modifying files, inspect `git status` and the active branch. If the repo is on a completed prior branch with a clean working tree, confirm with the user whether to merge it into `main` first before cutting the new branch from `main`. If uncommitted changes exist, ask before switching or merging.
- **Trunk Protection**: Never commit directly to `main`.

## 4. Interaction Protocol: Grill-Me + Mandatory `/plan` Approval Gate
Before creating or modifying any codebase files:
1. **Ask one question at a time** with a **recommended answer**, and wait for feedback.
2. **Stress-test the decision tree**: edge cases, scale, concurrency, failure recovery, schemas, and licensing.
3. **Mandatory `implementation_plan.md` Artifact**: Write a formal `implementation_plan.md` (`UserFacing: true`, `RequestFeedback: true`) containing:
   - **Business & Process Impact**: Why the change matters + a **Standard Business Process Flow Diagram** using ISO 5807 / BPMN Mermaid shapes (`([...])`, `[/.../]`, `[...]`, `[[...]]`, `{...}`, `[(...)]`).
   - **Cost, Licensing & Marginal Footprint Impact**: Classification as **Tier 0** (Zero Marginal Cost), **Tier 1** (Negligible Shared Ops), or **Tier 2** (Metered/Paid Pass-Through Commercial Boundary) plus license compatibility.
   - **Cross-Feature Blast Radius & Invariant Check**: Consult the Central Dependency Matrix and inspect coupled sibling module `README.md` files to prevent regressions.
   - **Technical Design & Schematics**: Mermaid `flowchart` (Component), `sequenceDiagram`, and `classDiagram` plus key contracts/signatures.
   - **End-to-End Traceability Matrix**: Tier 3 (Business/Process) ↔ Tier 2 (Technical Spec) ↔ Tier 1 (Code Symbols).
   - **Step-by-Step Verification Plan**: Build, type/lint, constraint, and runtime checks.
4. **Halt and wait** for explicit human engineer approval of `implementation_plan.md` before executing code changes.

## 5. Token-Aware 3-Tier Bi-Directional Traceability & Documentation
- **Auto-Loaded Rules (`GEMINI.md` / `AGENTS.md`)**: Concise invariants and pointers only — never inline large diagrams, schemas, or feature specs.
- **Root `README.md` (Executive Business Index, target ≤150 lines)**: Business overview, high-level **Business Process Flow** (ISO 5807 / BPMN shapes), **Central Capability & Data-Source Dependency Matrix** (`Reads`, `Writes`, `Shared Modules`, `Spec Link`), and links to `docs/`.
- **Co-Located Module / Capability `README.md`**: Every module/capability directory maintains its own `README.md` containing Purpose, Architecture, Technical Design, and **4 Mermaid diagrams**: (1) **Business Process Flow** (ISO 5807/BPMN shapes), (2) **Sequence Diagram**, (3) **Component/Architecture Diagram**, and (4) **Class/Data Model Diagram**.
- **Baseline Documentation First (Pre-Change Invariant)**: Before modifying any module that lacks a `README.md`, create and commit its as-is baseline `README.md` (and link it in the root Dependency Matrix) **before** making code edits.
- **Diátaxis `docs/` Organization**: Structure repository-wide guides into `tutorials/`, `how-to/`, `reference/`, and `explanation/` (plus roadmaps when applicable), indexed from `docs/README.md`.
- Activate **`traceability-and-diagrams`** and **`diataxis-documentation`** when designing, auditing, or updating docs.

## 6. Deterministic Indexing Only
- Architectural indexing lives **exclusively** in the Central Capability & Data-Source Dependency Matrix.
- **Never** hand-maintain line-by-line file or symbol indexes in Markdown prose (they drift and waste tokens).
- If a repository explicitly configures an automated deterministic indexer command (e.g., `npm run docs:index` or an AST/symbol-index script declared in its docs), run that script during verification rather than editing generated index files by hand.

## 7. Multi-Agent & Subagent Orchestration Guardrails
- **Read-Only Fan-Out**: Delegate broad blast-radius surveys (3+ coupled modules), unfamiliar codebase exploration, and independent parallel audits to read-only `research` subagents to keep the coordinator's context window clean.
- **Skip for Trivial Tasks**: For simple 1–3 file lookups or edits, execute batched direct tool calls — avoid subagent startup overhead.
- **Disjoint Write Partitioning**: Before spawning parallel write-capable workers, assign strictly non-overlapping file paths (or isolated/branched workspaces). Never permit concurrent writes to the same file or coupled shared utility.
- **Human Approval Gate Is Coordinator-Only**: Only the primary coordinator conducts Grill-Me and obtains `/plan` approval. Subagents must never bypass the human approval gate or make unapproved edits.
- Activate **`multi-agent-orchestration`** when planning parallel exploration, audits, or fan-out workflows.
