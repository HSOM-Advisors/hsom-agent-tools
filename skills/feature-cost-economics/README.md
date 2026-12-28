# Feature Cost Economics Skill (`feature-cost-economics`)

## 1. Purpose & Description
[SKILL.md](./SKILL.md) translates HSOM Advisors' Fairness North Star and open-source commitment into a concrete engineering gate. It classifies every planned feature into **Tier 0 / Tier 1 / Tier 2** marginal cost impact, recommends **Free-Core / BYOK** modular boundaries whenever paid APIs appear, and audits third-party dependencies against **`MPL-2.0`** (HSOM's default file-level copyleft license).

## 2. General Architecture
- **Trigger Mode**: Progressive disclosure invoked during `/plan` drafting and whenever adding third-party SDKs, cloud infrastructure, or metered APIs.
- **Pairing**: Collaborates with [hsom-advisory-context](../hsom-advisory-context/README.md) during strategic vendor evaluations.
- **Rule Hook**: Supplies the rubric backing [rules/AGENTS.md](../../rules/AGENTS.md) §1 and §4.

## 3. Specific Technical Design
- **§1 Tier 0 / 1 / 2 Rubric**: Distinguishes user-hosted zero-cost features from negligible shared ops and metered commercial boundaries.
- **§2 Free-Core / BYOK Pattern**: Adapter isolation + free Tier 0 fallback + BYOK env config + MPL-2.0 file-level separation.
- **§3 Dependency License Audit**: Flags GPL/AGPL/SSPL/BSL/proprietary packages during `/plan` before installation.
- **§4 Standard `/plan` Table**: Drop-in Markdown contract for `implementation_plan.md`.

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start([Start: Feature or Dependency Proposed]) --> Inspect[Inspect Hosting, Infra, API Calls<br/>& Package Licenses]
    Inspect --> LicCheck{Dependency License<br/>Compatible with MPL-2.0?}
    LicCheck -- No / Restrictive --> FlagLic[/Flag License Risk & Propose<br/>Alternative in /plan/]
    LicCheck -- Yes --> CostCheck{Incurs Per-User, Per-Call,<br/>or Paid API Cost?}
    FlagLic --> CostCheck
    CostCheck -- "No (User Quota / Local)" --> T0[Classify Tier 0:<br/>Free Open-Source Core]
    CostCheck -- "Negligible Shared Ops" --> T1[Classify Tier 1:<br/>Monitor Free-Tier Ceilings]
    CostCheck -- "Yes (Metered / Paid)" --> T2[Classify Tier 2:<br/>Isolate Behind Pluggable Adapter]
    T2 --> Fallback[Design Tier 0 Fallback &<br/>BYOK Env Configuration]
    T0 --> PlanTable[Embed Cost & License Table<br/>in implementation_plan.md]
    T1 --> PlanTable
    Fallback --> PlanTable
    PlanTable --> End([End: Sustainable Economics Reviewed])
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Engineer as Human Engineer
    participant Coord as Coordinator Agent
    participant Cost as feature-cost-economics
    participant Plan as implementation_plan.md

    Coord->>Cost: Activates SKILL.md while drafting /plan
    Cost-->>Coord: Returns Tier 0/1/2 rubric, BYOK patterns & license rules
    Coord->>Coord: Classifies marginal cost & checks dependency licenses
    Coord->>Plan: Writes Cost, Licensing & Marginal Footprint table
    Plan->>Engineer: Presents trade-offs & commercial boundaries for approval
    Engineer-->>Coord: Approves free-core / BYOK or paid-tier boundary
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    subgraph OpenCore["Free Open-Source Core (MPL-2.0)"]
        Domain["Core Business Logic"]
        Port["Provider Adapter Interface"]
        Fallback["Tier 0 Fallback<br/>(e.g., CSV / OFX Import)"]
    end

    subgraph Pluggable["Optional Pluggable Adapters"]
        BYOK["BYOK Self-Hosted Adapter<br/>(User API Key via env)"]
        Paid["Tier 2 Managed / Licensed Module<br/>(Separate File / Repo)"]
    end

    Domain --> Port
    Port --> Fallback
    Port --> BYOK
    Port -.->|"Optional commercial"| Paid
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class FeatureCostAssessment {
        +string tier
        +string hostingModel
        +string quotaLimits
        +string fallbackPath
        +boolean supportsBYOK
    }

    class DependencyAuditItem {
        +string packageName
        +string spdxLicense
        +boolean mplCompatible
        +string riskNotes
    }

    class ProviderAdapterBoundary {
        +string coreInterfaceName
        +string[] freeImplementations
        +string[] commercialImplementations
    }

    FeatureCostAssessment "1" o-- "*" DependencyAuditItem : audits
    FeatureCostAssessment "0..1" --> "1" ProviderAdapterBoundary : isolates Tier 2 via
```
