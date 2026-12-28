---
name: traceability-and-diagrams
description: >-
  Enforces 3-tier bi-directional traceability (Code <-> Module README <->
  Root README/docs), ISO 5807 / BPMN Business Process Flow Mermaid shapes,
  the 4 required diagrams per module, Central Capability & Data-Source
  Dependency Matrix maintenance, Blast-Radius checks during /plan,
  Baseline-First documentation commits, and Deterministic Indexing rules.
  Use when planning changes, creating/updating READMEs, drawing Mermaid
  diagrams, auditing cross-feature impact, or checking repository indexing.
---

# 3-Tier Traceability, Mermaid Diagrams & Deterministic Indexing

Use this skill whenever designing changes, drafting `implementation_plan.md`,
creating or updating a module/capability `README.md`, or checking blast radius.

## 1. The 3-Tier Bi-Directional Traceability Chain
Every codebase change must maintain an unbroken auditable path:
1. **Tier 1 — Code (`src/**/*`)**: Language-native docstrings explaining *why*,
   domain constraints, and linking to the module's `README.md` and specific
   diagram nodes (`@remarks`, `@see`, `{@link}` or language equivalent).
2. **Tier 2 — Technical Architecture (`<module>/README.md`)**: Co-located
   module/capability documentation containing Purpose, Architecture, Technical
   Design, and **4 required Mermaid diagrams**.
3. **Tier 3 — Business & Process (Root `README.md` & `docs/`)**: Executive
   business overview, high-level **Business Process Flow**, and the **Central
   Capability & Data-Source Dependency Matrix**.

## 2. Baseline Documentation First (Pre-Change Invariant)
Before modifying any module/capability that lacks a `README.md`:
1. Generate its **as-is** baseline `README.md` (with all 4 Mermaid diagrams).
2. Register it in the root **Central Dependency Matrix**.
3. **Commit the baseline documentation BEFORE** editing any code or updating
   docs for the new feature.

## 3. Standard 4-Diagram Contract (Per Module / Capability `README.md`)
Every co-located module `README.md` must include:
1. **Business Process Flow (`flowchart TD`)** — highest level of intent using
   **ISO 5807 / BPMN Mermaid shapes**:
   - `([Start / End])` Stadium — trigger or terminal business outcome.
   - `[/User Input /]` Parallelogram — human prompt, review, or manual I/O.
   - `[Process Step]` Rectangle — standard operational/engineering step.
   - `[[Subroutine / Skill]]` Double-framed rectangle — automated capability,
     helper module, or invoked skill.
   - `{Decision?}` Diamond — branching condition or approval gate.
   - `[(Data Store)]` Cylinder — database, sheet, repository, or artifact store.
2. **Sequence Diagram (`sequenceDiagram` with `autonumber`)** — runtime call
   flow across actors, modules, and external services.
3. **Component / Architecture Diagram (`flowchart LR` or `TD`)** — module
   boundaries, dependencies, and data stores.
4. **Class / Data Model Diagram (`classDiagram`)** — key types, schemas,
   interfaces, or entities and their relationships.

> Quote any Mermaid node label containing parentheses, brackets, or slashes
> (e.g., `id["Parse Config (JSON)"]`) to prevent syntax errors.

## 4. Central Dependency Matrix & Blast-Radius Check
Maintain one compact table in root `README.md` (or `docs/ARCHITECTURE.md`) with
**one row per capability/module**:

| Capability / Module | Category | Reads From | Writes To | Shared Modules / Contracts | Technical Spec |
| :--- | :--- | :--- | :--- | :--- | :--- |

### Mandatory `/plan` Blast-Radius Procedure
1. Read the Central Dependency Matrix **first** (avoid scanning unrelated docs).
2. Identify every sibling module sharing any `Reads From`, `Writes To`, or
   `Shared Modules` entry with the target change.
3. Inspect the `README.md` of **only those coupled siblings** (fan out read-only
   `research` subagents if 3+ siblings are coupled).
4. Record findings in the `implementation_plan.md` **"Cross-Feature Blast
   Radius & Invariant Check"** table before requesting human approval.

## 5. Deterministic Indexing Protocol
- **Architectural Index**: Use the Central Dependency Matrix exclusively.
- **Forbidden Anti-Pattern**: Never hand-maintain line-by-line file maps or
  prose symbol indexes in Markdown — they drift immediately and burn tokens.
- **Opt-In Automated Indexers**: If a repository explicitly configures a
  deterministic indexer script (e.g., `docs:index` in `package.json`, a
  `Makefile` target, or an `indexing` directive in local `GEMINI.md`), execute
  that script during verification. Never hand-edit generated index outputs.

## 6. Verification Checklist
- [ ] Does every modified module have all 4 Mermaid diagrams (including ISO/BPMN shapes)?
- [ ] Did all coupled siblings from the Dependency Matrix get checked in `/plan`?
- [ ] Does the root Dependency Matrix reflect any new reads, writes, or shared utilities?
- [ ] If the repo opts into deterministic indexing, was the indexer command executed cleanly?
- [ ] Do all relative Markdown links resolve on disk?
