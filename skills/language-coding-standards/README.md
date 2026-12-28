# Language Coding Standards Skill (`language-coding-standards`)

## 1. Purpose & Description
[SKILL.md](./SKILL.md) acts as a progressive-disclosure **language dispatcher** so HSOM's always-on `rules/AGENTS.md` stays completely language-agnostic. It routes the agent to only the reference file matching the active source files, keeping token usage lean across polyglot repositories.

## 2. General Architecture
- **Pattern**: Lightweight router (`SKILL.md`) + focused reference files under `./references/`.
- **Supported References**:
  - [typescript-javascript-gas.md](./references/typescript-javascript-gas.md)
  - [python.md](./references/python.md)
  - [sql-snowflake-data.md](./references/sql-snowflake-data.md)
- **Extensibility**: New languages require one new markdown file in `./references/` and one table row in `SKILL.md`.

## 3. Specific Technical Design
- **Universal Base Contract**: Always inherits the 20-line, 3-arg, 120-char, 2-loop, purity, and error-handling limits from [rules/AGENTS.md](../../rules/AGENTS.md).
- **Native Docstring Enforcement**: Maps each language to its ecosystem's native IDE IntelliSense standard while preserving `@remarks`/`@see` traceability intent.
- **Runtime Optimizations**: Captures stack-specific traps (e.g., GAS two-phase read/write separation, Snowflake partition pruning and explicit column lists).

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start([Start: Source Code Task Approved in /plan]) --> Detect[Detect Active File Extensions<br/>and Runtime Stack]
    Detect --> HasRef{Language Reference<br/>Exists in references/?}
    HasRef -- Yes --> LoadRef[[Read Matching reference/<lang>.md]]
    HasRef -- No --> FallbackStd[Apply Universal Limits +<br/>Native Language Docstring Standard]
    LoadRef --> WriteCode[Write Modular Code + Non-Trivial<br/>Docstrings with Traceability Links]
    FallbackStd --> WriteCode
    WriteCode --> Check[[Run Language Syntax, Type, Lint<br/>& Clean-Code Checks]]
    Check --> Pass{All Checks Pass?}
    Pass -- No --> WriteCode
    Pass -- Yes --> End([End: Clean, Documented Code Ready])
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    participant Agent as Coordinator / Worker Agent
    participant Router as language-coding-standards/SKILL.md
    participant Ref as references/<language>.md
    participant Code as Workspace Source Files

    Agent->>Router: Inspects active file types (e.g., .ts, .py, .sql)
    Router-->>Agent: Returns path to single matching reference
    Agent->>Ref: Loads ONLY matching language guide
    Ref-->>Agent: Docstring format, runtime traps, verification cmds
    Agent->>Code: Implements edits adhering to universal + language rules
    Agent->>Code: Runs language-specific verification commands
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    Rules["rules/AGENTS.md (§2)<br/>(Universal Invariants)"] --> Dispatcher["SKILL.md<br/>(Language Dispatcher)"]
    Dispatcher --> TS["references/<br/>typescript-javascript-gas.md"]
    Dispatcher --> PY["references/<br/>python.md"]
    Dispatcher --> SQL["references/<br/>sql-snowflake-data.md"]
    Dispatcher -.-> Future["references/<future>.md<br/>(Go / Dart / C# / Rust)"]
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class LanguageDispatcher {
        +string skillName = "language-coding-standards"
        +routeByExtension(ext) LanguageReference
    }

    class LanguageReference {
        +string filePath
        +string[] extensions
        +string docstringStandard
        +string[] runtimeInvariants
        +string[] verificationCommands
    }

    LanguageDispatcher "1" o-- "3..*" LanguageReference : dispatches to
```
