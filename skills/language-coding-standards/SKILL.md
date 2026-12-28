---
name: language-coding-standards
description: >-
  Dispatches language-specific coding idioms, native IDE docstring formats
  (TSDoc, JSDoc, PEP 257, SQL/CTE documentation), and runtime performance
  patterns on top of HSOM's universal clean-code rules. Use whenever writing,
  refactoring, or reviewing source code in TypeScript, JavaScript, Google Apps
  Script, Python, or SQL/Snowflake.
---

# Multi-Language Coding & IntelliSense Standards (Dispatcher)

Always enforce HSOM's universal structural invariants from `rules/AGENTS.md`
(≤20 lines/fn, ≤3 positional args, ≤120 chars/line, ≤2 nested loops, purity,
DRY, descriptive errors, fine-grained edits), then load **only** the matching
language reference file below:

| File Extensions / Stack | Load Reference | Native Docstring Standard |
| :--- | :--- | :--- |
| `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`, `.cjs`, `.gs` (Node, Workers, GAS) | [typescript-javascript-gas.md](./references/typescript-javascript-gas.md) | **TSDoc** / **JSDoc** |
| `.py`, `.pyi` (Python scripts, APIs, data pipelines) | [python.md](./references/python.md) | **PEP 257 + Google-style + type hints** |
| `.sql` (Snowflake, PostgreSQL, DuckDB, dbt) | [sql-snowflake-data.md](./references/sql-snowflake-data.md) | **Header block + grain & CTE comments** |

## Adding a New Language
For languages not yet listed (e.g., Go, Rust, Dart/Flutter, C#):
1. Apply the universal limits and that language's official idiomatic docstring
   format (**Dartdoc `///`**, **XML docs**, **GoDoc**, **Rustdoc `///`**).
2. Add a focused file under `references/<language>.md` and register it above
   (see [adding-language-and-domain-skills.md](../../docs/how-to/adding-language-and-domain-skills.md)).
