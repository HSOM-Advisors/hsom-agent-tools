# Behavioral Golden Eval Harness (`tests/evals/`)

## 1. Purpose & Description
The `tests/evals/` module implements HSOM Agent Tools' **lightweight, BYOK behavioral evaluation suite**. While [validate_plugin.py](../validate_plugin.py) guarantees structural integrity at **\$0 on every pull request** (Tier 0), this harness verifies that an actual LLM agent governed by `hsom-agent-tools` activates the right skills and follows runtime guardrails—using **deterministic Python graders (\$0 grading cost)** rather than expensive LLM-as-a-judge calls.

## 2. General Architecture
- **Holistic Scenario Budget**: `scenarios.json` tracks **9 holistic scenarios** — 1 per skill (`skills/*`, enforced 1:1 by Tier 0 Check #9) plus 3 end-to-end `rules/AGENTS.md` guardrails.
- **Zero-Cost Grading**: `graders.py` evaluates agent outputs purely with stdlib regex, structural section checks, Mermaid shape checks, and AST clean-code audits reused from `tests/validate_plugin.py`.
- **Safe Default Mode**: `run_evals.py` defaults to `--dry-run`, validating scenario schemas and running **pass + fail self-tests** for every grader with zero model credits.
- **Credit-Aware Live Mode (BYOK)**: Passing `--runner agy` invokes headless `agy -p` inside an isolated temporary directory and writes timestamped results to `tests/evals/results/` (git-ignored).

## 3. Specific Technical Design

### 3.1 Contributor Testing Decision Matrix (Tier 0 vs. Golden Prompts)

| What Changed? | Update Tier 0 (`validate_plugin.py`)? | Update Golden Evals (`tests/evals/`)? | Why |
| :--- | :--- | :--- | :--- |
| Manifest schema, link, byte cap, diagram count, hygiene, or packaging rule | **Yes** | **No** | Verifiable deterministically from repo files alone (\$0). |
| New skill added (`skills/<name>/`) | **Yes** (automated 1:1 check) | **Yes — 1 new scenario** | Proves activation and output contract for the new skill. |
| New constraint inside an existing workflow (e.g., `/plan` section) | Only if structurally checkable in docs | **Update existing scenario's assertions** (do **not** add a new prompt) | Keeps LLM calls constant while expanding \$0 Python grading. |
| New standalone runtime guardrail (e.g., refusing edits on `main`) | **No** | **Yes — 1 guardrail scenario** | Distinct user intent not covered by existing prompts. |
| Production agent regression ("prompt drift" bug fix) | **No** | **Add 1 regression assertion** (or 1 minimal scenario if uncovered) | Locks in fix against future regressions. |
| Prose clarity, typos, Diátaxis guides, or CI/build refactoring | Existing CI covers it | **No** | No change to runtime agent behavior. |

### 3.2 Credit-Tuning Playbook
1. **Never spend credits on every PR**: `.github/workflows/validate.yml` runs `--dry-run` only (\$0).
2. **Scope live runs narrowly**: Use `--scenario <id>` or `--capability <name>` when iterating on a single skill.
3. **Default to low effort**: Pass `--effort low` for routine regression checks; reserve `--effort high` or flagship reasoning models for final pre-release sign-off.
4. **Pack assertions holistically**: Test 4–6 related requirements inside one `/plan` scenario instead of issuing 6 separate LLM calls.
5. **Keep live CI strictly manual BYOK**: `.github/workflows/evals.yml` uses `workflow_dispatch` only so forks never fail or consume maintainer credits.

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start(["Start: Eval Run Invoked"]) --> Load[["Load & Validate scenarios.json"]]
    Load --> ModeGate{"--runner agy<br/>Specified?"}
    ModeGate -- "No (--dry-run)" --> SelfTest[["Run Synthetic Pass & Fail<br/>Grader Self-Tests ($0)"]]
    SelfTest --> DryDone{"All Self-Tests Pass?"}
    DryDone -- "Yes" --> Exit0(["End: Exit 0 (Safe Tier 0)"])
    DryDone -- "No" --> Exit1(["End: Exit 1 — Fix Grader"])
    ModeGate -- "Yes (BYOK Live)" --> Filter["Filter by --scenario / --capability"]
    Filter --> Exec[["Run agy -p in Isolated Temp Dir<br/>(--effort low default)"]]
    Exec --> Grade[["Grade Output via Deterministic<br/>Python Graders ($0)"]]
    Grade --> Store[("tests/evals/results/*.json")]
    Store --> PassGate{"All Scenarios Pass?"}
    PassGate -- "Yes" --> Exit0
    PassGate -- "No" --> Exit1
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Maintainer / CI
    participant Runner as tests/evals/run_evals.py
    participant Scen as scenarios.json
    participant Graders as tests/evals/graders.py
    participant AgyCLI as agy -p (Optional Live)
    participant AST as validate_plugin.audit_python_source

    Dev->>Runner: python3 tests/evals/run_evals.py [--runner agy]
    Runner->>Scen: Load 9 holistic EvalScenario definitions
    Runner->>Graders: Verify every grader kind is in GRADER_REGISTRY
    alt --dry-run (Default, $0)
        Runner->>Graders: run_self_tests() (pass + fail fixtures)
        Graders-->>Runner: list[GraderOutcome]
    else --runner agy (BYOK Live)
        loop Each selected scenario
            Runner->>AgyCLI: Invoke headless prompt in temp dir
            AgyCLI-->>Runner: JSON response text
            Runner->>Graders: evaluate_scenario(scenario, text)
            opt Grader = python_ast_clean_code
                Graders->>AST: Audit extracted Python blocks
                AST-->>Graders: Violation list
            end
            Graders-->>Runner: ScenarioResult
        end
        Runner->>Runner: Persist timestamped JSON report
    end
    Runner-->>Dev: Print [PASS]/[FAIL] report & exit code
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    WF_Val[".github/workflows/<br/>validate.yml"] -->|"--dry-run ($0)"| Runner["tests/evals/run_evals.py"]
    WF_Eval[".github/workflows/<br/>evals.yml (manual)"] -->|"Optional BYOK"| Runner
    Runner -->|"Loads"| Scen["tests/evals/scenarios.json"]
    Runner -->|"Grades via"| Graders["tests/evals/graders.py"]
    Graders -->|"Lazy import"| ValAST["tests/validate_plugin.py<br/>(audit_python_source)"]
    Runner -.->|"Live mode only"| Agy["agy CLI (BYOK)"]
    Runner -->|"Writes live report"| Results[("tests/evals/results/<br/>(git-ignored)")]
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class GraderSpec {
        +str kind
        +dict~str, object~ params
    }

    class EvalScenario {
        +str scenario_id
        +str target_capability
        +str category
        +str credit_budget
        +str fixture_note
        +str prompt
        +tuple~GraderSpec~ graders
    }

    class GraderOutcome {
        +str kind
        +bool passed
        +str detail
    }

    class ScenarioResult {
        +str scenario_id
        +bool passed
        +tuple~GraderOutcome~ outcomes
    }

    class GraderFixture {
        +str kind
        +dict~str, object~ params
        +str pass_text
        +str fail_text
    }

    EvalScenario "1" *-- "1..*" GraderSpec : declares
    ScenarioResult "1" *-- "1..*" GraderOutcome : records
    GraderFixture ..> GraderOutcome : self-tests
```
