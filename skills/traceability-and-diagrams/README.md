# Traceability & Diagrams Skill (`traceability-and-diagrams`)

## 1. Purpose & Description
[SKILL.md](./SKILL.md) operationalizes HSOM's 3-tier bi-directional traceability standard, the 4-diagram module documentation contract (including standard **ISO 5807 / BPMN Business Process Flow** shapes), the **Central Capability & Data-Source Dependency Matrix**, blast-radius auditing during `/plan`, and the **Deterministic Indexing Only** invariant.

## 2. General Architecture
- **Trigger Mode**: Progressive disclosure activated during `/plan` drafting, README creation/updates, blast-radius audits, or indexing checks.
- **Companion Skills**: Often invoked alongside [diataxis-documentation](../diataxis-documentation/README.md) for `docs/` layout and [multi-agent-orchestration](../multi-agent-orchestration/README.md) when 3+ coupled siblings require parallel inspection.
- **Data Contract**: Standardizes the 6-column Dependency Matrix schema referenced in [customization-and-matrix-contracts.md](../../docs/reference/customization-and-matrix-contracts.md).

## 3. Specific Technical Design
- **§1 3-Tier Chain**: Links Tier 1 code docstrings ↔ Tier 2 module `README.md` ↔ Tier 3 root `README.md`/`docs/`.
- **§2 Baseline-First Workflow**: Commits as-is module docs before feature edits.
- **§3 Standard 4-Diagram Contract**: Enforces ISO/BPMN Business Process Flow shapes (`([...])`, `[/.../]`, `[...]`, `[[...]]`, `{...}`, `[(...)]`) plus Sequence, Component, and Class diagrams.
- **§4 Dependency Matrix & Blast Radius**: Prevents cross-feature regressions without scanning unrelated feature specifications.
- **§5 Deterministic Indexing Protocol**: Prohibits hand-maintained prose symbol indexes; runs repo-configured indexer scripts during verification.

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start([Start: Feature or Doc Change Requested]) --> Matrix[(Central Dependency Matrix<br/>in Root README.md)]
    Matrix --> Identify[Identify Coupled Siblings Sharing<br/>Reads, Writes, or Shared Modules]
    Identify --> CountCheck{3 or More<br/>Coupled Siblings?}
    CountCheck -- Yes --> FanOut[[Delegate Read-Only Research<br/>Subagents in Parallel]]
    CountCheck -- No --> DirectRead[Read Coupled Sibling READMEs Directly]
    FanOut --> BlastTable[Document Blast Radius & Invariants<br/>in implementation_plan.md]
    DirectRead --> BlastTable
    BlastTable --> BaselineCheck{Target Module Has<br/>4-Diagram README?}
    BaselineCheck -- No --> CommitBase[Commit As-Is Baseline README First]
    BaselineCheck -- Yes --> SyncDocs[Update Code Docstrings, 4 Diagrams,<br/>and Dependency Matrix]
    CommitBase --> SyncDocs
    SyncDocs --> IndexOpt{Repo Configures<br/>Deterministic Indexer?}
    IndexOpt -- Yes --> RunIdx[[Run Configured Indexer Script]]
    IndexOpt -- No --> VerifyLinks[Verify Relative Links & Mermaid Syntax]
    RunIdx --> VerifyLinks
    VerifyLinks --> End([End: Unbroken 3-Tier Traceability Verified])
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    participant Coord as Coordinator Agent
    participant Skill as traceability-and-diagrams
    participant Matrix as Root README Matrix
    participant Sibling as Coupled Sibling READMEs
    participant Indexer as Repo Deterministic Indexer

    Coord->>Skill: Activates during /plan or doc update
    Coord->>Matrix: Reads Dependency Matrix (~50 lines)
    Matrix-->>Coord: Lists coupled capabilities & shared modules
    Coord->>Sibling: Reads ONLY coupled sibling READMEs
    Sibling-->>Coord: Returns invariants & data contracts
    Coord->>Coord: Populates Blast-Radius & Traceability tables in plan
    opt Configured in repo docs/package.json
        Coord->>Indexer: Executes deterministic indexing script
        Indexer-->>Coord: Regenerates machine-readable index
    end
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    T1["Tier 1: Source Files<br/>(Native Docstrings + @remarks/@see)"] <-->|"Bi-directional links"| T2["Tier 2: Module README.md<br/>(4 Mermaid Diagrams)"]
    T2 <-->|"Indexed by"| Matrix["Central Dependency Matrix<br/>(Root README.md)"]
    Matrix <-->|"Categorized in"| T3["Tier 3: Business Flow &<br/>Diátaxis docs/"]
    Matrix -->|"Feeds"| Blast["/plan Blast-Radius Audit"]
    OptIdx["Optional Repo Indexer Script"] -.->|"Deterministic AST map"| T1
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class DependencyMatrixRow {
        +string capabilityName
        +string category
        +string[] readsFrom
        +string[] writesTo
        +string[] sharedModules
        +string technicalSpecPath
    }

    class ModuleReadmeContract {
        +string purpose
        +string architecture
        +string technicalDesign
        +string businessProcessFlowMermaid
        +string sequenceDiagramMermaid
        +string componentDiagramMermaid
        +string classDiagramMermaid
    }

    class IndexingPolicy {
        +boolean allowProseSymbolIndex = false
        +string optionalScriptCommand
        +boolean runDuringVerification = true
    }

    DependencyMatrixRow "1" --> "1" ModuleReadmeContract : links to
    ModuleReadmeContract ..> IndexingPolicy : respects
```
