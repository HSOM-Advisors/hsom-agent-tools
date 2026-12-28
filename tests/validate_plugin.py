"""Automated validation suite for the HSOM Agent Tools Antigravity plugin.

Runs eight zero-dependency integrity and public-hygiene checks enforcing the
repository contracts documented in `tests/README.md`.

Remarks:
    Designed as a Tier 0 stdlib-only validator runnable locally and in CI.
See Also:
    tests/README.md for Business Process Flow, Sequence, Component, and Class diagrams.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys

ALLOWED_MANIFEST_KEYS: frozenset[str] = frozenset({
    "name", "displayName", "version", "description", "logo",
    "author", "homepage", "repository", "suggestedPrompts", "disabled",
})
EXTERNAL_PREFIXES: tuple[str, ...] = (
    "http://", "https://", "#", "mailto:", "customization://", "file://",
)
REQUIRED_DIAGRAM_KINDS: tuple[str, ...] = (
    "flowchart", "sequenceDiagram", "classDiagram",
)
LINK_PATTERN: re.Pattern[str] = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
MERMAID_BLOCK_PATTERN: re.Pattern[str] = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL)
FENCE_PATTERN: re.Pattern[str] = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_PATTERN: re.Pattern[str] = re.compile(r"`[^`]+`")
FRONTMATTER_PATTERN: re.Pattern[str] = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


@dataclass(frozen=True)
class HygieneRule:
    """Single regex rule prohibiting private or local data in public commits.

    Attributes:
        label: Human-readable category name printed when a violation occurs.
        pattern: Regular expression matched case-insensitively against file text.
    """

    label: str
    pattern: str


@dataclass(frozen=True)
class ValidationConfig:
    """Immutable thresholds and target path governing one validation run.

    Attributes:
        repo_root: Absolute path to the repository root being audited.
        max_rules_bytes: Strict byte ceiling for `rules/AGENTS.md`.
        max_readme_lines: Executive index line target for root `README.md`.
        min_diagrams: Minimum Mermaid blocks per module `README.md`.
        hygiene_rules: Public-Hygiene regex rules scanned across committed text files.
    """

    repo_root: Path
    max_rules_bytes: int = 24000
    max_readme_lines: int = 150
    min_diagrams: int = 4
    hygiene_rules: tuple[HygieneRule, ...] = ()


@dataclass(frozen=True)
class CheckResult:
    """Outcome of one named validation check.

    Attributes:
        name: Short display name of the executed check.
        passed: True when zero errors were detected.
        detail: Concise quantitative summary for passing or failing output.
        errors: Tuple of actionable error messages when `passed` is False.
    """

    name: str
    passed: bool
    detail: str
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class ValidationReport:
    """Aggregate report emitted after all eight checks complete.

    Attributes:
        results: Ordered tuple of individual check outcomes.
    """

    results: tuple[CheckResult, ...]

    def is_valid(self) -> bool:
        """Return True only when every validation check succeeded."""
        return all(item.passed for item in self.results)


def build_hygiene_rules() -> tuple[HygieneRule, ...]:
    """Assemble forbidden patterns via concatenation to avoid self-matching.

    Returns:
        Tuple of `HygieneRule` entries enforced by the Public-Hygiene Gate.
    """
    return (
        HygieneRule("private email", re.escape("".join(("ashleygarner", "@", "hsomadvisors.com")))),
        HygieneRule("macOS home path", re.escape("".join(("/", "Users", "/")))),
        HygieneRule("legacy origin dir", re.escape("".join(("HSOM", "_", "General")))),
        HygieneRule("internal GCP project", re.escape("".join(("antigravity-client-", "bridge-prod")))),
        HygieneRule("client vertical", re.escape("".join(("custom ", "clothier")))),
        HygieneRule("client vertical", re.escape("".join(("fetish", " wear")))),
    )


def build_default_config(repo_root: Path) -> ValidationConfig:
    """Construct the standard validation config for a repository root.

    Args:
        repo_root: Path to the plugin repository root.
    Returns:
        Populated `ValidationConfig` with default thresholds and hygiene rules.
    """
    return ValidationConfig(repo_root=repo_root.resolve(), hygiene_rules=build_hygiene_rules())


def make_result(name: str, detail: str, errors: list[str]) -> CheckResult:
    """Wrap raw errors into an immutable `CheckResult`.

    Args:
        name: Display name of the check.
        detail: Concise metric summary.
        errors: Collected failure messages.
    Returns:
        Immutable `CheckResult` instance.
    """
    return CheckResult(name=name, passed=not errors, detail=detail, errors=tuple(errors))


def validate_manifest(config: ValidationConfig) -> CheckResult:
    """Verify `plugin.json` parses cleanly with documented keys and logo asset.

    Args:
        config: Active validation configuration.
    Returns:
        Check outcome for the plugin manifest.
    """
    path = config.repo_root / "plugin.json"
    if not path.is_file():
        return make_result("Manifest", "missing plugin.json", ["plugin.json not found"])
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = _check_manifest_data(config.repo_root, data)
    return make_result("Manifest", f"name={data.get('name', '?')}", errors)


def _check_manifest_data(repo_root: Path, data: object) -> list[str]:
    """Validate parsed manifest dictionary shape, allowed keys, and logo file."""
    if not isinstance(data, dict):
        return ["plugin.json root must be a JSON object"]
    extra = sorted(set(data.keys()) - ALLOWED_MANIFEST_KEYS)
    errors = [f"unexpected keys: {extra}"] if extra else []
    if not isinstance(data.get("name"), str) or not data["name"].strip():
        errors.append("manifest requires non-empty string 'name'")
    logo = data.get("logo")
    if isinstance(logo, str) and not (repo_root / logo).is_file():
        errors.append(f"logo asset missing: {logo}")
    return errors


def validate_rules_file(config: ValidationConfig) -> CheckResult:
    """Verify `rules/AGENTS.md` stays under byte cap with no YAML frontmatter.

    Args:
        config: Active validation configuration.
    Returns:
        Check outcome for the always-on rules file.
    """
    path = config.repo_root / "rules" / "AGENTS.md"
    if not path.is_file():
        return make_result("Rules File", "missing", ["rules/AGENTS.md not found"])
    raw = path.read_bytes()
    errors = []
    if len(raw) >= config.max_rules_bytes:
        errors.append(f"rules/AGENTS.md is {len(raw)} bytes (limit < {config.max_rules_bytes})")
    if raw.decode("utf-8").lstrip().startswith("---"):
        errors.append("rules/AGENTS.md must not include YAML frontmatter")
    return make_result("Rules File", f"{len(raw)} / {config.max_rules_bytes} bytes", errors)


def validate_root_readme(config: ValidationConfig) -> CheckResult:
    """Verify root `README.md` stays concise as an executive index.

    Args:
        config: Active validation configuration.
    Returns:
        Check outcome for root README line budget.
    """
    path = config.repo_root / "README.md"
    if not path.is_file():
        return make_result("Root README", "missing", ["README.md not found"])
    count = len(path.read_text(encoding="utf-8").splitlines())
    errors = [] if count <= config.max_readme_lines else [f"{count} lines > {config.max_readme_lines}"]
    return make_result("Root README", f"{count} / {config.max_readme_lines} lines", errors)


def _extract_frontmatter(text: str) -> dict[str, str]:
    """Parse minimal `name` and `description` values from YAML frontmatter."""
    match = FRONTMATTER_PATTERN.match(text)
    if not match:
        return {}
    fields: dict[str, str] = {}
    for key in ("name", "description"):
        key_match = re.search(rf"^{key}:\s*(.+)$", match.group(1), re.MULTILINE)
        if key_match:
            fields[key] = key_match.group(1).strip()
    return fields


def _check_single_skill(skill_dir: Path) -> list[str]:
    """Check one skill directory for matching frontmatter and co-located README."""
    skill_file = skill_dir / "SKILL.md"
    errors: list[str] = []
    if not skill_file.is_file():
        return [f"{skill_dir.name}: missing SKILL.md"]
    fields = _extract_frontmatter(skill_file.read_text(encoding="utf-8"))
    if fields.get("name") != skill_dir.name:
        errors.append(f"{skill_dir.name}: frontmatter name '{fields.get('name', '')}' mismatch")
    if not fields.get("description"):
        errors.append(f"{skill_dir.name}: missing frontmatter description")
    if not (skill_dir / "README.md").is_file():
        errors.append(f"{skill_dir.name}: missing co-located README.md")
    return errors


def validate_skills(config: ValidationConfig) -> CheckResult:
    """Verify every skill directory defines valid frontmatter and technical README.

    Args:
        config: Active validation configuration.
    Returns:
        Check outcome across all directories in `skills/`.
    """
    skills_root = config.repo_root / "skills"
    if not skills_root.is_dir():
        return make_result("Skills", "missing skills/", ["skills/ directory not found"])
    dirs = sorted(p for p in skills_root.iterdir() if p.is_dir())
    errors = [err for skill_dir in dirs for err in _check_single_skill(skill_dir)]
    return make_result("Skills", f"{len(dirs)} skills checked", errors)


def _technical_readme_paths(repo_root: Path) -> tuple[Path, ...]:
    """Collect module READMEs requiring the standard 4-diagram contract."""
    skill_readmes = sorted((repo_root / "skills").glob("*/README.md"))
    return (repo_root / "rules" / "README.md", *skill_readmes, repo_root / "tests" / "README.md")


def _check_readme_diagrams(repo_root: Path, path: Path, min_diagrams: int) -> list[str]:
    """Validate Mermaid diagram block count and required diagram kinds in one file."""
    label = str(path.relative_to(repo_root))
    if not path.is_file():
        return [f"{label}: missing file"]
    blocks = MERMAID_BLOCK_PATTERN.findall(path.read_text(encoding="utf-8"))
    errors = [] if len(blocks) >= min_diagrams else [f"{label}: {len(blocks)} < {min_diagrams} diagrams"]
    joined = "\n".join(blocks)
    missing = [kind for kind in REQUIRED_DIAGRAM_KINDS if kind not in joined]
    return errors + [f"{label}: missing diagram type '{kind}'" for kind in missing]


def validate_technical_readmes(config: ValidationConfig) -> CheckResult:
    """Verify technical READMEs contain four Mermaid diagrams and required kinds.

    Args:
        config: Active validation configuration.
    Returns:
        Check outcome across `rules/`, `skills/*`, and `tests/` READMEs.
    """
    paths = _technical_readme_paths(config.repo_root)
    errors = [err for p in paths for err in _check_readme_diagrams(config.repo_root, p, config.min_diagrams)]
    return make_result("Technical READMEs", f"{len(paths)} files checked", errors)


def _extract_relative_targets(text: str) -> list[str]:
    """Extract relative link targets from Markdown text excluding code spans."""
    stripped = INLINE_CODE_PATTERN.sub("", FENCE_PATTERN.sub("", text))
    targets = LINK_PATTERN.findall(stripped)
    return [t.split("#", 1)[0] for t in targets if not t.startswith(EXTERNAL_PREFIXES) and t.split("#", 1)[0]]


def _check_file_links(repo_root: Path, md_file: Path) -> tuple[int, list[str]]:
    """Resolve all relative links inside one Markdown file."""
    targets = _extract_relative_targets(md_file.read_text(encoding="utf-8"))
    errors = [
        f"{md_file.relative_to(repo_root)}: broken link '{target}'"
        for target in targets
        if not (md_file.parent / target).resolve().exists()
    ]
    return len(targets), errors


def validate_relative_links(config: ValidationConfig) -> CheckResult:
    """Verify every relative Markdown link resolves to an existing local path.

    Args:
        config: Active validation configuration.
    Returns:
        Check outcome reporting total relative links scanned.
    """
    md_files = sorted(p for p in config.repo_root.rglob("*.md") if not p.is_symlink() and ".git" not in p.parts)
    results = [_check_file_links(config.repo_root, path) for path in md_files]
    total = sum(count for count, _ in results)
    errors = [err for _, errs in results for err in errs]
    return make_result("Relative Links", f"{total} links checked", errors)


def validate_symlinks(config: ValidationConfig) -> CheckResult:
    """Verify `GEMINI.md` and `AGENTS.md` symlinks resolve to `rules/AGENTS.md`.

    Args:
        config: Active validation configuration.
    Returns:
        Check outcome for root instruction symlinks.
    """
    expected = (config.repo_root / "rules" / "AGENTS.md").resolve()
    errors: list[str] = []
    for name in ("GEMINI.md", "AGENTS.md"):
        link = config.repo_root / name
        if not link.is_symlink() or link.resolve() != expected:
            errors.append(f"{name} must be a symlink resolving to rules/AGENTS.md")
    return make_result("Root Symlinks", "GEMINI.md & AGENTS.md", errors)


def _iter_scannable_files(repo_root: Path) -> list[Path]:
    """Return all non-symlink files outside `.git` and `__pycache__` directories."""
    ignored = {".git", "__pycache__"}
    return sorted(
        p for p in repo_root.rglob("*")
        if p.is_file() and not p.is_symlink() and not (ignored & set(p.parts))
    )


def _scan_file_hygiene(repo_root: Path, path: Path, rules: tuple[HygieneRule, ...]) -> list[str]:
    """Scan a single UTF-8 file against configured Public-Hygiene regex rules."""
    if path.suffix in {".pyc", ".png", ".jpg", ".jpeg", ".webp"}:
        return []
    text = path.read_text(encoding="utf-8", errors="ignore")
    label = str(path.relative_to(repo_root))
    return [f"{label}: matched forbidden {r.label}" for r in rules if re.search(r.pattern, text, re.IGNORECASE)]


def validate_public_hygiene(config: ValidationConfig) -> CheckResult:
    """Scan public repository files for forbidden private emails, paths, or IDs.

    Args:
        config: Active validation configuration.
    Returns:
        Check outcome for the Public-Hygiene Gate.
    """
    files = _iter_scannable_files(config.repo_root)
    errors = [err for p in files for err in _scan_file_hygiene(config.repo_root, p, config.hygiene_rules)]
    return make_result("Public Hygiene", f"{len(files)} files scanned", errors)


def run_all_checks(config: ValidationConfig) -> ValidationReport:
    """Execute all eight validation checks and return an aggregate report.

    Args:
        config: Active validation configuration.
    Returns:
        Immutable `ValidationReport` summarizing all check outcomes.
    """
    validators = (
        validate_manifest, validate_rules_file, validate_root_readme, validate_skills,
        validate_technical_readmes, validate_relative_links, validate_symlinks, validate_public_hygiene,
    )
    return ValidationReport(results=tuple(fn(config) for fn in validators))


def _format_report(report: ValidationReport) -> str:
    """Render check results into readable stdout summary lines."""
    lines: list[str] = []
    for item in report.results:
        status = "PASS" if item.passed else "FAIL"
        lines.append(f"[{status}] {item.name}: {item.detail}")
        lines.extend(f"       - {err}" for err in item.errors)
    return "\n".join(lines)


def main() -> int:
    """Run the validation suite against the repository root and return exit code.

    Returns:
        `0` when all eight checks pass, `1` when any check fails.
    """
    config = build_default_config(Path(__file__).resolve().parent.parent)
    report = run_all_checks(config)
    print(_format_report(report))
    return 0 if report.is_valid() else 1


if __name__ == "__main__":
    raise SystemExit(main())
