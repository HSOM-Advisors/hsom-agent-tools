# How-To Guide: Adding Language References & Domain Skills

Use this recipe when expanding `hsom-agent-tools` for a new programming language, framework, or cross-repository HSOM workflow.

## Scenario A: Add a New Language Reference (Preferred for Polyglot Standards)
1. **Cut a feature branch** from `main` (e.g., `feat/lang-dart-flutter`).
2. **Draft `implementation_plan.md`** (`RequestFeedback: true`) covering the new reference file, traceability row, and zero-cost Tier 0 impact; wait for human approval.
3. **Create `skills/language-coding-standards/references/<language>.md`** covering:
   - Native docstring standard (e.g., Dartdoc `///`, GoDoc, Rustdoc `///`, XML docs) + `@remarks`/`@see` traceability intent.
   - Language-specific purity, typing, and performance idioms compatible with the universal limits (≤20 lines/fn, ≤3 args, ≤120 chars/line, ≤2 nested loops).
   - Concrete verification commands (`dart analyze`, `go vet`, `cargo clippy`, etc.).
4. **Register the new reference** in the dispatch table of [skills/language-coding-standards/SKILL.md](../../skills/language-coding-standards/SKILL.md) and update the Component diagram in [skills/language-coding-standards/README.md](../../skills/language-coding-standards/README.md).
5. **Commit, verify links, and merge via PR to `main`**.

## Scenario B: Add a New Standalone Skill
1. **Verify no name collision** against existing global plugins and skills in `skills/`.
2. **Cut a feature branch** from `main` (e.g., `feat/skill-<name>`).
3. **Draft and get approval for `implementation_plan.md`**.
4. **Create `skills/<kebab-case-name>/SKILL.md`** with required YAML frontmatter:
   ```yaml
   ---
   name: my-new-skill
   description: >-
     Third-person summary of what this skill does and exact trigger conditions.
   ---
   ```
5. **Create `skills/<kebab-case-name>/README.md`** containing Purpose, Architecture, Technical Design, and all **4 standard Mermaid diagrams** (ISO/BPMN Business Process Flow, Sequence Diagram, Component Diagram, Class Diagram).
6. **Update Routing & Central Index**:
   - Add one concise routing pointer line in [rules/AGENTS.md](../../rules/AGENTS.md) if always-on discovery benefits from it (keep total file well under `24,000` bytes).
   - Add the new row to the **Central Capability & Data-Source Dependency Matrix** in root [README.md](../../README.md).
   - Keep `plugin.json` valid (do not add undocumented top-level fields).
7. **Validate & Commit**: Confirm YAML frontmatter matches directory name, verify all relative links, check `rules/AGENTS.md` byte size (`< 24,000`), and verify all 4 Mermaid blocks render cleanly.
