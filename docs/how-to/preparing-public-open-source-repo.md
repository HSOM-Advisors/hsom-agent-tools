# How-To Guide: Preparing a Public Open-Source Repository

Use this checklist whenever publishing an HSOM Advisors repository as a **public, maintainer-controlled open-source project** (default license **`MPL-2.0`**).

## 1. Separate Public Standards from Private Context First
Never delete or strip internal operational context until it has a private home:
1. Create a **private companion repository/plugin** (Proprietary license notice, not `MPL-2.0`) for confidential data:
   - Private/internal email addresses (`<private-email>`)
   - Client verticals, prospect notes, and engagement details
   - Internal cloud project IDs (`<internal-project-id>`)
   - Local filesystem paths (`<local-home-path>`)
   - Personal skill-gap notes or internal brainstorming documents (`<private-source-doc>`)
2. Symlink the private plugin into your local configuration directory so zero workflow context is lost.
3. Only then sanitize the public repository and verify zero private strings remain outside `.git`.

## 2. Add Standard GitHub Community Health Files
Ensure GitHub's **Insights → Community Standards** checklist is satisfied:

| File | Purpose |
| :--- | :--- |
| `LICENSE` | Official **`MPL-2.0`** text (or explicitly documented repo license). |
| `README.md` | Concise executive index (`<= 150` lines), Business Process Flow, Dependency Matrix, quick start. |
| `CONTRIBUTING.md` | Sets contribution model (e.g., Issue-First, Maintainer-Controlled), branching, tests, and licensing terms. |
| `CODE_OF_CONDUCT.md` | Standard behavioral norms (Contributor Covenant v2.1) with public contact inbox. |
| `SECURITY.md` | Directs reports to GitHub Private Vulnerability Reporting with a public fallback inbox. |
| `CHANGELOG.md` | Keep a Changelog entries matching semantic version tags. |
| `.github/CODEOWNERS` | Assigns required reviewer(s) (`* @<maintainer-handle>`). |
| `.github/PULL_REQUEST_TEMPLATE.md` | Checklist for diagrams, cost tier, hygiene, tests, and signed commits. |
| `.github/ISSUE_TEMPLATE/*.yml` | Structured bug/proposal forms plus `config.yml` disabling blank issues. |

## 3. Add Automated Validation & a Public-Hygiene Gate
1. Commit a **Tier 0** zero-dependency validation script (e.g., `tests/validate_plugin.py`) checking:
   - Manifest/config schemas and file size limits
   - Documentation structure, Mermaid diagrams, and relative links
   - **Public-Hygiene Gate**: regex checks blocking `<private-email>`, `<local-home-path>`, `<internal-project-id>`, or private source directory names. Compose forbidden tokens programmatically so the script does not match itself.
2. Wire the script into `.github/workflows/validate.yml` with minimal **`permissions: contents: read`** running on every push and PR to `main`.

## 4. Configure Git Identity, Signing & SHA-256 Alignment
- Use your GitHub **noreply email** as `user.email` so commits stay signed and attributed without exposing a personal mailbox.
- Enable **SSH or GPG commit signing** (`commit.gpgsign = true`).
- If GitHub initializes the remote with **SHA-256**, initialize locally with `--object-format=sha256` before creating commits (and verify your GitHub Actions runner/actions execute cleanly on SHA-256).

## 5. Apply GitHub Repository UI Settings (Free on Public Repos)
After pushing the baseline commit and CI workflow:
1. **Repository Visibility**: Set to **Public** (external users can view/fork, never push to `main`).
2. **Branch Ruleset on `main`** (*Settings → Rules → Rulesets*):
   - Restrict deletions & block force-pushes
   - Require a pull request before merging (with CODEOWNERS review)
   - Require the `validate` CI status check to pass
   - Require signed commits
3. **Code Security** (*Settings → Code security*):
   - Enable **Secret Scanning** & **Push Protection**
   - Enable **Private Vulnerability Reporting** (pairs with `SECURITY.md`)
   - Enable **Dependabot alerts** if package dependencies are added
4. **Releases**: Tag semantic versions (`v1.0.0`, `v1.1.0`) matching the manifest version and `CHANGELOG.md`.
