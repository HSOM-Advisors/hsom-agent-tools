# Explanation: Progressive Disclosure, Licensing & Blast-Radius Architecture

This document explains *why* `hsom-agent-tools` is designed around modular skills, `MPL-2.0`, a Central Dependency Matrix, deterministic indexing, and partitioned multi-agent orchestration.

## 1. Why Progressive Disclosure Instead of One Giant `GEMINI.md`
Antigravity enforces a **24 KB per-file cap** and a **20,000-token global aggregate budget** across all always-on rules. Stuffing TypeScript, Python, SQL, Diátaxis guides, diagram contracts, and firm consulting playbooks into one always-on file causes two problems:
- **Wasted Context Every Turn**: A Python repo pays token costs for Google Apps Script and Snowflake rules on every single message.
- **Silent Truncation / Demotion**: Over-budget rules get truncated or demoted to bare file pointers.

By keeping **`rules/AGENTS.md` concise (~6 KB)** and placing deep playbooks inside **6 on-demand `skills/`**, agents pay only a tiny frontmatter index (`name` + `description`) up front and load full instructions only when a task genuinely needs them.

## 2. Why `MPL-2.0` Fits HSOM's Fairness North Star & Open-Core Model
Open-source licenses sit on a spectrum:
- **Permissive (`MIT`, `Apache-2.0`)**: Allows anyone to fork HSOM's open-source core, close the source, and sell it without returning improvements.
- **Strong Copyleft (`GPLv3`, `AGPLv3`)**: Forces the entire combined application (even separate commercial add-ons or SaaS integrations) to be open-sourced, which creates adoption friction for small business clients and hybrid licensing models.
- **Weak / File-Level Copyleft (`MPL-2.0`)**: The Fairness middle ground. Modifications to existing `MPL-2.0` files **must remain open-source** when distributed, protecting community work from being privatized. Because copyleft is scoped **per file**, separate proprietary or licensed modules (such as a **Tier 2** managed bank-feed adapter) can live cleanly alongside the open-source core without tainting the commercial module.

## 3. Why a Central Dependency Matrix + Targeted Inspection Beats Scanning Everything
Splitting technical designs and Mermaid diagrams into co-located module `README.md` files avoids reading 15 unrelated specs per task — but introduces a risk: *how do we catch cross-feature conflicts during design?*

The **Central Capability & Data-Source Dependency Matrix** solves this with O(1) lookup cost:
1. Reading one ~50-line table immediately surfaces every sibling sharing a data source (`Reads From`, `Writes To`) or `Shared Modules`.
2. The agent inspects **only those coupled sibling `README.md` files** during `/plan`.
3. Cross-feature invariants are verified *before* code is written, without paying full-repo scan costs.

## 4. Why Hand-Maintained Code Indexes Fail vs. Deterministic Indexers
Hand-written Markdown symbol/line-number maps maintained by LLMs drift rapidly, cause noisy Git merge conflicts, and burn tokens on every small edit. Modern engineering teams separate concerns:
- **Semantic Architecture** (which external DB/API/utility a module touches) → **Central Dependency Matrix** (low churn, maintained alongside module contracts).
- **Exact Symbols / References** → Native IDE/LSP search (`rg`, `git grep`, language server) or an **opt-in deterministic AST script** (`docs:index`) run during verification.

## 5. Why Context Isolation Matters for Multi-Agent Orchestration
Spawning subagents adds startup overhead and duplicate prompt cost, so small 1–3 file tasks belong in direct batched tool calls. Where subagents shine is **isolating noisy read-only exploration** (3+ coupled sibling audits, broad searches) and **high-throughput disjoint writes** (5+ independent module READMEs). Enforcing disjoint file ownership prevents race conditions, and keeping the Grill-Me + `/plan` gate strictly on the coordinator guarantees human architectural oversight is never bypassed.
