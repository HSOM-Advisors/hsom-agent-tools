# HSOM Advisory Context Skill (`hsom-advisory-context`)

## 1. Purpose & Description
[SKILL.md](./SKILL.md) distills HSOM Advisors' firm identity, Fairness North Star, principal ecosystem background, and the Holistic Ecosystem Analysis mandate (originating from `~/source/repos/HSOM_General/GEMINI.md`) into an on-demand progressive-disclosure skill. It keeps firm-specific consulting context out of every repository's always-on rules while activating automatically during vendor evaluations, architecture reviews, and client strategy discussions.

## 2. General Architecture
- **Trigger Mode**: Progressive disclosure via YAML frontmatter (`name` + `description`).
- **Source Provenance**: Distilled read-only from `HSOM_General/GEMINI.md` without modifying that directory.
- **Sibling Coupling**: Pairs with [feature-cost-economics](../feature-cost-economics/README.md) whenever ecosystem analysis touches licensing or recurring SaaS/API costs.

## 3. Specific Technical Design
- **§1 Firm Overview**: Captures practice structure, services, and boutique fashion vertical focus.
- **§2 Core Values**: Fairness North Star, open-source bias, value-creation scoping, conversational Grill-Me tone.
- **§3 Ecosystem Experience Profile**: Calibrates explanation depth across Microsoft/Snowflake (deep), GWS/GCP (active), AWS/SMB (tactical), and enterprise suites (comparative intel).
- **§4 Holistic Ecosystem Mandate**: Requires full-stack trade-off evaluation (compounding synergies, lock-in, portability).
- **§5 Validation Checklist**: Three-point audit applied before issuing advisory recommendations.

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start([Start: Ecosystem or Strategy Question]) --> LoadSkill[[Activate hsom-advisory-context]]
    LoadSkill --> CheckExp[Calibrate Depth Against Principal<br/>Ecosystem Experience Profile]
    CheckExp --> FullStack[Evaluate Full Ecosystem Breadth:<br/>Productivity, Infra, Data, ALM, Licensing]
    FullStack --> PaidCheck{Introduces Recurring<br/>SaaS / API Lock-In?}
    PaidCheck -- Yes --> CostSkill[[Pair with feature-cost-economics<br/>Analyze Tier 0-2 & BYOK]]
    PaidCheck -- No --> CheckFairness{Passes Fairness &<br/>Portability Audit?}
    CostSkill --> CheckFairness
    CheckFairness -- No --> Revise[Surface Lock-In Risks &<br/>Open-Source Alternatives]
    Revise --> Output[/Deliver Balanced Recommendation/]
    CheckFairness -- Yes --> Output
    Output --> End([End: Principal Informed for Decision])
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Principal as Ashley (HSOM Principal)
    participant Agent as Coordinator Agent
    participant Advisory as hsom-advisory-context
    participant Cost as feature-cost-economics

    Principal->>Agent: Asks to evaluate platform/ecosystem or design client solution
    Agent->>Advisory: Loads SKILL.md via progressive disclosure
    Advisory-->>Agent: Returns Fairness rubric, experience profile, holistic mandate
    Agent->>Cost: Optional handoff if metered APIs or licensing apply
    Cost-->>Agent: Returns Tier 0/1/2 & MPL-2.0 compatibility notes
    Agent->>Principal: Presents balanced full-ecosystem comparison
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    Source["HSOM_General/GEMINI.md<br/>(Read-Only Origin)"] -.->|"Distilled into"| Skill["skills/hsom-advisory-context/<br/>SKILL.md"]
    Rules["rules/AGENTS.md (§1)"] -->|"Routes advisory"| Skill
    Skill -->|"Calibrates"| Depth["Explanation Depth Profile"]
    Skill -->|"Enforces"| Holistic["Holistic Ecosystem Checklist"]
    Skill <-->|"Pairs on cost/licensing"| CostSkill["skills/feature-cost-economics/"]
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class AdvisoryProfile {
        +string firmName = "HSOM Advisors"
        +string principal = "Ashley Garner"
        +string northStar = "Fairness"
        +string[] targetVerticals
    }

    class EcosystemTier {
        +string ecosystemName
        +string familiarityLevel
        +string[] coreTools
    }

    class EcosystemEvaluation {
        +string[] compoundingBenefits
        +string[] lockInCosts
        +string[] licensingSynergies
        +string[] openSourceAlternatives
        +boolean passesFairnessAudit()
    }

    AdvisoryProfile "1" *-- "4" EcosystemTier : tracks familiarity
    AdvisoryProfile "1" --> "0..*" EcosystemEvaluation : guides
```
