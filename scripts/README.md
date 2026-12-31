# Release Packager (`scripts/build_release.py`)

## 1. Purpose & Description
[build_release.py](./build_release.py) is a **Tier 0, zero-dependency** Python 3 standard-library packager that builds clean, reproducible distribution archives (`.tar.gz` and `.zip`) plus SHA-256 checksums (`SHA256SUMS.txt`) for `hsom-agent-tools`. It uses an explicit whitelist of runtime assets so contributor tooling (`tests/`, `scripts/`, `.github/`, local workspaces) never leaks into released plugin bundles.

## 2. General Architecture
- **Runtime**: Python 3.10+ standard library only (`argparse`, `dataclasses`, `hashlib`, `json`, `pathlib`, `shutil`, `sys`, `tarfile`, `tempfile`, `zipfile`).
- **Whitelist Staging**: Copies only `DISTRIBUTABLE_PATHS` into a temporary `<temp>/hsom-agent-tools/` directory while skipping symlinks, `.pyc` files, `__pycache__`, and `.DS_Store`.
- **Reproducible Archives**: Sorts archive entries lexicographically and normalizes file timestamps/permissions in both `.tar.gz` and `.zip` outputs for deterministic SHA-256 digests.
- **Version Guard**: Reads `version` from [plugin.json](../plugin.json) and fails loudly if `--expected-version` (with optional leading `v`) does not match.

## 3. Specific Technical Design

| Symbol | Role | Key Contract |
| :--- | :--- | :--- |
| `DISTRIBUTABLE_PATHS` | Include whitelist | `plugin.json`, `gemini-extension.json`, `.claude-plugin`, `.cursor-plugin`, `rules`, `skills`, `assets`, `README.md`, `LICENSE`, `CHANGELOG.md`. |
| `EXCLUDED_NAMES` | Noise filter | Skips `__pycache__` and `.DS_Store` (plus `.pyc` files and symlinks). |
| `ReleaseConfig` | Immutable config | `repo_root`, `output_dir`, `expected_version`, `include_paths`. |
| `ReleaseArtifacts` | Immutable output | `version`, `tar_path`, `zip_path`, `checksum_path`, `included_files`. |
| `build_release()` | Core pipeline | Stages whitelist, optionally skips disk writes in `--dry-run`, writes `.tar.gz`, `.zip`, and `SHA256SUMS.txt`. |
| `main()` | CLI entrypoint | Accepts `--repo-root`, `--output-dir`, `--expected-version`, and `--dry-run`. |

## 4. Mermaid Diagrams

### 4.1 Business Process Flow (ISO 5807 / BPMN Shapes)

```mermaid
flowchart TD
    Start(["Start: Release Tag or CI Dry-Run"]) --> ReadVer["Read Version from plugin.json"]
    ReadVer --> VerGate{"Matches<br/>expected_version?"}
    VerGate -- "No" --> FailVer[/"Raise ValueError & Exit 1"/]
    FailVer --> EndFail(["End: Release Blocked"])
    VerGate -- "Yes" --> Stage[["Stage Whitelist into Temp Dir<br/>(Skip Symlinks & Dev Files)"]]
    Stage --> DryCheck{"--dry-run Mode?"}
    DryCheck -- "Yes" --> EndOk(["End: Exit 0 (Verified Staging)"])
    DryCheck -- "No" --> BuildArchives[["Write Deterministic .tar.gz & .zip"]]
    BuildArchives --> Hash[["Compute SHA-256 Digests"]]
    Hash --> Store[("dist/hsom-agent-tools-v*.{tar.gz,zip}<br/>+ SHA256SUMS.txt")]
    Store --> EndOk
```

### 4.2 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Caller as Maintainer / release.yml
    participant CLI as main()
    participant Builder as build_release()
    participant FS as Repo & Temp Staging
    participant Arch as tarfile / zipfile
    participant Hash as hashlib.sha256

    Caller->>CLI: python3 scripts/build_release.py --expected-version 1.1.0
    CLI->>Builder: ReleaseConfig(repo_root, output_dir, expected_version)
    Builder->>FS: Read plugin.json & verify version match
    Builder->>FS: Copy whitelisted DISTRIBUTABLE_PATHS to temp dir
    FS-->>Builder: Sorted tuple of staged relative paths
    Builder->>Arch: Create deterministic .tar.gz and .zip archives
    Arch-->>Builder: Archive paths in output_dir
    Builder->>Hash: Hash both archives with SHA-256
    Hash-->>Builder: Hex digests
    Builder->>FS: Write SHA256SUMS.txt
    Builder-->>CLI: Return ReleaseArtifacts
    CLI-->>Caller: Print artifact summary & exit 0
```

### 4.3 Component / Architecture Diagram

```mermaid
flowchart LR
    WF_Val[".github/workflows/<br/>validate.yml"] -->|"Dry-run / CI check"| Script["scripts/build_release.py"]
    WF_Rel[".github/workflows/<br/>release.yml"] -->|"Tag release build"| Script
    Script -->|"Reads whitelist"| Manifests["plugin.json &<br/>Cross-Agent Manifests"]
    Script -->|"Reads whitelist"| Core["rules/, skills/, assets/,<br/>README.md, LICENSE, CHANGELOG.md"]
    Script -->|"Ignores"| DevOnly["tests/, scripts/, .github/,<br/>*.code-workspace"]
    Script -->|"Writes"| Dist[("dist/ Release Bundles<br/>+ SHA256SUMS.txt")]
```

### 4.4 Class / Data Model Diagram

```mermaid
classDiagram
    class ReleaseConfig {
        +Path repo_root
        +Path output_dir
        +str expected_version
        +tuple~str~ include_paths
    }

    class ReleaseArtifacts {
        +str version
        +Path tar_path
        +Path zip_path
        +Path checksum_path
        +tuple~str~ included_files
    }

    ReleaseConfig --> ReleaseArtifacts : produces
```
