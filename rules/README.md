# Always-On Rules Engine (`rules/AGENTS.md`)

## 1. Purpose & Description
[AGENTS.md](./AGENTS.md) is the **Tier 1 universal always-on governance specification** bundled by `hsom-agent-tools`. Whenever the plugin is enabled, Antigravity automatically merges `rules/AGENTS.md` into the active rule set of every workspace. It enforces HSOM Advisors' baseline invariants while keeping token overhead compact (~6 KB, well below the 24 KB per-file cap and 20,000-token global rules budget).

`hsom-agent-tools` ships `rules/AGENTS.md` directly inside the plugin bundle so every workspace receives the exact governed rule set via `agy plugin install` (root `AGENTS.md` and `GEMINI.md` symlinks are intentionally omitted to keep `agy plugin validate --strict` warning-free).

## 2. General Architecture
- **Delivery Mechanism**: Antigravity Plugin auto-ingestion via `~/.gemini/config/plugins/hsom-agent-tools/rules/AGENTS.md`.
- **Format Constraint**: Plain Markdown with **no YAML frontmatter** (per Antigravity plugin rule specification).
- **Size Constraint**: Strictly under `24,000` bytes so it is never truncated or demoted to a file pointer.
- **Delegation Strategy**: Declares crisp invariants inline and points to the 6 on-demand skills under `../skills/` for deep rubrics, templates, and language-specific idioms.

## 3. Specific Technical Design

| Section in `rules/AGENTS.md` | Enforced Contract | Delegated On-Demand Skill |
| :--- | :--- | :--- |
| §1 Firm Identity, Open-Source Default & Cost Sustainability | Fairness North Star, `MPL-2.0` default, zero embedded secrets, BYOK/Free-Core modularity | [hsom-advisory-context](../skills/hsom-advisory-context/README.md), [feature-cost-economics](../skills/feature-cost-economics/README.md) |
| §2 Universal Code Cleanliness & Native IntelliSense | ≤20 lines/fn, ≤3 args, ≤120 chars, ≤2 nested loops, purity, DRY, native docstrings + traceability tags | [language-coding-standards](../skills/language-coding-standards/README.md) |
| §3 Per-Chat Git Branch Isolation | 1 chat = 1 branch cut from `main`, start-of-chat `git status`/branch check | Self-contained invariant |
| §4 Grill-Me + Mandatory `/plan` Approval Gate | 1 question/turn + `implementation_plan.md` (`RequestFeedback: true`) before any code edits | [traceability-and-diagrams](../skills/traceability-and-diagrams/README.md), [feature-cost-economics](../skills/feature-cost-economics/README.md) |
| §5 Token-Aware 3-Tier Traceability & Baseline-First | Root `README.md` ≤150 lines, 4 diagrams per module README, baseline commit before edits, Diátaxis `docs/` | [traceability-and-diagrams](../skills/traceability-and-diagrams/README.md), [diataxis-documentation](../skills/diataxis-documentation/README.md) |
| §6 Deterministic Indexing Only | Central Dependency Matrix only; forbid hand-maintained prose symbol indexes; run configured indexers | [traceability-and-diagrams](../skills/traceability-and-diagrams/README.md) |
| §7 Multi-Agent & Subagent Orchestration | Read-only fan-out (3+ coupled modules), skip for 1–3 files, disjoint writes, coordinator-only `/plan` gate | [multi-agent-orchestration](../skills/multi-agent-orchestration/README.md) |

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start([Start: Agent Session Opens in Any Repo]) --> LoadRules[[Auto-Inject rules/AGENTS.md into Context]]
    LoadRules --> CheckBudget{Size <= 24 KB &<br/>Global Budget OK?}
    CheckBudget -- Yes --> EnforceBranch[Enforce Start-of-Chat Branch Check]
    CheckBudget -- No --> TrimAlert[/Flag Rule Bloat & Refactor Details to Skills/]
    TrimAlert --> EnforceBranch
    EnforceBranch --> RequestType{Code or Config<br/>Modification Requested?}
    RequestType -- No --> DirectReply[Execute Read-Only Query / Advisory Reply]
    RequestType -- Yes --> PlanGate[[Run Grill-Me + Draft implementation_plan.md]]
    PlanGate --> Approval{Engineer Approves<br/>Plan Artifact?}
    Approval -- No --> PlanGate
    Approval -- Yes --> ExecuteCode[Execute Edits Under Clean-Code & Docstring Limits]
    ExecuteCode --> End([End: Verified Change Ready on Feature Branch])
    DirectReply --> End
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Engineer as Human Engineer
    participant Runtime as Antigravity Runtime
    participant Rules as rules/AGENTS.md
    participant Skill as On-Demand Skill (skills/*)
    participant Workspace as Target Repository

    Runtime->>Rules: Ingest always-on plain-markdown rules
    Rules-->>Runtime: Guardrails + skill routing pointers active
    Engineer->>Runtime: Submits engineering task
    Runtime->>Workspace: Check git status & active branch
    Runtime->>Skill: Load matching SKILL.md only when task triggers domain
    Skill-->>Runtime: Returns detailed rubric, template, or language guide
    Runtime->>Engineer: Present implementation_plan.md (RequestFeedback: true)
    Engineer->>Runtime: Approve plan
    Runtime->>Workspace: Apply edits adhering to rules §1–§7
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    PluginInstall["agy plugin install<br/>(hsom-agent-tools)"] --> Core["rules/AGENTS.md<br/>(7 Universal Sections)"]
    Core -->|"Routes advisory"| S1["hsom-advisory-context"]
    Core -->|"Routes diagrams/index"| S2["traceability-and-diagrams"]
    Core -->|"Routes docs/"| S3["diataxis-documentation"]
    Core -->|"Routes cost/license"| S4["feature-cost-economics"]
    Core -->|"Routes language idioms"| S5["language-coding-standards"]
    Core -->|"Routes delegation"| S6["multi-agent-orchestration"]
    Core -.->|"Governed by"| LocalOverrides["Workspace Local GEMINI.md<br/>(Domain-Only Context)"]
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class AlwaysOnRuleFile {
        +string path = "rules/AGENTS.md"
        +boolean hasFrontmatter = false
        +int maxBytes = 24000
        +RuleSection[] sections
    }

    class RuleSection {
        +int number
        +string heading
        +string invariantSummary
        +string[] delegatedSkills
    }

    class ImplementationPlanGate {
        +boolean requiresBusinessProcessFlow = true
        +boolean requiresCostTierCheck = true
        +boolean requiresBlastRadiusCheck = true
        +boolean requiresTraceabilityMatrix = true
        +boolean requiresHumanApproval = true
    }

    class CleanCodeLimits {
        +int maxFunctionLines = 20
        +int maxPositionalArgs = 3
        +int maxLineLength = 120
        +int maxNestedLoops = 2
        +boolean pureFunctionsPreferred = true
    }

    AlwaysOnRuleFile "1" *-- "7" RuleSection : contains
    RuleSection --> ImplementationPlanGate : enforces (§4)
    RuleSection --> CleanCodeLimits : enforces (§2)
```
