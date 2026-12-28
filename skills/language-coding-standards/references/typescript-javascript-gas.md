# TypeScript, JavaScript & Google Apps Script Standards

## 1. Native Docstring Standard (TSDoc / JSDoc)
- **TypeScript (`TSDoc` — `https://tsdoc.org/`)**: Document every exported
  `interface`, `type`, `enum`, **each individual property/field**, class,
  method, function, and module constant.
- **JavaScript / GAS (`JSDoc`)**: Define explicit `@typedef` or ES6 classes
  with strict JSDoc `@param {Type} name - why` and `@returns {Type} why`.
  Avoid passing untyped generic `Object` bags between functions.
- **Traceability Tags**: Use `@remarks` to link code symbols to the module's
  `README.md` and Mermaid diagram nodes, and `@see` / `{@link}` to cross-link
  related symbols.
- **No Trivial Comments**: Never restate the variable name or TypeScript type.
- **Deprecation Policy**: Mark obsolete APIs with:
  `@deprecated Deprecated on YYYY-MM-DD. Safe to remove on or after YYYY-MM-DD.`
  (minimum 6-month sunset window; log follow-ups as `// TODO(ROADMAP-<ID>): ...`).

## 2. TypeScript / Node.js / Workers Idioms
- Enable `strict` mode; keep I/O shapes explicit and schema-validated.
- Respect the repository's indentation convention (tabs vs 2 spaces).
- Rate-limit external APIs with a pacer/throttle and wrap transient network
  calls with shared exponential backoff retries — do not duplicate retry loops.
- Prefer pure transformations (`map`/`filter`/`reduce`) over nested loops.

## 3. Google Apps Script (GAS) Performance Invariants
- **Two-Phase Read/Write Separation**: Execute **all** sheet reads
  (`getValues`, `getFormulas`, `getDataValidations`) upfront in Phase 1, build
  2D matrices in memory, and perform **all** writes in Phase 2 with zero
  trailing reads (prevents synchronous buffer flushes and recalculations).
- **Raw Reads & V8 Formatting**: Prefer `getValues()` over `getDisplayValues()`
  on formula-heavy sheets; format dates/numbers in pure V8 JS rather than
  calling `Utilities.formatDate()` inside loops.
- **Batch Mutations**: Batch row insertions via a single `insertRowsBefore` and
  contiguous `setValues` matrix write. Use `Range.createTextFinder()` for
  indexed column lookups.
- **Dynamic Header Resolution**: Never hardcode 0-based column offsets for
  schema-managed datasheets; resolve column indices dynamically from headers.
- **Logging**: Reuse the project's existing logger — do not invent new ones.

## 4. Verification Commands
- TypeScript: run `tsc --noEmit` (or `npm run check`) and `npm run build`.
- JavaScript / GAS: run `node --check <file>` on each modified `.js` file and
  spot-check the 20-line function and 120-character line limits.
