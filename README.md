# HSOM Agent Tools (`hsom-agent-tools`)

**HSOM Advisors' single, version-controlled Antigravity Plugin** providing universal engineering governance across every repository: clean-code invariants, native IDE docstrings, per-chat Git branching, the Grill-Me + `/plan` human approval gate, 3-tier bi-directional traceability with **ISO 5807 / BPMN** Business Process Flows, deterministic indexing, **`MPL-2.0`** open-source defaults, Tier 0–2 feature cost analysis, and multi-agent orchestration.

Licensed under the **[Mozilla Public License 2.0 (MPL-2.0)](./LICENSE)**.

## Quick Activation

Symlink this repository into Antigravity's global plugin directory so every project automatically inherits `rules/AGENTS.md` and progressive-disclosure skills:

```shell
ln -s ~/source/repos/hsom-agent-tools ~/.gemini/config/plugins/hsom-agent-tools
```

For per-repo pinning, see [Onboarding a Repository](./docs/tutorials/onboarding-a-repository.md).

## High-Level Business Process Flow

```mermaid
flowchart TD
    Start([Start: New Engineering Chat Session]) --> BranchCheck[Check Git Status & Current Branch]
    BranchCheck --> OnOldBranch{On Completed Prior<br/>Chat Branch?}
    OnOldBranch -- Yes --> ConfirmMerge[/Confirm Merge of Prior Branch to main/]
    ConfirmMerge --> CutBranch[Cut Dedicated Short-Lived Branch]
    OnOldBranch -- No --> CutBranch
    CutBranch --> GrillMe[/Grill-Me Discovery:<br/>1 Question + Recommendation/]
    GrillMe --> BlastRadius[[Audit Dependency Matrix &<br/>Coupled Sibling READMEs]]
    BlastRadius --> CostCheck[[Evaluate Tier 0-2 Cost &<br/>MPL-2.0 License Compatibility]]
    CostCheck --> PlanDoc[(implementation_plan.md)]
    PlanDoc --> HumanGate{Human Engineer<br/>Approves Plan?}
    HumanGate -- No --> GrillMe
    HumanGate -- Yes --> Baseline{Module Has<br/>4-Diagram README?}
    Baseline -- No --> CommitBase[Commit Baseline README First]
    Baseline -- Yes --> Implement[Implement Code + Docstrings + Docs]
    CommitBase --> Implement
    Implement --> IdxCheck{Deterministic Indexer<br/>Configured?}
    IdxCheck -- Yes --> RunIdx[[Run Configured Indexer Script]]
    IdxCheck -- No --> Verify[[Run Build, Lint & Constraint Checks]]
    RunIdx --> Verify
    Verify --> Commit([End: Verified Commit on Feature Branch])
```

## Central Capability & Data-Source Dependency Matrix

| Capability / Module | Category | Reads From | Writes To | Shared Modules / Contracts | Technical Spec |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `rules/AGENTS.md` | Always-On Rule | `plugin.json`, workspace context | Active Antigravity rule set | Routes to all 6 `skills/*` | [rules/README.md](./rules/README.md) |
| `hsom-advisory-context` | Skill | Workspace context, vendor & ecosystem specs | Advisory recommendations | Pairs w/ `feature-cost-economics` | [README.md](./skills/hsom-advisory-context/README.md) |
| `traceability-and-diagrams` | Skill | Root Dependency Matrix, sibling `README.md` | 4-diagram module `README.md`, Matrix, `/plan` | Pairs w/ `diataxis-documentation`, `multi-agent-orchestration` | [README.md](./skills/traceability-and-diagrams/README.md) |
| `diataxis-documentation` | Skill | Root `README.md`, `docs/*` | `docs/README.md`, quadrant guides | Pairs w/ `traceability-and-diagrams` | [README.md](./skills/diataxis-documentation/README.md) |
| `feature-cost-economics` | Skill | Dependencies, API pricing, `LICENSE` | `/plan` Tier 0–2 cost & license table | Pairs w/ `hsom-advisory-context` | [README.md](./skills/feature-cost-economics/README.md) |
| `language-coding-standards` | Skill (Dispatcher) | Active file extensions, `references/*.md` | Language-compliant code & docstrings | Inherits `rules/AGENTS.md` §2 | [README.md](./skills/language-coding-standards/README.md) |
| `multi-agent-orchestration` | Skill | Task scope, coupled sibling list | Partitioned subagent briefs | Pairs w/ `traceability-and-diagrams` | [README.md](./skills/multi-agent-orchestration/README.md) |
| `tests/validate_plugin.py` | Validation / CI | `plugin.json`, `rules/`, `skills/`, `docs/`, `README.md` | Stdout report & CI exit status | Triggered by `.github/workflows/validate.yml` | [tests/README.md](./tests/README.md) |

## Documentation (Diátaxis)

- **[docs/README.md](./docs/README.md)** — Full Diátaxis documentation index:
  - **Tutorial**: [Onboarding a Repository](./docs/tutorials/onboarding-a-repository.md)
  - **How-To**: [Adding Language & Domain Skills](./docs/how-to/adding-language-and-domain-skills.md) · [Preparing a Public Open-Source Repository](./docs/how-to/preparing-public-open-source-repo.md)
  - **Reference**: [Customization, Matrix & Diagram Contracts](./docs/reference/customization-and-matrix-contracts.md)
  - **Explanation**: [Progressive Disclosure, Licensing & Blast-Radius Architecture](./docs/explanation/progressive-disclosure-architecture.md)
- **Manifest**: [plugin.json](./plugin.json) | **License**: [MPL-2.0](./LICENSE) | **Icon**: [assets/logo.svg](./assets/logo.svg)
- **Governance**: [Contributing](./CONTRIBUTING.md) · [Code of Conduct](./CODE_OF_CONDUCT.md) · [Security Policy](./SECURITY.md) · [Changelog](./CHANGELOG.md)
