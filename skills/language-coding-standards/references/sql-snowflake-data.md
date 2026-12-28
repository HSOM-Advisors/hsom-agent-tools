# SQL & Snowflake Data Engineering Standards

## 1. Native Documentation Header & Grain Contract
Every `.sql` model, view, stored procedure, or migration file must begin with a
structured header comment specifying:
- **Purpose & Business Owner**: What decision or process depends on this output.
- **Grain**: Exact uniqueness key (e.g., `One row per order_line_id + fiscal_month`).
- **Source Lineage**: Upstream tables/schemas read (`Reads From`).
- **Traceability Link**: Relative path to the module `README.md` and diagram node.
- **Column Comments**: Document non-obvious business formulas, units, timezones,
  and null semantics (use `COMMENT ON TABLE/COLUMN` in Snowflake DDL where supported).

## 2. Structural & Readability Conventions
- **CTE Modularity**: Break complex queries into named, single-purpose Common
  Table Expressions (CTEs), aiming for **≤20 logical lines per CTE**. Avoid
  deeply nested subqueries (>2 levels).
- **Explicit Column Lists**: Never use `SELECT *` in production models, views,
  or inserts — enumerate columns explicitly to prevent silent schema drift.
- **120-Character Line Limit**: Align predicates, joins, and projections cleanly.
- **Idempotency**: Write DDL/DML migrations to be safe on re-run (`CREATE OR
  REPLACE`, `IF NOT EXISTS`, deterministic `MERGE` keys).

## 3. Cost & Performance Awareness (Snowflake / Cloud Warehouses)
- Filter on clustering/partition keys early inside base CTEs to prune micro-partitions.
- Avoid unnecessary `DISTINCT` masking fan-out joins; verify join cardinality.
- Document expected warehouse sizing / incremental strategy if the query falls
  into **Tier 1/2** compute cost (pair with `feature-cost-economics`).

## 4. Verification
- Validate SQL syntax with the repo's dialect parser/linter (e.g., `sqlfluff` or
  `dbt compile` / `dry_run`) and verify output grain with uniqueness assertions.
