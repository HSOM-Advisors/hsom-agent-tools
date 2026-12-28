# Python Coding & Docstring Standards

## 1. Native Docstring & Typing Standard (PEP 257 + Google-Style)
- **Strict Type Hints**: Annotate all function parameters and return types
  using modern Python 3.10+ syntax (`str | None`, `list[Item]`, `dict[str, int]`).
  Avoid bare `Any` or untyped dicts for domain objects — use `@dataclass(frozen=True)`
  or Pydantic models with field-level descriptions.
- **Google-Style Docstrings**: Document every module, class, dataclass field,
  and public/helper function explaining *why*, business invariants, `Args:`,
  `Returns:`, `Raises:`, and `Remarks:`/`See Also:` traceability links to the
  module's `README.md` and Mermaid diagram nodes.
- **Deprecation Policy**: Annotate with `Deprecated on YYYY-MM-DD. Safe to remove
  on or after YYYY-MM-DD.` in docstrings and emit `DeprecationWarning` if called.

## 2. Structural & Purity Conventions
- Follow PEP 8 formatting with a **120-character** line limit (override default 79/88
  to align with HSOM's universal horizontal limit).
- Keep functions **≤20 lines**, **≤3 positional arguments** (use keyword-only
  `*` args or a frozen options dataclass beyond 3), and **≤2 nested loops**.
- Prefer pure functions, comprehensions, and immutable return values over
  in-place list/dict mutations.
- Use explicit exceptions with actionable messages; never use bare `except:`
  or silent `except Exception: pass`.

## 3. Verification Commands
- Syntax/compile check: `python3 -m py_compile <file>`
- Lint/format (when installed): `ruff check` / `ruff format --check`
- Types (when installed): `mypy` or `pyright`
- Tests (when installed): `pytest`
