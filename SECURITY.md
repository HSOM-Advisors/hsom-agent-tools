# Security Policy

## Supported Versions

Only the latest minor release line receives security and governance fixes:

| Version | Supported |
| :--- | :--- |
| `1.x` | Yes |
| `< 1.0` | No |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities, exposed secrets, or unsafe prompt-injection/rule bypasses in public GitHub issues, pull requests, or discussions.

### Preferred Channel: GitHub Private Vulnerability Reporting
1. Navigate to the repository's **Security** tab on GitHub.
2. Select **Advisories** → **Report a vulnerability**.
3. Provide a concise description, reproduction steps, affected file paths, and potential impact.

### Fallback Channel: Email
If Private Vulnerability Reporting is unavailable or you cannot use GitHub Security Advisories, email **`info@hsomadvisors.com`** with the subject prefix `[SECURITY] hsom-agent-tools`.

## Response Timeline & Coordinated Disclosure
- **Acknowledgement**: Within **5 business days** of report receipt.
- **Triage & Fix Plan**: Best-effort assessment and remediation timeline shared privately with the reporter.
- **Disclosure**: Please give maintainers a reasonable opportunity to publish a fix and release notes before public disclosure.

## Scope Notes
Examples of relevant reports include:
- Accidental inclusion of secrets, credentials, client identifiers, or private personal data in committed files.
- Prompt/rule defects or validator bypasses in `tests/validate_plugin.py` that could weaken the Public-Hygiene Gate or CI workflow permissions.
- Supply-chain issues in `.github/workflows/` (such as overly broad token permissions or unverified actions).
