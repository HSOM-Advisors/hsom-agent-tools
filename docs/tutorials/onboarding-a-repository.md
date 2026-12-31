# Tutorial: Onboarding a Repository to HSOM Agent Tools

This step-by-step tutorial brings any new or existing HSOM repository under `hsom-agent-tools` governance while keeping its local configuration concise and token-efficient.

## Prerequisites
- Google Antigravity CLI (`agy`) or Antigravity App installed.
- `hsom-agent-tools` installed via `agy plugin install https://github.com/HSOM-Advisors/hsom-agent-tools` (or pinned per repository via `.agents/plugins.json`).

## Step 1: Verify Plugin Installation
Confirm `hsom-agent-tools` is installed and enabled:

```shell
agy plugin list
```

If it is not yet installed, install it directly from GitHub:

```shell
agy plugin install https://github.com/HSOM-Advisors/hsom-agent-tools
```

If you prefer explicit per-repository pinning alongside a shared workspace checkout, create `.agents/plugins.json` inside the target repository:

```json
{
  "entries": [
    { "path": "tools/agent-plugins" }
  ],
  "include_only": ["hsom-agent-tools"]
}
```

## Step 2: Check or Add `LICENSE`
If the target repository is an HSOM project with no proprietary client license override, add the official **Mozilla Public License 2.0 (MPL-2.0)** text as `LICENSE` in the repository root.

## Step 3: Trim the Repo's Local `GEMINI.md` to Domain-Only Context
Because `hsom-agent-tools` supplies all universal rules automatically (`rules/AGENTS.md`), remove duplicated clean-code, branching, Grill-Me, and diagram boilerplate from the target repo's `GEMINI.md`. Keep **only**:
- Domain purpose and target platform/SDK rules (e.g., Notion Worker SDK, Google Apps Script `clasp`, or Snowflake).
- Environment variable names (never secret values) and local build/test commands.
- Optional **Deterministic Indexing** command (see Step 5).

## Step 4: Create the Root `README.md` Index & Central Dependency Matrix
Keep the root `README.md` at **≤150 lines** with:
1. One-paragraph business purpose and license notice.
2. High-level **Business Process Flow** (`flowchart TD` using ISO 5807 / BPMN shapes).
3. The 6-column **Central Capability & Data-Source Dependency Matrix** linking each module/capability to its co-located `README.md`.
4. Link to `docs/README.md` (Diátaxis index).

## Step 5: (Optional) Opt Into Deterministic Indexing
If the repository benefits from a machine-readable symbol index (for example, a large monorepo or non-LSP language), configure a deterministic script in `package.json` or `Makefile` (e.g., `npm run docs:index`) and document that command in the repo's local `GEMINI.md`. Agents will execute that script during verification rather than hand-editing prose symbol maps.

## Step 6: Start Your First Governed Chat
Open the repository in Antigravity on a fresh branch (`feat/onboard-hsom-standards` cut from `main`), verify the agent checks `git status`, runs Grill-Me, and produces `implementation_plan.md` before modifying any files.
