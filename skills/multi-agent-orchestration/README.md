# Multi-Agent Orchestration Skill (`multi-agent-orchestration`)

## 1. Purpose & Description
[SKILL.md](./SKILL.md) encodes industry-standard **Context Isolation + Parallel Read, Partitioned Write** orchestration rules for HSOM projects. It teaches agents both *when* to delegate (broad exploration, 3+ coupled sibling audits, 5+ independent module fan-outs) and *when NOT* to spawn subagents (1–3 file tasks), while enforcing strict disjoint write ownership and preserving the human `/plan` approval gate.

## 2. General Architecture
- **Trigger Mode**: Progressive disclosure invoked during broad blast-radius surveys, multi-module documentation sprints, or parallel verification audits.
- **Rule Hook**: Operationalizes [rules/AGENTS.md](../../rules/AGENTS.md) §7.
- **Companion Skill**: Frequently paired with [traceability-and-diagrams](../traceability-and-diagrams/README.md) for parallel sibling `README.md` inspection and baseline README generation.

## 3. Specific Technical Design
- **§1 Decision Matrix**: Six-row routing table matching task shape to direct calls, read-only `research` subagents, parallel partitioned workers, or specialist subagents.
- **§2 Governance Invariants**: Coordinator-only Grill-Me & `/plan` gate, disjoint file-ownership partitioning (coordinator owns shared root indexes), explicit completion criteria, reactive wakeup (no polling).
- **§3 Anti-Patterns**: Blocks trivial subagent churn, overlapping writes, and unbounded prompts.
- **§4 Pre-Launch Checklist**: Four-point gate verified before invoking write-capable subagents.

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start([Start: Multi-Step Task Identified]) --> SizeCheck{Task Involves 3+ Modules<br/>or Noisy Broad Search?}
    SizeCheck -- No --> Direct[Execute Batched Direct Tool Calls<br/>in Coordinator Context]
    SizeCheck -- Yes --> WriteCheck{Will Subagents<br/>Modify Files?}
    WriteCheck -- No --> FanRead[[Fan Out Read-Only Research Subagents<br/>1 Bounded Slice Each]]
    FanRead --> Synth[Coordinator Synthesizes Concise<br/>Summary into /plan]
    WriteCheck -- Yes --> PlanGate{Human Approved<br/>implementation_plan.md?}
    PlanGate -- No --> Halt[/Halt: Obtain Coordinator /plan<br/>Approval First/]
    Halt --> PlanGate
    PlanGate -- Yes --> Partition[Assign Strictly Disjoint File Paths<br/>or Branched Workspaces]
    Partition --> FanWrite[[Run Parallel Write Workers]]
    FanWrite --> Integrate[Coordinator Updates Shared Root Matrix<br/>& Runs Final Verification]
    Direct --> End([End: Task Complete Without Clobbering])
    Synth --> End
    Integrate --> End
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Engineer as Human Engineer
    participant Coord as Coordinator Agent
    participant R1 as Research Subagent A
    participant R2 as Research Subagent B
    participant W1 as Write Worker A (Module 1)
    participant W2 as Write Worker B (Module 2)

    par Read-Only Blast-Radius Audit
        Coord->>R1: Inspect sibling Module A README
        Coord->>R2: Inspect sibling Module B README
        R1-->>Coord: Concise invariants summary A
        R2-->>Coord: Concise invariants summary B
    end
    Coord->>Engineer: Presents implementation_plan.md
    Engineer->>Coord: Approves plan
    par Disjoint Write Fan-Out (No Shared Files)
        Coord->>W1: Edit only src/moduleA/**
        Coord->>W2: Edit only src/moduleB/**
        W1-->>Coord: Done + verification output
        W2-->>Coord: Done + verification output
    end
    Coord->>Coord: Integrates root README.md Dependency Matrix & verifies
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    Coord["Coordinator Agent<br/>(Owns Human Gate & Shared Indexes)"]
    Coord -->|"Read-only fan-out"| PoolR["Research Subagents<br/>(Isolated Contexts)"]
    Coord -->|"Disjoint paths only"| PoolW["Partitioned Write Workers<br/>(Non-Overlapping Slices)"]
    Coord -->|"Specialist routing"| Spec["Domain Subagents<br/>(Browser / Rules / A11y)"]
    PoolR -->|"Compact findings"| Coord
    PoolW -->|"Verified diffs"| Coord
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class SubagentBrief {
        +string role
        +string mode
        +string[] ownedPaths
        +string completionContract
        +boolean requiresApprovedPlan
    }

    class OrchestrationCoordinator {
        +boolean ownsHumanApprovalGate = true
        +string[] reservedSharedFiles
        +dispatchReadOnlySlice(brief)
        +dispatchDisjointWrite(brief)
        +verifyNoPathOverlap(briefs) boolean
    }

    OrchestrationCoordinator "1" --> "0..*" SubagentBrief : dispatches
```
