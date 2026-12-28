# Diátaxis Documentation Skill (`diataxis-documentation`)

## 1. Purpose & Description
[SKILL.md](./SKILL.md) standardizes repository-wide `docs/` layouts on the **Diátaxis framework** (Tutorials, How-To Guides, Reference, Explanation) paired with token-aware modular README boundaries (root `README.md` ≤150 lines). It generalizes the Diátaxis discipline pioneered in `BZQ` so every HSOM repository stays navigable for both humans and AI agents.

## 2. General Architecture
- **Trigger Mode**: Progressive disclosure activated when organizing `docs/`, authoring guides, or trimming oversized root `README.md` files.
- **Boundary Contract**: Defers module-internal 4-diagram specifications to [traceability-and-diagrams](../traceability-and-diagrams/README.md).
- **Self-Hosting Proof**: This repository's own [docs/README.md](../../docs/README.md) implements all four quadrants.

## 3. Specific Technical Design
- **§1 Token-Aware Hierarchy**: Separates always-on rules, ≤150-line executive index, co-located module specs, and topical `docs/`.
- **§2 Quadrant Matrix**: Maps each audience intent (learning, task, lookup, understanding) to a strict directory path.
- **§3 Atomic Sync**: Requires updating `docs/README.md` in the same change as any new or moved guide using relative links.
- **§4 Verification Checklist**: Four-item audit gate run before committing doc refactors.

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start([Start: New Guide or Bloated README Identified]) --> Classify{What Is the Primary<br/>Reader Goal?}
    Classify -- "Learn step-by-step" --> Tut[Place in docs/tutorials/]
    Classify -- "Accomplish a task" --> HowTo[Place in docs/how-to/]
    Classify -- "Look up a contract/spec" --> Ref[Place in docs/reference/]
    Classify -- "Understand why/trade-offs" --> Exp[Place in docs/explanation/]
    Tut --> UpdateIdx[Update docs/README.md Index<br/>with Relative Link]
    HowTo --> UpdateIdx
    Ref --> UpdateIdx
    Exp --> UpdateIdx
    UpdateIdx --> CheckRoot{Root README.md<br/><= 150 Lines?}
    CheckRoot -- No --> Trim[Extract Verbose Sections into<br/>Matching Diátaxis Quadrant]
    Trim --> CheckRoot
    CheckRoot -- Yes --> End([End: Clean Modular Docs Verified])
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Engineer as Human Engineer
    participant Agent as Coordinator Agent
    participant Diataxis as diataxis-documentation
    participant Docs as docs/ & docs/README.md
    participant Root as Root README.md

    Engineer->>Agent: Requests new guide or README cleanup
    Agent->>Diataxis: Activates SKILL.md
    Diataxis-->>Agent: Returns quadrant rules & ≤150-line root target
    Agent->>Docs: Writes single-purpose file in matching quadrant
    Agent->>Docs: Adds relative link to docs/README.md
    Agent->>Root: Keeps only concise overview, Business Flow, Matrix & links
    Agent->>Engineer: Reports verified links & line count
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    Index["docs/README.md<br/>(Quadrant Index)"] --> T["docs/tutorials/<br/>(Learning)"]
    Index --> H["docs/how-to/<br/>(Tasks)"]
    Index --> R["docs/reference/<br/>(Specs)"]
    Index --> E["docs/explanation/<br/>(Rationale)"]
    Root["Root README.md<br/>(<= 150 lines)"] -->|"Links"| Index
    Skill["skills/diataxis-documentation/<br/>SKILL.md"] -.->|"Governs"| Index
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class DiataxisDocument {
        +string filePath
        +string quadrant
        +string targetAudience
        +boolean singleModeFocused
        +string[] relativeLinks
    }

    class DocsIndex {
        +string filePath = "docs/README.md"
        +DiataxisDocument[] tutorials
        +DiataxisDocument[] howToGuides
        +DiataxisDocument[] references
        +DiataxisDocument[] explanations
    }

    class RootReadmeIndex {
        +int targetMaxLines = 150
        +string businessOverview
        +string businessProcessFlow
        +string dependencyMatrix
    }

    DocsIndex "1" o-- "*" DiataxisDocument : indexes
    RootReadmeIndex "1" --> "1" DocsIndex : links to
```
