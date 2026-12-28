---
name: diataxis-documentation
description: >-
  Guides organization of repository-wide documentation using the Diátaxis
  framework (Tutorials, How-To Guides, Reference, Explanation, plus Roadmaps)
  and token-aware modular README limits. Use when structuring docs/, creating
  guides, refactoring bloated README files, or auditing documentation layout.
---

# Diátaxis Documentation & Token-Aware Modularity

Use this skill when creating, organizing, or refactoring repository-level
documentation (`README.md` and `docs/`).

## 1. Token-Aware Documentation Hierarchy
Protect AI context budgets and human readability by separating documentation
by audience and load frequency:
1. **Always-On Rules (`GEMINI.md` / `AGENTS.md`)**: Strictly concise invariants
   and routing pointers — **no** diagrams, tutorials, or feature specs.
2. **Root `README.md` (Executive Index, target ≤150 lines)**:
   - One-paragraph business overview & license badge/notice.
   - High-level ISO 5807 / BPMN Business Process Flow diagram.
   - Compact **Central Capability & Data-Source Dependency Matrix**.
   - Links to `docs/README.md` and quick-start pointer.
   - *Move* verbose CLI dumps, template examples, and deep guides out into `docs/`.
3. **Co-Located Module `README.md`**: Technical specs and 4 Mermaid diagrams
   for that specific module only (see `traceability-and-diagrams`).
4. **Topical `docs/` (Diátaxis Quadrants)**: Focused, single-purpose guides
   read on demand.

## 2. The Four Diátaxis Quadrants
Never mix modes inside one file. Route each document into the right directory:

| Quadrant | Directory | Audience Need | Form | Example |
| :--- | :--- | :--- | :--- | :--- |
| **Tutorials** | `docs/tutorials/` | Learning-oriented | Safe, guided step-by-step lesson | `onboarding-a-repository.md` |
| **How-To Guides** | `docs/how-to/` | Task-oriented | Practical recipe for a concrete goal | `adding-language-and-domain-skills.md` |
| **Reference** | `docs/reference/` | Information-oriented | Crisp, authoritative specs & schemas | `customization-and-matrix-contracts.md` |
| **Explanation** | `docs/explanation/` | Understanding-oriented | Rationale, trade-offs, architecture | `progressive-disclosure-architecture.md` |

*(Optional)* **Roadmaps / Backlog**: Store deferred work and `TODO(ROADMAP-<ID>)`
tracking in `docs/roadmaps/` (linked from `docs/README.md`).

## 3. Atomic Synchronization Rules
- Always update `docs/README.md` whenever adding, renaming, or removing a guide.
- Keep cross-document links relative so they work identically on GitHub, VS Code,
  and local Antigravity workspaces.
- When refactoring a bloated root `README.md` (>150 lines), split long tutorials
  or API references into `docs/` rather than deleting useful information.

## 4. Verification Checklist
- [ ] Root `README.md` is concise (≤150 lines) and acts strictly as an index.
- [ ] Every guide under `docs/` serves exactly one Diátaxis quadrant.
- [ ] `docs/README.md` links every file inside `docs/`.
- [ ] All internal links are relative and resolve to existing files.
