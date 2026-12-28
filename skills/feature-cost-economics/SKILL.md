---
name: feature-cost-economics
description: >-
  Evaluates marginal hosting, API, and maintenance costs of planned features
  (Tier 0 Zero Marginal Cost, Tier 1 Negligible Shared Ops, Tier 2 Metered/Paid
  Commercial Boundary), enforces Free-Core / BYOK open-core modularity, and
  audits dependency compatibility against HSOM's default MPL-2.0 license.
  Use during /plan drafting, when adding external APIs or paid services, or
  when auditing licenses and sustainability.
---

# Feature Cost Economics, Open-Core Modularity & MPL-2.0 Hygiene

Activate this skill during every `/plan` cost assessment, when introducing any
external API/cloud service/SaaS dependency, or when auditing licensing.

## 1. Marginal Cost Tier Classification Rubric

| Tier | Label | Characteristics | Distribution Posture | Examples |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 0** | Zero Marginal Cost | Runs inside the user's own workspace/quota or local machine; no per-user HSOM cloud spend. | Free & open-source (`MPL-2.0`) with zero usage fee. | Google Apps Script, local CLI, static docs, CSV/OFX import, user-hosted Notion Worker. |
| **Tier 1** | Negligible Shared Ops | Runs on shared serverless/free-tier HSOM infra; pennies/month independent of typical SMB volume. | Free as part of HSOM operations; monitor free-tier ceilings. | Shared Workspace Add-on host, low-volume webhook relay, static asset CDN. |
| **Tier 2** | Metered / Paid Pass-Through | Incurs per-seat, per-connection, per-call, or paid-license charges from a third party. | **Commercial boundary**: isolate behind pluggable adapter; offer BYOK or optional paid tier. | Real-time bank feeds (Plaid/Finicity/Teller), paid LLM token pools, dedicated managed DBs. |

## 2. Free-Core / Open-Core Modularization Pattern
Whenever a planned feature touches **Tier 2**:
1. **Define a Provider Interface**: Separate core business logic (free, `MPL-2.0`) from the paid integration behind a clean adapter interface.
2. **Offer a Tier 0 Fallback**: Pair metered automation with a free self-service path whenever practical (e.g., manual CSV/OFX import alongside optional paid real-time bank sync).
3. **Support BYOK (Bring Your Own Key)**: Allow self-hosters to supply their own API credentials via environment variables so HSOM never subsidizes unbounded usage.
4. **Separate Commercial Packaging**: Because `MPL-2.0` is file-level copyleft, optional proprietary/licensed modules can live in separate files or repositories without forcing the paid adapter open-source — while core `MPL-2.0` files stay permanently open.

## 3. Dependency & License Compatibility Checklist
When adding any third-party package, SDK, or external API:
- **Compatible with `MPL-2.0` core**: MIT, Apache-2.0, BSD-2/3, ISC, MPL-2.0.
- **Requires explicit review in `/plan`**: GPLv2/v3, AGPLv3 (network copyleft may constrain commercial/SaaS deployment), SSPL/BSL/proprietary commercial licenses, or unlicensed repos.
- **Multi-Tenant Check**: Confirm no client secrets, billing accounts, or hardcoded tenant IDs enter committed source.

## 4. Required `/plan` Output Block
Include this table inside `implementation_plan.md`:

| Dimension | Classification | Impact, Limits & Open-Core / BYOK Strategy |
| :--- | :--- | :--- |
| Operational Cost Tier | Tier 0 / 1 / 2 | Free-tier quotas, per-call/seat estimates, fallback path |
| Hosting / Ops Footprint | Local / User / Shared / Paid | Who operates and pays at 1, 10, and 100 organizations |
| License Compatibility | `MPL-2.0` (or repo override) | New dependencies audited; commercial boundary isolated |
