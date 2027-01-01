# HSOM Advisory Context Skill (`hsom-advisory-context`)

## 1. Purpose & Description
[SKILL.md](./SKILL.md) encodes HSOM Advisors' public-safe firm identity, Fairness North Star, open-source value posture, and Holistic Ecosystem Analysis mandate into an on-demand progressive-disclosure skill. It keeps advisory rubrics out of every repository's always-on rules while activating automatically during vendor evaluations, architecture reviews, and strategic discussions.

Confidential firm details, client verticals, internal project identifiers, and individual familiarity profiles belong in a separate **private** companion plugin rather than this public `MPL-2.0` repository.

## 2. General Architecture
- **Trigger Mode**: Progressive disclosure via YAML frontmatter (`name` + `description`).
- **Privacy Boundary**: Public-safe rubric only; zero confidential client data, personal emails, or local machine paths.
- **Sibling Coupling**: Pairs with [feature-cost-economics](../feature-cost-economics/README.md) whenever ecosystem analysis touches licensing or recurring SaaS/API costs.
- **Optional Private Extension**: Organizations may install a private companion plugin alongside `hsom-agent-tools` to supply internal context and audience depth calibration.

## 3. Specific Technical Design
- **§1 Firm Overview**: Public firm identity, contact inbox (`info@hsomadvisors.com`), and core service scope.
- **§2 Core Values**: Fairness North Star, open-source bias (`MPL-2.0`), value-creation scoping, conversational Grill-Me tone.
- **§3 Ecosystem Evaluation Dimensions**: Vendor-neutral lens spanning productivity, infrastructure, data/ERP/accounting, and DevOps/ALM, with clean layering for optional private companion plugins.
- **§4 Holistic Ecosystem Mandate**: Requires full-stack trade-off evaluation (compounding synergies, lock-in, portability).
- **§5 Validation Checklist**: Three-point audit applied before issuing advisory recommendations.

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start([Start: Ecosystem or Strategy Question]) --> LoadSkill[[Activate hsom-advisory-context]]
    LoadSkill --> PrivCheck{Private Companion<br/>Context Installed?}
    PrivCheck -- Yes --> LayerPriv[[Load Internal Depth &<br/>Operational Context]]
    PrivCheck -- No --> FullStack[Evaluate Full Ecosystem Breadth:<br/>Productivity, Infra, Data, ALM, Licensing]
    LayerPriv --> FullStack
    FullStack --> PaidCheck{Introduces Recurring<br/>SaaS / API Lock-In?}
    PaidCheck -- Yes --> CostSkill[[Pair with feature-cost-economics<br/>Analyze Tier 0-2 & BYOK]]
    PaidCheck -- No --> CheckFairness{Passes Fairness &<br/>Portability Audit?}
    CostSkill --> CheckFairness
    CheckFairness -- No --> Revise[Surface Lock-In Risks &<br/>Open-Source Alternatives]
    Revise --> Output[/Deliver Balanced Recommendation/]
    CheckFairness -- Yes --> Output
    Output --> End([End: Decision-Maker Informed])
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User as Engineer / Advisor
    participant Agent as Coordinator Agent
    participant Advisory as hsom-advisory-context
    participant Private as Optional Private Companion Skill
    participant Cost as feature-cost-economics

    User->>Agent: Asks to evaluate platform/ecosystem or strategy option
    Agent->>Advisory: Loads SKILL.md via progressive disclosure
    Advisory-->>Agent: Returns Fairness rubric & holistic dimensions
    opt Private companion plugin installed
        Agent->>Private: Loads internal audience & operational context
        Private-->>Agent: Returns calibrated private context
    end
    Agent->>Cost: Optional handoff if metered APIs or licensing apply
    Cost-->>Agent: Returns Tier 0/1/2 & MPL-2.0 compatibility notes
    Agent->>User: Presents balanced full-ecosystem comparison
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    Rules["rules/AGENTS.md (§1)"] -->|"Routes advisory"| Skill["skills/hsom-advisory-context/<br/>SKILL.md (Public, MPL-2.0)"]
    Skill -->|"Structures"| Dimensions["Ecosystem Evaluation Dimensions"]
    Skill -->|"Enforces"| Holistic["Holistic Ecosystem Checklist"]
    Skill <-->|"Pairs on cost/licensing"| CostSkill["skills/feature-cost-economics/"]
    PrivatePlugin["Optional Private<br/>Companion Plugin"] -.->|"Layers internal context"| Skill
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class AdvisoryProfile {
        +string firmName = "HSOM Advisors"
        +string publicContact = "info@hsomadvisors.com"
        +string northStar = "Fairness"
        +string defaultLicense = "MPL-2.0"
    }

    class EcosystemDimension {
        +string domainName
        +string[] evaluationCriteria
    }

    class EcosystemEvaluation {
        +string[] compoundingBenefits
        +string[] lockInCosts
        +string[] licensingSynergies
        +string[] openSourceAlternatives
        +boolean passesFairnessAudit()
    }

    AdvisoryProfile "1" *-- "4" EcosystemDimension : evaluates across
    AdvisoryProfile "1" --> "0..*" EcosystemEvaluation : guides
```
