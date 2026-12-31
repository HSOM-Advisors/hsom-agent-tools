# How-To Guide: Packaging, Distributing & Releasing `hsom-agent-tools`

This guide documents the enterprise-grade lifecycle for installing, upgrading, rolling back, packaging, evaluating, and publishing **HSOM Agent Tools** (and any private companion plugin).

## 1. Installing, Upgrading, Disabling & Rolling Back (Antigravity)
- **Install from GitHub (recommended for end users & teams):**
  ```shell
  agy plugin install https://github.com/HSOM-Advisors/hsom-agent-tools
  agy plugin list
  ```
  You can also install inside the Antigravity App via **Customizations → Plugins → Install from URL**.
- **Upgrade:** Re-run `agy plugin install https://github.com/HSOM-Advisors/hsom-agent-tools`.
- **Disable / Enable:** Run `agy plugin disable hsom-agent-tools` or `agy plugin enable hsom-agent-tools` (or toggle in the App UI). User preference survives reinstalls.
- **Pin or Roll Back via Verified Release Archive:**
  Download `hsom-agent-tools-v<version>.tar.gz` (or `.zip`) and `SHA256SUMS.txt` from GitHub Releases, verify checksums, extract, and install locally:
  ```shell
  shasum -a 256 -c SHA256SUMS.txt
  tar -xzf hsom-agent-tools-v1.1.0.tar.gz
  agy plugin install ./hsom-agent-tools
  ```

## 2. Managing Private Companion Plugins Identically
Keep confidential operational context (client verticals, private emails, internal project IDs) inside a **separate private Git repository** with a proprietary license notice. Use the exact same `agy plugin install` and versioned GitHub Release pipeline—avoid hand-rolled `ln -s` symlinks for production usage.

## 3. Building Local Release Bundles & Cutting a Signed Release
1. Update `version` identically in `plugin.json`, `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`, and `gemini-extension.json`, plus add an entry in [CHANGELOG.md](../../CHANGELOG.md).
2. Run the full local pre-release verification suite:
   ```shell
   python3 tests/validate_plugin.py
   agy plugin validate . --strict
   python3 tests/evals/run_evals.py --dry-run
   python3 scripts/build_release.py --expected-version 1.1.0 --output-dir dist
   ```
3. Push a signed semantic-version tag (`git tag -s v1.1.0 -m "v1.1.0" && git push origin v1.1.0`). `.github/workflows/release.yml` automatically validates and attaches `.tar.gz`, `.zip`, and `SHA256SUMS.txt` to the GitHub Release.

## 4. Submitting to the Antigravity Marketplace
Ensure `agy plugin validate . --strict` passes with **0 errors and 0 warnings**, verify `plugin.json` includes `displayName`, `description`, `version`, `logo`, `suggestedPrompts`, `author`, and `repository`, and submit the repository URL through the official Antigravity Marketplace intake form.

## 5. Running BYOK Behavioral Golden Evals & Tuning Credit Usage
Behavioral evals live under [tests/evals/](../../tests/evals/README.md) and **never consume credits automatically in PR CI**:
- **Zero-credit schema & grader self-tests (default):**
  ```shell
  python3 tests/evals/run_evals.py --dry-run
  ```
- **Targeted live BYOK run (low credit):**
  ```shell
  python3 tests/evals/run_evals.py --runner agy --scenario skill-feature-cost-economics --effort low
  ```
- **Full pre-release live run:**
  ```shell
  python3 tests/evals/run_evals.py --runner agy --effort medium
  ```
Results are saved to git-ignored `tests/evals/results/eval-<timestamp>.json`.

## 6. Installing on Community-Tested Agent Harnesses
> **Testing Disclaimer:** Only **Google Antigravity** is actively tested by HSOM maintainers. The companion manifests below are packaged and schema-synced in CI, and we welcome collaborators to test and refine them (see [CONTRIBUTING.md](../../CONTRIBUTING.md)).

- **Claude Code:** Uses `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` pointing to `./skills`.
- **Gemini CLI:** Uses `gemini-extension.json` (`contextFileName: "rules/AGENTS.md"`).
- **Cursor:** Uses `.cursor-plugin/plugin.json` alongside `rules/AGENTS.md` and `skills/`.
- **Codex / VS Code Copilot:** Consumes `rules/AGENTS.md` and `skills/*/SKILL.md` directly.
