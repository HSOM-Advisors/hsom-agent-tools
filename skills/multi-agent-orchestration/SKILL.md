---
name: multi-agent-orchestration
description: >-
  Defines when and how to delegate work across read-only research subagents,
  specialized subagents, and parallel write-capable workers while preserving
  coordinator context cleanliness, disjoint file ownership, and the human
  /plan approval gate. Use when auditing 3+ coupled modules, running parallel
  checks, refactoring across 5+ independent modules, or designing workflows.
---

# Multi-Agent & Subagent Orchestration

Use this skill to decide *whether* to spawn subagents and *how* to partition
work safely without race conditions, wasted tokens, or bypassed approvals.

## 1. Decision Matrix: Direct Calls vs. Subagents

| Scenario | Recommended Strategy | Why |
| :--- | :--- | :--- |
| 1–3 known files to read or edit | **Batched direct tool calls** (no subagents) | Subagent startup latency and prompt overhead exceed the savings. |
| Broad exploration / unfamiliar repo | **Read-only `research` subagent** | Keeps thousands of search tokens out of coordinator context. |
| Blast-radius audit across **3+ coupled siblings** | **Parallel read-only `research` subagents** (1 per slice) | Faster wall-clock audit with compact summary returned to `/plan`. |
| Independent audits (security, licenses, docstrings, limits) | **Parallel read-only subagents** | Separates concerns and avoids cross-contamination of focus. |
| Generating baseline READMEs or refactors across **5+ independent modules** | **Parallel workers / workflow** with **disjoint file ownership** | High throughput with zero edit conflicts. |
| Live UI/browser checks or specialist domains (e.g., Firestore rules, a11y) | **Dedicated specialist subagent** | Uses domain-specific tooling and guardrails. |

## 2. Hard Safety & Governance Invariants
1. **Coordinator-Only Human Gate**: Only the primary coordinator interacts with
   the human engineer during Grill-Me and obtains explicit approval for
   `implementation_plan.md`. Subagents may assist with *read-only* discovery
   before approval, **never** unapproved code mutations.
2. **Disjoint Write Partitioning**: Before launching parallel write-capable
   workers, explicitly enumerate each worker's owned file paths. Two workers
   must **never** edit the same file, shared utility, or root Dependency Matrix
   concurrently. The coordinator integrates shared index updates (`README.md`,
   `docs/README.md`) after workers finish — or isolates workers in branched
   workspaces and merges sequentially.
3. **Clear Completion Criteria**: Every subagent brief must specify (a) exact
   scope/files owned, (b) invariants to verify, and (c) concise structured
   output to return (avoid dumping raw file contents back to coordinator).
4. **No Polling Loops**: After launching background subagents, continue
   independent work or yield the turn; rely on reactive completion messages.

## 3. Anti-Patterns to Avoid
- Spawning a subagent for a single `read_file` or small targeted edit.
- Allowing two write workers to touch a shared `utils/` file simultaneously.
- Passing vague instructions ("review the repo") instead of bounded slices.
- Letting a subagent modify files outside the approved `implementation_plan.md`.

## 4. Pre-Launch Checklist
- [ ] Does the task justify subagent overhead (3+ modules or noisy search)?
- [ ] For write-capable workers, has `implementation_plan.md` been approved?
- [ ] Are owned file paths 100% disjoint (or isolated in separate workspaces)?
- [ ] Are shared files (root `README.md`, `docs/README.md`) reserved for the coordinator?
