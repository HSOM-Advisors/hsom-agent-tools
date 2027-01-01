# Python Coding & Docstring Standards

## 1. Native Docstring & Typing Standard (PEP 257 + Google-Style)
Match the exact IDE IntelliSense depth expected of **TSDoc / JSDoc** in JS/TS:
- **Strict Type Hints**: Annotate all function parameters and return types
  using modern Python 3.10+ syntax (`str | None`, `list[Item]`, `dict[str, int]`,
  `-> None`). Avoid bare `Any` or untyped dicts for domain objects — use
  `@dataclass(frozen=True)` or Pydantic models.
- **No Complex Positional Tuples**: Use `tuple[Item, ...]` freely for
  homogeneous immutable sequences. Limit fixed-length heterogeneous tuples
  (`tuple[A, B]`) to at most **2 elements** with distinct, self-evident types;
  never use fixed-length tuples with `>= 3` elements, nested fixed-length tuples
  (`tuple[tuple[...], ...]`), or positional `tuple[...]` context bundles to work
  around the 3-positional-argument cap. Replace 3+ fields, same-type pairs, and
  parameter bundles with `@dataclass(frozen=True)` (documenting every field
  under `Attributes:`), or `typing.NamedTuple` only when tuple unpacking or
  indexing is strictly required.
- **Every Function & Method (Public and `_private` Helpers)**: Include a
  Google-style PEP 257 docstring with:
  - A concise summary explaining *why* (never merely restating the name).
  - `Args:` documenting every parameter (excluding `self`/`cls`). Do not repeat
    the Python type hint (IDEs read it from the signature); explain purpose,
    constraints, and edge cases.
  - `Returns:` whenever the return annotation is not `None`.
  - `Raises:` whenever the function raises an exception explicitly.
  - `Remarks:` and `See Also:` on core classes and functions linking directly
    to the module's `README.md` and Mermaid diagram nodes.
- **Module-Level Constants**: Place a PEP 257 string-literal docstring
  immediately beneath every top-level `UPPER_CASE` constant so VS Code / Pylance
  surfaces it on hover (parity with JSDoc `@constant`).
- **Classes & Dataclasses**: Document every class and every annotated field
  under `Attributes:`.
- **Deprecation Policy**: Annotate with `Deprecated on YYYY-MM-DD. Safe to remove
  on or after YYYY-MM-DD.` in docstrings and emit `DeprecationWarning` if called.

## 2. Structural & Purity Conventions
- Follow PEP 8 formatting with a **120-character** line limit (override default
  79/88 to align with HSOM's universal horizontal limit).
- Keep functions **<= 20 executable lines** (excluding the PEP 257 docstring,
  comments, and blank lines — matching how JSDoc/TSDoc sits above functions in
  JS/TS), **<= 3 positional arguments** (use keyword-only `*` args or a frozen
  options dataclass beyond 3), and **<= 2 nested loops/comprehensions**.
- Prefer pure functions, comprehensions, and immutable return values over
  in-place list/dict mutations.
- Use explicit exceptions with actionable messages; never use bare `except:`
  or silent `except Exception: pass`.

## 3. Verification Commands
- Syntax/compile check: `python3 -m py_compile <file>`
- Docstring & lint check (when installed):
  `ruff check --select D100,D101,D102,D103,D417` / `ruff format --check`
- Types (when installed): `mypy` or `pyright`
- Tests (when installed): `pytest`
- Repository AST validation (when present): `python3 tests/validate_plugin.py`
