# Plugin Validation Suite (`tests/validate_plugin.py`)

## 1. Purpose & Description
[validate_plugin.py](./validate_plugin.py) is a **Tier 0, zero-dependency** Python 3 standard-library validation suite enforcing structural integrity, documentation standards, symlink correctness, **public-repository hygiene**, and **Python clean-code & docstring parity** across `hsom-agent-tools`. It runs identically on developer workstations and inside GitHub Actions (`.github/workflows/validate.yml`).

## 2. General Architecture
- **Runtime**: Python 3.10+ standard library only (`ast`, `dataclasses`, `json`, `pathlib`, `re`, `sys`). Zero third-party packages.
- **Design Pattern**: Pure validator functions accepting an immutable `ValidationConfig` and returning immutable `CheckResult` objects aggregated into a `ValidationReport`.
- **Self-Safety**: The Public-Hygiene Gate constructs sensitive matching tokens programmatically via tuple concatenation so the validator never triggers false positives against its own source code.
- **Clean-Code & Docstring Parity**: Self-enforces HSOM limits (`<= 20` **executable** lines/function excluding docstrings, `<= 3` positional args, `<= 120` chars/line, `<= 2` nested loops, PEP 257 docstrings on every constant, class field, public function, and `_private` helper).

## 3. Specific Technical Design

| # | Check Function | Contract Enforced |
| :--- | :--- | :--- |
| 1 | `validate_manifest` | `plugin.json` is valid JSON, contains documented keys only, non-empty `name`, and `logo` asset exists. |
| 2 | `validate_rules_file` | `rules/AGENTS.md` exists, `< 24,000` bytes, and omits YAML frontmatter. |
| 3 | `validate_root_readme` | Root `README.md` stays at `<= 150` lines. |
| 4 | `validate_skills` | Every directory under `skills/` has `SKILL.md` with matching YAML `name`, non-empty `description`, and co-located `README.md`. |
| 5 | `validate_technical_readmes` | `rules/README.md`, every `skills/*/README.md`, and `tests/README.md` contain `>= 4` Mermaid blocks covering `flowchart`, `sequenceDiagram`, and `classDiagram`. |
| 6 | `validate_relative_links` | Every non-code-span relative Markdown link resolves on disk. |
| 7 | `validate_symlinks` | Root `GEMINI.md` and `AGENTS.md` are symlinks resolving to `rules/AGENTS.md`. |
| 8 | `validate_public_hygiene` | Non-binary committed text files contain zero forbidden private emails, local home paths, internal project IDs, legacy private dirs, or client vertical terms. |
| 9 | `validate_python_standards` | Every `.py` file obeys line length `<= 120`, module/constant/class `Attributes:` docstrings, return annotations, `<= 20` executable lines (excluding docstrings), `<= 3` positional args, `<= 2` nested loops, and full `Args:`/`Returns:`/`Raises:` docstrings on all functions (public and `_` helpers). |

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start([Start: Local Check or Pull Request Triggered]) --> Compile[[Compile Check:<br/>python3 -m py_compile]]
    Compile --> BuildCfg[Build ValidationConfig &<br/>HygieneRule Tuple]
    BuildCfg --> Run9[[Execute 9 Pure Validator Functions<br/>incl. stdlib AST Audit]]
    Run9 --> Aggregate[(ValidationReport)]
    Aggregate --> PassGate{All 9 Checks Passed?}
    PassGate -- Yes --> Exit0([End: Exit 0 — Ready for Review])
    PassGate -- No --> PrintErr[/Print Actionable Failures/]
    PrintErr --> Exit1([End: Exit 1 — Block Merge])
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer / CI Runner
    participant Main as main()
    participant Runner as run_all_checks()
    participant Checks as 9 Validator Functions
    participant AST as stdlib ast.parse()
    participant FS as Repository Filesystem

    Dev->>Main: Execute python3 tests/validate_plugin.py
    Main->>Runner: Pass ValidationConfig(repo_root, thresholds, hygiene_rules)
    loop For each validator (1..9)
        Runner->>Checks: Invoke validator(config)
        Checks->>FS: Read target manifests, rules, READMEs, or *.py files
        FS-->>Checks: Return bytes / UTF-8 text
        opt Check #9: validate_python_standards
            Checks->>AST: Parse module AST & audit clean-code + docstring parity
            AST-->>Checks: Return violations list
        end
        Checks-->>Runner: Return immutable CheckResult
    end
    Runner-->>Main: Return ValidationReport
    Main-->>Dev: Print [PASS]/[FAIL] lines & exit code 0 or 1
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    Workflow[".github/workflows/<br/>validate.yml"] -->|"Runs"| Script["tests/validate_plugin.py"]
    Local["Developer CLI"] -->|"Runs"| Script
    Script -->|"Reads"| Manifest["plugin.json & assets/"]
    Script -->|"Reads"| Rules["rules/AGENTS.md &<br/>GEMINI.md / AGENTS.md symlinks"]
    Script -->|"Reads"| Skills["skills/* & technical READMEs"]
    Script -->|"Reads"| Docs["README.md & docs/**/*.md"]
    Script -->|"Scans"| Hygiene["Public-Hygiene Regex Rules"]
    Script -->|"AST-audits"| PyFiles["Repository *.py Files"]
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class HygieneRule {
        +str label
        +str pattern
    }

    class ValidationConfig {
        +Path repo_root
        +int max_rules_bytes = 24000
        +int max_readme_lines = 150
        +int min_diagrams = 4
        +int max_line_length = 120
        +int max_fn_lines = 20
        +int max_pos_args = 3
        +int max_loop_depth = 2
        +tuple~HygieneRule~ hygiene_rules
    }

    class CheckResult {
        +str name
        +bool passed
        +str detail
        +tuple~str~ errors
    }

    class ValidationReport {
        +tuple~CheckResult~ results
        +is_valid() bool
    }

    ValidationConfig "1" *-- "1..*" HygieneRule : configures
    ValidationReport "1" *-- "9" CheckResult : aggregates
```
