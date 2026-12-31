"""Deterministic Tier 0 release packager for HSOM Agent Tools.

Stages a strict whitelist of distributable plugin files, creates reproducible
`.tar.gz` and `.zip` archives, and emits `SHA256SUMS.txt` without leaking
contributor-only tooling into published releases.

Remarks:
    Uses Python 3 standard library modules only (`MPL-2.0`, Tier 0).
See Also:
    scripts/README.md for Business Process Flow, Sequence, Component, and Class diagrams.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tarfile
import tempfile
import zipfile

DISTRIBUTABLE_PATHS: tuple[str, ...] = (
    "plugin.json",
    "gemini-extension.json",
    ".claude-plugin",
    ".cursor-plugin",
    "rules",
    "skills",
    "assets",
    "README.md",
    "LICENSE",
    "CHANGELOG.md",
)
"""Explicit root-level files and directories included in release archives."""

EXCLUDED_NAMES: frozenset[str] = frozenset({"__pycache__", ".DS_Store"})
"""Filesystem artifact names omitted when staging distributable directories."""

PACKAGE_DIR_NAME: str = "hsom-agent-tools"
"""Top-level folder name inside generated `.tar.gz` and `.zip` release bundles."""

FIXED_TIMESTAMP: int = 0
"""Epoch timestamp applied to archive entries for reproducible SHA-256 digests."""

CHUNK_SIZE_BYTES: int = 65536
"""Streaming read buffer size used when computing archive SHA-256 checksums."""


@dataclass(frozen=True)
class ReleaseConfig:
    """Immutable settings controlling one release packaging execution.

    Attributes:
        repo_root: Resolved path to the repository root containing `plugin.json`.
        output_dir: Destination directory for generated archives and checksums.
        expected_version: Optional version assertion (leading `v` is stripped).
        include_paths: Whitelisted root-level relative paths copied into staging.
    Remarks:
        Passed unchanged into `build_release` to keep packaging deterministic.
    See Also:
        scripts/README.md — Class / Data Model Diagram.
    """

    repo_root: Path
    output_dir: Path
    expected_version: str = ""
    include_paths: tuple[str, ...] = DISTRIBUTABLE_PATHS


@dataclass(frozen=True)
class ReleaseArtifacts:
    """Paths and inventory emitted after staging or writing a release bundle.

    Attributes:
        version: Semantic version read from `plugin.json` without leading `v`.
        tar_path: Destination path of the `.tar.gz` release archive.
        zip_path: Destination path of the `.zip` release archive.
        checksum_path: Destination path of the `SHA256SUMS.txt` digest manifest.
        included_files: Sorted tuple of staged relative paths inside the bundle.
    Remarks:
        In dry-run mode paths represent planned outputs that are not written to disk.
    See Also:
        scripts/README.md — Sequence Diagram.
    """

    version: str
    tar_path: Path
    zip_path: Path
    checksum_path: Path
    included_files: tuple[str, ...]


def read_plugin_version(repo_root: Path, expected_version: str = "") -> str:
    """Read `version` from `plugin.json` and enforce optional tag parity.

    Args:
        repo_root: Repository root directory containing `plugin.json`.
        expected_version: Optional expected semantic version (leading `v` allowed).
    Returns:
        Validated semantic version string from `plugin.json`.
    Raises:
        FileNotFoundError: If `plugin.json` is missing from `repo_root`.
        ValueError: If `version` is invalid or mismatches `expected_version`.
    Remarks:
        Prevents shipping release tags whose metadata lags behind the Git tag.
    See Also:
        scripts/README.md — Business Process Flow.
    """
    manifest_path = repo_root / "plugin.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    version = str(data.get("version", "")).strip()
    if not version:
        raise ValueError("plugin.json must define a non-empty 'version' string")
    expected = expected_version.strip().lstrip("v")
    if expected and version != expected:
        raise ValueError(f"Version mismatch: plugin.json={version}, expected={expected}")
    return version


def _should_skip_entry(path: Path) -> bool:
    """Return True for symlinks, bytecode caches, and OS metadata files.

    Args:
        path: Candidate source path inside a whitelisted directory.
    Returns:
        True when `path` must be excluded from the release staging directory.
    """
    return path.is_symlink() or path.name in EXCLUDED_NAMES or path.suffix == ".pyc"


def _copy_entry(source: Path, dest_root: Path, rel_path: str) -> list[str]:
    """Copy one whitelisted file or directory into the staging directory.

    Args:
        source: Source path inside the repository root.
        dest_root: Staging folder named `hsom-agent-tools` inside a temp directory.
        rel_path: Relative path label from the repository root.
    Returns:
        Sorted list of staged relative file paths copied from `source`.
    Raises:
        FileNotFoundError: If a whitelisted entry does not exist in `source`.
    """
    if not source.exists():
        raise FileNotFoundError(f"Whitelisted release path missing: {rel_path}")
    if source.is_file():
        target = dest_root / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        return [rel_path]
    return _copy_directory(source, dest_root, rel_path)


def _copy_directory(source: Path, dest_root: Path, rel_dir: str) -> list[str]:
    """Recursively copy non-excluded regular files from a whitelisted directory.

    Args:
        source: Directory path inside the repository root.
        dest_root: Staging folder root receiving copied files.
        rel_dir: Relative directory prefix preserved under `dest_root`.
    Returns:
        Sorted list of staged relative file paths inside `rel_dir`.
    """
    copied: list[str] = []
    for item in sorted(source.rglob("*")):
        if not item.is_file() or _should_skip_entry(item):
            continue
        if EXCLUDED_NAMES & set(item.parts):
            continue
        sub_rel = f"{rel_dir}/{item.relative_to(source).as_posix()}"
        target = dest_root / sub_rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)
        copied.append(sub_rel)
    return sorted(copied)


def _stage_bundle(config: ReleaseConfig, staging_root: Path) -> tuple[str, ...]:
    """Stage all whitelisted repository paths inside `staging_root`.

    Args:
        config: Active immutable release configuration.
        staging_root: Temporary directory root representing the archive top folder.
    Returns:
        Sorted tuple of every staged relative file path.
    """
    staging_root.mkdir(parents=True, exist_ok=True)
    staged: list[str] = []
    for rel_path in config.include_paths:
        staged.extend(_copy_entry(config.repo_root / rel_path, staging_root, rel_path))
    return tuple(sorted(staged))


def _write_tar_gz(staging_root: Path, files: tuple[str, ...], tar_path: Path) -> None:
    """Create a deterministic gzip-compressed tarball from staged files.

    Args:
        staging_root: Temporary folder containing staged release files.
        files: Sorted relative file paths under `staging_root`.
        tar_path: Destination `.tar.gz` archive path.
    """
    with tarfile.open(tar_path, "w:gz") as archive:
        for rel_path in files:
            src = staging_root / rel_path
            info = archive.gettarinfo(str(src), arcname=f"{PACKAGE_DIR_NAME}/{rel_path}")
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            info.mtime = FIXED_TIMESTAMP
            with src.open("rb") as handle:
                archive.addfile(info, handle)


def _write_zip(staging_root: Path, files: tuple[str, ...], zip_path: Path) -> None:
    """Create a deterministic ZIP archive from staged files.

    Args:
        staging_root: Temporary folder containing staged release files.
        files: Sorted relative file paths under `staging_root`.
        zip_path: Destination `.zip` archive path.
    """
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for rel_path in files:
            info = zipfile.ZipInfo(
                filename=f"{PACKAGE_DIR_NAME}/{rel_path}",
                date_time=(1980, 1, 1, 0, 0, 0),
            )
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (staging_root / rel_path).read_bytes())


def _sha256_file(path: Path) -> str:
    """Compute the lowercase hex SHA-256 digest of a file using streaming reads.

    Args:
        path: File path to hash.
    Returns:
        Hexadecimal SHA-256 digest string.
    """
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(CHUNK_SIZE_BYTES):
            digest.update(chunk)
    return digest.hexdigest()


def _write_checksums(archives: tuple[Path, ...], checksum_path: Path) -> None:
    """Write a `shasum -c` compatible SHA-256 checksum manifest.

    Args:
        archives: Release archive paths to hash in order.
        checksum_path: Output path for `SHA256SUMS.txt`.
    """
    lines = [f"{_sha256_file(path)}  {path.name}" for path in archives]
    checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_release(config: ReleaseConfig, dry_run: bool = False) -> ReleaseArtifacts:
    """Stage whitelisted assets and build release archives with checksums.

    Args:
        config: Immutable release configuration pointing at the repo and output dir.
        dry_run: When True, verifies staging without writing archives to `output_dir`.
    Returns:
        `ReleaseArtifacts` summarizing version, archive paths, and staged file list.
    Remarks:
        Always stages inside an isolated temp directory that is cleaned up on exit.
    See Also:
        scripts/README.md — Sequence Diagram.
    """
    version = read_plugin_version(config.repo_root, config.expected_version)
    stem = f"{PACKAGE_DIR_NAME}-v{version}"
    tar_path = config.output_dir / f"{stem}.tar.gz"
    zip_path = config.output_dir / f"{stem}.zip"
    checksum_path = config.output_dir / "SHA256SUMS.txt"
    with tempfile.TemporaryDirectory(prefix="hsom-release-") as temp_dir:
        staging_root = Path(temp_dir) / PACKAGE_DIR_NAME
        files = _stage_bundle(config, staging_root)
        if not dry_run:
            config.output_dir.mkdir(parents=True, exist_ok=True)
            _write_tar_gz(staging_root, files, tar_path)
            _write_zip(staging_root, files, zip_path)
            _write_checksums((tar_path, zip_path), checksum_path)
    return ReleaseArtifacts(
        version=version, tar_path=tar_path, zip_path=zip_path,
        checksum_path=checksum_path, included_files=files,
    )


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse command-line options for the release packager CLI.

    Args:
        argv: Optional list of CLI tokens; defaults to `sys.argv[1:]`.
    Returns:
        Parsed `argparse.Namespace` containing paths, version, and dry-run flag.
    """
    parser = argparse.ArgumentParser(description="Build HSOM Agent Tools release bundles.")
    default_root = Path(__file__).resolve().parent.parent
    parser.add_argument("--repo-root", type=Path, default=default_root)
    parser.add_argument("--output-dir", type=Path, default=default_root / "dist")
    parser.add_argument("--expected-version", default="")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the release packager CLI and print generated artifact paths.

    Args:
        argv: Optional argument list forwarded to `_parse_args`.
    Returns:
        Process exit code (`0` on success).
    Remarks:
        Invoked locally and from `.github/workflows/validate.yml` and `release.yml`.
    See Also:
        scripts/README.md — Business Process Flow.
    """
    args = _parse_args(argv)
    config = ReleaseConfig(
        repo_root=args.repo_root.resolve(),
        output_dir=args.output_dir.resolve(),
        expected_version=args.expected_version,
    )
    artifacts = build_release(config, dry_run=args.dry_run)
    mode = "DRY-RUN" if args.dry_run else "BUILT"
    print(f"[{mode}] {PACKAGE_DIR_NAME} v{artifacts.version} ({len(artifacts.included_files)} files)")
    if not args.dry_run:
        print(f"  - {artifacts.tar_path}\n  - {artifacts.zip_path}\n  - {artifacts.checksum_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
