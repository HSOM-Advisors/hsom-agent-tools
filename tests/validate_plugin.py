"""Automated validation suite for the HSOM Agent Tools Antigravity plugin.

Runs nine zero-dependency integrity, public-hygiene, and Python-standards checks
enforcing the repository contracts documented in `tests/README.md`.

Remarks:
    Designed as a Tier 0 stdlib-only validator runnable locally and in CI.
See Also:
    tests/README.md for Business Process Flow, Sequence, Component, and Class diagrams.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys

ALLOWED_MANIFEST_KEYS: frozenset[str] = frozenset({
    "name", "displayName", "version", "description", "logo",
    "author", "homepage", "repository", "suggestedPrompts", "disabled",
})
"""Documented top-level keys accepted by Antigravity's `plugin.json` loader."""

EXTERNAL_PREFIXES: tuple[str, ...] = (
    "http://", "https://", "#", "mailto:", "customization://", "file://",
)
"""URI schemes ignored when validating local relative Markdown links."""

REQUIRED_DIAGRAM_KINDS: tuple[str, ...] = (
    "flowchart", "sequenceDiagram", "classDiagram",
)
"""Mermaid diagram keywords required in every module technical `README.md`."""

LINK_PATTERN: re.Pattern[str] = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
"""Regex extracting link targets from Markdown `[label](target)` syntax."""

MERMAID_BLOCK_PATTERN: re.Pattern[str] = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL)
"""Regex extracting fenced Mermaid diagram blocks from Markdown text."""

FENCE_PATTERN: re.Pattern[str] = re.compile(r"```.*?```", re.DOTALL)
"""Regex stripping fenced code blocks before scanning Markdown links."""

INLINE_CODE_PATTERN: re.Pattern[str] = re.compile(r"`[^`]+`")
"""Regex stripping inline backtick code spans before scanning Markdown links."""

FRONTMATTER_PATTERN: re.Pattern[str] = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
"""Regex capturing YAML frontmatter blocks at the top of `SKILL.md` files."""

UPPER_CONST_PATTERN: re.Pattern[str] = re.compile(r"^[A-Z][A-Z0-9_]*$")
"""Regex identifying module-level `UPPER_CASE` constants requiring docstrings."""

IGNORED_DIRS: frozenset[str] = frozenset({".git", "__pycache__", "dist"})
"""Directory names skipped when enumerating repository source and text files."""

CROSS_AGENT_MANIFESTS: tuple[str, ...] = (
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".cursor-plugin/plugin.json",
    "gemini-extension.json",
)
"""Companion cross-agent manifest paths validated for name, version, and local path parity."""

ROOT_RULE_FILES: tuple[str, ...] = ("AGENTS.md", "GEMINI.md")
"""Root-level rule files forbidden so `agy plugin validate --strict` stays warning-free."""

MIN_GUARDRAIL_SCENARIOS: int = 3
"""Minimum number of end-to-end `rule_guardrail` scenarios required in `tests/evals/scenarios.json`."""

BINARY_SUFFIXES: frozenset[str] = frozenset({".pyc", ".png", ".jpg", ".jpeg", ".webp"})
"""File extensions skipped during UTF-8 Public-Hygiene regex scans."""

LOOP_NODE_TYPES: tuple[type[ast.AST], ...] = (
    ast.For, ast.AsyncFor, ast.While, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp,
)
"""AST node types counted toward HSOM's maximum nested loop/comprehension depth."""


@dataclass(frozen=True)
class HygieneRule:
    """Single regex rule prohibiting private or local data in public commits.

    Attributes:
        label: Human-readable category name printed when a violation occurs.
        pattern: Regular expression matched case-insensitively against file text.
    Remarks:
        Patterns are constructed via concatenation in `build_hygiene_rules`.
    See Also:
        tests/README.md — Check #8 (`validate_public_hygiene`).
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
        max_line_length: Maximum characters allowed per line in Python files.
        max_fn_lines: Maximum executable lines per Python function (excluding docstrings).
        max_pos_args: Maximum positional parameters per Python function (excluding `self`/`cls`).
        max_loop_depth: Maximum nested loop or comprehension depth per Python function.
        hygiene_rules: Public-Hygiene regex rules scanned across committed text files.
    Remarks:
        Passed unchanged into every validator to keep checks pure and deterministic.
    See Also:
        tests/README.md — Class / Data Model Diagram.
    """

    repo_root: Path
    max_rules_bytes: int = 24000
    max_readme_lines: int = 150
    min_diagrams: int = 4
    max_line_length: int = 120
    max_fn_lines: int = 20
    max_pos_args: int = 3
    max_loop_depth: int = 2
    hygiene_rules: tuple[HygieneRule, ...] = ()


@dataclass(frozen=True)
class CheckResult:
    """Outcome of one named validation check.

    Attributes:
        name: Short display name of the executed check.
        passed: True when zero errors were detected.
        detail: Concise quantitative summary for passing or failing output.
        errors: Tuple of actionable error messages when `passed` is False.
    Remarks:
        Returned by every `validate_*` function for uniform CLI reporting.
    See Also:
        tests/README.md — Sequence Diagram.
    """

    name: str
    passed: bool
    detail: str
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class ValidationReport:
    """Aggregate report emitted after all nine checks complete.

    Attributes:
        results: Ordered tuple of individual check outcomes.
    Remarks:
        Drives process exit code (`0` when valid, `1` when any check fails).
    See Also:
        tests/README.md — Class / Data Model Diagram.
    """

    results: tuple[CheckResult, ...]

    def is_valid(self) -> bool:
        """Check whether every executed validation check passed with zero errors.

        Returns:
            True only when every `CheckResult` in `results` has `passed == True`.
        """
        return all(item.passed for item in self.results)


@dataclass(frozen=True)
class ManifestTarget:
    """Resolved target and canonical metadata for one cross-agent manifest check.

    Attributes:
        repo_root: Resolved repository root path containing the manifest file.
        rel_path: Repository-relative path to the companion manifest JSON.
        expected_name: Canonical plugin `name` declared in `plugin.json`.
        expected_version: Canonical plugin `version` declared in `plugin.json`.
    Remarks:
        Replaces positional tuple bundles across manifest validation helpers.
    See Also:
        tests/README.md — Check #8 (`validate_cross_agent_manifests`).
    """

    repo_root: Path
    rel_path: str
    expected_name: str
    expected_version: str


@dataclass(frozen=True)
class FunctionAuditContext:
    """Shared file label and active thresholds for auditing one Python function.

    Attributes:
        label: Relative file path or synthetic name printed in violation messages.
        config: Active `ValidationConfig` supplying clean-code thresholds.
    Remarks:
        Replaces a positional `(label, config)` tuple argument bundle.
    See Also:
        tests/README.md — Check #11 (`validate_python_standards`).
    """

    label: str
    config: ValidationConfig


def build_hygiene_rules() -> tuple[HygieneRule, ...]:
    """Assemble forbidden patterns via concatenation to avoid self-matching.

    Returns:
        Tuple of `HygieneRule` entries enforced by the Public-Hygiene Gate.
    Remarks:
        Splitting literal tokens prevents Check #8 from flagging this validator file.
    See Also:
        tests/README.md — Check #8 (`validate_public_hygiene`).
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
        repo_root: Filesystem path to the plugin repository root.
    Returns:
        Populated `ValidationConfig` with default thresholds and hygiene rules.
    """
    return ValidationConfig(repo_root=repo_root.resolve(), hygiene_rules=build_hygiene_rules())


def make_result(name: str, detail: str, errors: list[str]) -> CheckResult:
    """Wrap raw validation errors into an immutable `CheckResult`.

    Args:
        name: Human-readable display name of the check.
        detail: Concise metric summary describing what was inspected.
        errors: Actionable failure messages; empty list marks the check passed.
    Returns:
        Immutable `CheckResult` instance ready for aggregation.
    """
    return CheckResult(name=name, passed=not errors, detail=detail, errors=tuple(errors))


def validate_manifest(config: ValidationConfig) -> CheckResult:
    """Verify `plugin.json` parses cleanly with documented keys and logo asset.

    Args:
        config: Active validation configuration pointing at the repository root.
    Returns:
        Check outcome for the plugin manifest schema and logo path.
    Remarks:
        Unknown top-level keys are silently ignored by Antigravity and rejected here.
    See Also:
        tests/README.md — Check #1 (`validate_manifest`).
    """
    path = config.repo_root / "plugin.json"
    if not path.is_file():
        return make_result("Manifest", "missing plugin.json", ["plugin.json not found"])
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = _check_manifest_data(config.repo_root, data)
    return make_result("Manifest", f"name={data.get('name', '?')}", errors)


def _check_manifest_data(repo_root: Path, data: object) -> list[str]:
    """Validate parsed manifest dictionary shape, allowed keys, and logo asset.

    Args:
        repo_root: Resolved repository root used to verify the relative logo path.
        data: Deserialized JSON payload read from `plugin.json`.
    Returns:
        List of validation error messages; empty when the manifest is valid.
    """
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
    """Verify `rules/AGENTS.md` stays under the byte cap with no YAML frontmatter.

    Args:
        config: Active validation configuration containing `max_rules_bytes`.
    Returns:
        Check outcome reporting byte size against the configured ceiling.
    Remarks:
        Always-on plugin rules are truncated or demoted when exceeding 24,000 bytes.
    See Also:
        tests/README.md — Check #2 (`validate_rules_file`).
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
        config: Active validation configuration containing `max_readme_lines`.
    Returns:
        Check outcome reporting line count against the executive index target.
    Remarks:
        Prevents root README bloat so agents load only the Dependency Matrix up front.
    See Also:
        tests/README.md — Check #3 (`validate_root_readme`).
    """
    path = config.repo_root / "README.md"
    if not path.is_file():
        return make_result("Root README", "missing", ["README.md not found"])
    count = len(path.read_text(encoding="utf-8").splitlines())
    errors = [] if count <= config.max_readme_lines else [f"{count} lines > {config.max_readme_lines}"]
    return make_result("Root README", f"{count} / {config.max_readme_lines} lines", errors)


def _extract_frontmatter(text: str) -> dict[str, str]:
    """Parse minimal `name` and `description` values from YAML frontmatter.

    Args:
        text: Raw Markdown contents of a `SKILL.md` file.
    Returns:
        Dictionary containing matched `name` and/or `description` fields; empty if absent.
    """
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
    """Verify one skill directory has matching frontmatter and a co-located README.

    Args:
        skill_dir: Path to an individual directory inside `skills/`.
    Returns:
        List of error messages discovered inside that skill directory.
    """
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
        config: Active validation configuration pointing at the repository root.
    Returns:
        Check outcome across all directories under `skills/`.
    Remarks:
        Ensures progressive-disclosure metadata matches folder identifiers cleanly.
    See Also:
        tests/README.md — Check #4 (`validate_skills`).
    """
    skills_root = config.repo_root / "skills"
    if not skills_root.is_dir():
        return make_result("Skills", "missing skills/", ["skills/ directory not found"])
    dirs = sorted(p for p in skills_root.iterdir() if p.is_dir())
    errors = [err for skill_dir in dirs for err in _check_single_skill(skill_dir)]
    return make_result("Skills", f"{len(dirs)} skills checked", errors)


def _technical_readme_paths(repo_root: Path) -> tuple[Path, ...]:
    """Collect module README paths governed by the 4-diagram documentation contract.

    Args:
        repo_root: Resolved repository root path.
    Returns:
        Ordered tuple covering `rules/`, every skill, and `tests/` READMEs.
    """
    skill_readmes = sorted((repo_root / "skills").glob("*/README.md"))
    return (
        repo_root / "rules" / "README.md",
        *skill_readmes,
        repo_root / "scripts" / "README.md",
        repo_root / "tests" / "README.md",
        repo_root / "tests" / "evals" / "README.md",
    )


def _check_readme_diagrams(repo_root: Path, path: Path, min_diagrams: int) -> list[str]:
    """Validate Mermaid block count and required diagram kinds in one README file.

    Args:
        repo_root: Resolved repository root used to format relative error labels.
        path: Absolute path to the module `README.md` under audit.
        min_diagrams: Minimum number of fenced `mermaid` blocks required.
    Returns:
        List of missing-file, count, or missing-diagram-type errors.
    """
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
        config: Active validation configuration containing `min_diagrams`.
    Returns:
        Check outcome across `rules/`, `skills/*`, and `tests/` READMEs.
    Remarks:
        Enforces HSOM's ISO/BPMN Business Flow, Sequence, Component, and Class specs.
    See Also:
        tests/README.md — Check #5 (`validate_technical_readmes`).
    """
    paths = _technical_readme_paths(config.repo_root)
    errors = [err for p in paths for err in _check_readme_diagrams(config.repo_root, p, config.min_diagrams)]
    return make_result("Technical READMEs", f"{len(paths)} files checked", errors)


def _extract_relative_targets(text: str) -> list[str]:
    """Extract local relative link targets from Markdown excluding code spans.

    Args:
        text: Raw Markdown text read from a repository document.
    Returns:
        List of non-empty relative link paths stripped of URL `#fragment` suffixes.
    """
    stripped = INLINE_CODE_PATTERN.sub("", FENCE_PATTERN.sub("", text))
    targets = LINK_PATTERN.findall(stripped)
    return [t.split("#", 1)[0] for t in targets if not t.startswith(EXTERNAL_PREFIXES) and t.split("#", 1)[0]]


def _check_file_links(repo_root: Path, md_file: Path) -> tuple[int, list[str]]:
    """Resolve every relative Markdown link inside a single file.

    Args:
        repo_root: Resolved repository root used to format relative error labels.
        md_file: Path to the Markdown document whose links are checked.
    Returns:
        Pair of `(links_checked_count, broken_link_error_messages)`.
    """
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
        config: Active validation configuration pointing at the repository root.
    Returns:
        Check outcome reporting total relative links scanned.
    Remarks:
        Prevents broken traceability chains across root README, docs, and modules.
    See Also:
        tests/README.md — Check #6 (`validate_relative_links`).
    """
    md_files = sorted(p for p in config.repo_root.rglob("*.md") if not p.is_symlink() and ".git" not in p.parts)
    results = [_check_file_links(config.repo_root, path) for path in md_files]
    total = sum(count for count, _ in results)
    errors = [err for _, errs in results for err in errs]
    return make_result("Relative Links", f"{total} links checked", errors)


def validate_no_root_rule_files(config: ValidationConfig) -> CheckResult:
    """Verify root `AGENTS.md` and `GEMINI.md` are absent for strict validation.

    Args:
        config: Active validation configuration pointing at the repository root.
    Returns:
        Check outcome confirming strict Antigravity packaging stays warning-free.
    Remarks:
        Antigravity loads plugin rules solely from `rules/`; root files emit warnings.
    See Also:
        tests/README.md — Check #7 (`validate_no_root_rule_files`).
    """
    present = [name for name in ROOT_RULE_FILES if (config.repo_root / name).exists()
               or (config.repo_root / name).is_symlink()]
    errors = [f"{name}: remove from repo root (use rules/AGENTS.md)" for name in present]
    return make_result("Clean Repo Root", "no root AGENTS.md/GEMINI.md", errors)


def _load_json_dict(path: Path) -> tuple[dict[str, object] | None, str]:
    """Read a JSON object from `path`, returning an error string if invalid.

    Args:
        path: Absolute filesystem path to the JSON file.
    Returns:
        Tuple of `(parsed_dict_or_none, error_message)`.
    """
    if not path.is_file():
        return None, f"{path.name}: file not found"
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return None, f"{path.name}: root must be a JSON object"
    return data, ""


def _check_manifest_path_field(repo_root: Path, label: str, target: object) -> list[str]:
    """Verify a manifest relative path field resolves inside the repository.

    Args:
        repo_root: Resolved repository root path.
        label: Diagnostic label identifying the manifest and field name.
        target: Candidate relative path string extracted from manifest JSON.
    Returns:
        List containing an error message if `target` is missing on disk.
    """
    if not isinstance(target, str) or not target.strip():
        return [f"{label}: expected non-empty path string"]
    if not (repo_root / target).resolve().exists():
        return [f"{label}: missing path '{target}'"]
    return []


def _check_single_companion(target: ManifestTarget) -> list[str]:
    """Check name, version, and path fields for one cross-agent manifest file.

    Args:
        target: Immutable `ManifestTarget` carrying path and expected metadata.
    Returns:
        List of parity or path validation errors for this manifest.
    """
    data, err = _load_json_dict(target.repo_root / target.rel_path)
    if err or data is None:
        return [f"{target.rel_path}: {err}"]
    if target.rel_path.endswith("marketplace.json"):
        return _check_marketplace_manifest(target, data)
    return _check_plugin_companion(target, data)


def _check_marketplace_manifest(target: ManifestTarget, data: dict[str, object]) -> list[str]:
    """Validate Claude marketplace catalog plugin entry name and source path.

    Args:
        target: Immutable `ManifestTarget` carrying path and expected plugin name.
        data: Parsed JSON dictionary for `.claude-plugin/marketplace.json`.
    Returns:
        List of validation errors found in the marketplace manifest.
    """
    plugins = data.get("plugins")
    if not isinstance(plugins, list) or not plugins or not isinstance(plugins[0], dict):
        return [f"{target.rel_path}: plugins[0] entry missing"]
    entry = plugins[0]
    errors = [] if entry.get("name") == target.expected_name else [f"{target.rel_path}: name mismatch"]
    return errors + _check_manifest_path_field(target.repo_root, f"{target.rel_path}:source", entry.get("source"))


def _check_plugin_companion(target: ManifestTarget, data: dict[str, object]) -> list[str]:
    """Validate non-marketplace companion manifest name, version, and paths.

    Args:
        target: Immutable `ManifestTarget` carrying path and expected name/version.
        data: Parsed JSON dictionary of the companion manifest.
    Returns:
        List of parity or path validation errors.
    """
    errors: list[str] = []
    if data.get("name") != target.expected_name:
        errors.append(f"{target.rel_path}: name '{data.get('name')}' != '{target.expected_name}'")
    if data.get("version") != target.expected_version:
        errors.append(f"{target.rel_path}: version '{data.get('version')}' != '{target.expected_version}'")
    for field in ("skills", "logo", "contextFileName"):
        if field in data:
            errors.extend(_check_manifest_path_field(target.repo_root, f"{target.rel_path}:{field}", data[field]))
    return errors


def validate_cross_agent_manifests(config: ValidationConfig) -> CheckResult:
    """Verify Claude, Cursor, and Gemini CLI manifests stay synced with `plugin.json`.

    Args:
        config: Active validation configuration pointing at the repository root.
    Returns:
        Check outcome across all companion manifests in `CROSS_AGENT_MANIFESTS`.
    Remarks:
        Prevents silent version drift across cross-agent distribution targets.
    See Also:
        tests/README.md — Check #8 (`validate_cross_agent_manifests`).
    """
    base, err = _load_json_dict(config.repo_root / "plugin.json")
    if err or base is None:
        return make_result("Cross-Agent Manifests", "base plugin.json invalid", [err or "invalid"])
    exp_name, exp_ver = str(base.get("name", "")), str(base.get("version", ""))
    errors = [
        item for rel_path in CROSS_AGENT_MANIFESTS
        for item in _check_single_companion(ManifestTarget(config.repo_root, rel_path, exp_name, exp_ver))
    ]
    return make_result("Cross-Agent Manifests", f"{len(CROSS_AGENT_MANIFESTS)} manifests checked", errors)


def _extract_grader_keys(graders_path: Path) -> set[str]:
    """Read `GRADER_REGISTRY` keys from `graders.py` via AST without importing it.

    Args:
        graders_path: Path to `tests/evals/graders.py`.
    Returns:
        Set of registered grader kind string literals.
    """
    tree = ast.parse(graders_path.read_text(encoding="utf-8"), filename=str(graders_path))
    for stmt in tree.body:
        if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            if stmt.target.id == "GRADER_REGISTRY" and isinstance(stmt.value, ast.Dict):
                return {k.value for k in stmt.value.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)}
    return set()


def _unknown_graders(raw: dict[str, object], known_graders: set[str]) -> list[str]:
    """Return error strings for any unregistered grader declared on a scenario.

    Args:
        raw: Parsed JSON scenario dictionary.
        known_graders: Set of grader keys registered in `GRADER_REGISTRY`.
    Returns:
        List containing one error string if unknown grader kinds are present.
    """
    graders = raw.get("graders", [])
    items = graders if isinstance(graders, list) else []
    unknown = [str(g.get("kind")) for g in items if isinstance(g, dict) and str(g.get("kind")) not in known_graders]
    return [f"{raw.get('id', '?')}: unknown grader(s) {unknown}"] if unknown else []


def _check_eval_scenarios(
    scenarios: list[object], skill_names: set[str], known_graders: set[str],
) -> list[str]:
    """Validate 1:1 skill coverage, guardrail count, and grader registration.

    Args:
        scenarios: Parsed scenario list from `tests/evals/scenarios.json`.
        skill_names: Set of directory names discovered under `skills/`.
        known_graders: Set of grader keys extracted from `tests/evals/graders.py`.
    Returns:
        List of coverage, guardrail, or unknown-grader errors.
    """
    dicts = [raw for raw in scenarios if isinstance(raw, dict)]
    covered = {str(raw.get("target_capability", "")) for raw in dicts if raw.get("category") == "skill"}
    guardrails = sum(1 for raw in dicts if raw.get("category") == "rule_guardrail")
    errors = [err for raw in dicts for err in _unknown_graders(raw, known_graders)]
    missing = sorted(skill_names - covered)
    if missing:
        errors.append(f"skills missing eval scenario: {missing}")
    if guardrails < MIN_GUARDRAIL_SCENARIOS:
        errors.append(f"rule_guardrail scenarios {guardrails} < {MIN_GUARDRAIL_SCENARIOS}")
    return errors


def validate_eval_coverage(config: ValidationConfig) -> CheckResult:
    """Verify every skill has a Golden Eval scenario and valid registered graders.

    Args:
        config: Active validation configuration pointing at the repository root.
    Returns:
        Check outcome for `tests/evals/scenarios.json` coverage invariants.
    Remarks:
        Gives contributors an objective CI check whenever a new skill is added.
    See Also:
        tests/README.md — Check #9 (`validate_eval_coverage`).
    """
    scen_path = config.repo_root / "tests" / "evals" / "scenarios.json"
    graders_path = config.repo_root / "tests" / "evals" / "graders.py"
    payload, err = _load_json_dict(scen_path)
    if err or payload is None or not graders_path.is_file():
        return make_result("Eval Coverage", "missing eval files", [err or "graders.py not found"])
    scenarios = payload.get("scenarios")
    if not isinstance(scenarios, list):
        return make_result("Eval Coverage", "invalid scenarios", ["scenarios must be a JSON list"])
    skills_root = config.repo_root / "skills"
    skill_names = {p.name for p in skills_root.iterdir() if p.is_dir()} if skills_root.is_dir() else set()
    known = _extract_grader_keys(graders_path)
    errors = _check_eval_scenarios(scenarios, skill_names, known)
    return make_result("Eval Coverage", f"{len(scenarios)} scenarios ({len(skill_names)} skills)", errors)


def _iter_scannable_files(repo_root: Path) -> list[Path]:
    """Return all non-symlink files outside ignored repository metadata dirs.

    Args:
        repo_root: Resolved repository root path to traverse.
    Returns:
        Sorted list of regular file paths eligible for text and hygiene scanning.
    """
    return sorted(
        p for p in repo_root.rglob("*")
        if p.is_file() and not p.is_symlink() and not (IGNORED_DIRS & set(p.parts))
    )


def _scan_file_hygiene(repo_root: Path, path: Path, rules: tuple[HygieneRule, ...]) -> list[str]:
    """Scan a single UTF-8 file against configured Public-Hygiene regex rules.

    Args:
        repo_root: Resolved repository root used to format relative error labels.
        path: File path to scan; binary suffixes are skipped.
        rules: Tuple of compiled-ready regex hygiene rules to evaluate.
    Returns:
        List of violation messages describing each matched forbidden category.
    """
    if path.suffix in BINARY_SUFFIXES:
        return []
    text = path.read_text(encoding="utf-8", errors="ignore")
    label = str(path.relative_to(repo_root))
    return [f"{label}: matched forbidden {r.label}" for r in rules if re.search(r.pattern, text, re.IGNORECASE)]


def validate_public_hygiene(config: ValidationConfig) -> CheckResult:
    """Scan public repository files for forbidden private emails, paths, or IDs.

    Args:
        config: Active validation configuration containing `hygiene_rules`.
    Returns:
        Check outcome for the Public-Hygiene Gate.
    Remarks:
        Acts as a safety net preventing accidental leakage of internal context.
    See Also:
        tests/README.md — Check #8 (`validate_public_hygiene`).
    """
    files = _iter_scannable_files(config.repo_root)
    errors = [err for p in files for err in _scan_file_hygiene(config.repo_root, p, config.hygiene_rules)]
    return make_result("Public Hygiene", f"{len(files)} files scanned", errors)


def _check_line_lengths(source: str, label: str, max_len: int) -> list[str]:
    """Verify no source line exceeds HSOM's horizontal character ceiling.

    Args:
        source: Raw UTF-8 source text of a Python file.
        label: Relative file path label used in error messages.
        max_len: Strict maximum allowed characters per line.
    Returns:
        List of errors naming every line exceeding `max_len`.
    """
    return [
        f"{label}:{idx}: line length {len(line)} > {max_len}"
        for idx, line in enumerate(source.splitlines(), start=1)
        if len(line) > max_len
    ]


def _const_name(stmt: ast.stmt) -> str | None:
    """Extract an `UPPER_CASE` constant name from a top-level assignment node.

    Args:
        stmt: Top-level AST statement from a Python module body.
    Returns:
        Matching `UPPER_CASE` identifier string, or `None` when not a constant.
    """
    target: ast.AST | None = None
    if isinstance(stmt, ast.AnnAssign):
        target = stmt.target
    elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
        target = stmt.targets[0]
    if isinstance(target, ast.Name) and UPPER_CONST_PATTERN.match(target.id):
        return target.id
    return None


def _is_str_expr(stmt: ast.stmt) -> bool:
    """Return True when an AST statement is a bare string-literal docstring.

    Args:
        stmt: AST statement following a constant assignment.
    Returns:
        True when `stmt` represents a PEP 257 string-literal expression.
    """
    return isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str)


def _check_constant_docstrings(tree: ast.Module, label: str) -> list[str]:
    """Verify every top-level `UPPER_CASE` constant has a PEP 257 docstring.

    Args:
        tree: Parsed module AST containing top-level statements.
        label: Relative file path label used in error messages.
    Returns:
        List of errors for constants lacking an immediately following string literal.
    """
    errors: list[str] = []
    body = tree.body
    for idx, stmt in enumerate(body):
        name = _const_name(stmt)
        if name and (idx + 1 >= len(body) or not _is_str_expr(body[idx + 1])):
            errors.append(f"{label}:{stmt.lineno}: constant '{name}' missing PEP 257 docstring")
    return errors


def _check_class_docstrings(tree: ast.Module, label: str) -> list[str]:
    """Verify every class has a docstring covering each annotated field.

    Args:
        tree: Parsed module AST to walk for class definitions.
        label: Relative file path label used in error messages.
    Returns:
        List of errors for missing class docstrings or undocumented attributes.
    """
    errors: list[str] = []
    for node in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
        doc = ast.get_docstring(node) or ""
        if not doc:
            errors.append(f"{label}:{node.lineno}: class '{node.name}' missing docstring")
            continue
        fields = [s.target.id for s in node.body if isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name)]
        missing = [f for f in fields if not re.search(rf"^\s+{re.escape(f)}:", doc, re.MULTILINE)]
        if missing and "Attributes:" not in doc:
            errors.append(f"{label}:{node.lineno}: class '{node.name}' missing Attributes: section")
        errors.extend(f"{label}:{node.lineno}: class '{node.name}' undocumented field '{f}'" for f in missing)
    return errors


def _executable_line_count(node: ast.FunctionDef | ast.AsyncFunctionDef, lines: list[str]) -> int:
    """Count executable lines inside a function body excluding its docstring.

    Args:
        node: Parsed function or method AST node.
        lines: Source file lines indexed from 0.
    Returns:
        Number of non-blank, non-comment executable lines after the docstring.
    """
    first = node.body[0]
    start_stmt = node.body[1] if _is_str_expr(first) and len(node.body) > 1 else first
    if _is_str_expr(first) and len(node.body) == 1:
        return 0
    slice_lines = lines[start_stmt.lineno - 1 : node.end_lineno or start_stmt.lineno]
    return sum(1 for raw in slice_lines if raw.strip() and not raw.strip().startswith("#"))


def _max_loop_depth(node: ast.AST, depth: int = 0) -> int:
    """Compute maximum nesting depth of loops and comprehensions under a node.

    Args:
        node: AST subtree root to inspect recursively.
        depth: Current nesting depth accumulated from enclosing loops.
    Returns:
        Deepest nested loop/comprehension level encountered.
    """
    next_depth = depth + 1 if isinstance(node, LOOP_NODE_TYPES) else depth
    children = [_max_loop_depth(child, next_depth) for child in ast.iter_child_nodes(node)]
    return max([next_depth, *children])


def _has_direct_raise(node: ast.AST) -> bool:
    """Detect whether a function raises explicitly without entering nested defs.

    Args:
        node: AST node representing the function body to scan.
    Returns:
        True when an explicit `raise` statement exists inside this function scope.
    """
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(child, ast.Raise) or _has_direct_raise(child):
            return True
    return False


def _param_names(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """Extract all parameter names excluding leading `self` or `cls`.

    Args:
        node: Parsed function or method AST node.
    Returns:
        Ordered list of parameter identifiers expected under `Args:`.
    """
    positional = [arg.arg for arg in node.args.posonlyargs + node.args.args]
    if positional and positional[0] in ("self", "cls"):
        positional = positional[1:]
    extras = [arg.arg for arg in node.args.kwonlyargs]
    if node.args.vararg:
        extras.append(node.args.vararg.arg)
    if node.args.kwarg:
        extras.append(node.args.kwarg.arg)
    return positional + extras


def _positional_count(node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """Count positional parameters excluding leading `self` or `cls`.

    Args:
        node: Parsed function or method AST node.
    Returns:
        Number of positional arguments checked against `max_pos_args`.
    """
    positional = [arg.arg for arg in node.args.posonlyargs + node.args.args]
    return len(positional[1:]) if positional and positional[0] in ("self", "cls") else len(positional)


def _has_return_value(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Determine whether a function's return annotation describes a non-`None` value.

    Args:
        node: Parsed function or method AST node.
    Returns:
        True when the return annotation is present and not `None`.
    """
    ret = node.returns
    if ret is None:
        return False
    if isinstance(ret, ast.Constant) and ret.value in (None, "None"):
        return False
    return True


def _check_fn_docstring(node: ast.FunctionDef | ast.AsyncFunctionDef, prefix: str) -> list[str]:
    """Audit Google-style `Args:`, `Returns:`, and `Raises:` docstring sections.

    Args:
        node: Parsed function or method AST node.
        prefix: Formatted `<file>:<line>: function '<name>'` error prefix.
    Returns:
        List of docstring parity violations discovered on `node`.
    """
    doc = ast.get_docstring(node) or ""
    if not doc:
        return [f"{prefix} missing PEP 257 docstring"]
    errors: list[str] = []
    params = _param_names(node)
    if params and "Args:" not in doc:
        errors.append(f"{prefix} missing Args: section")
    errors.extend(
        f"{prefix} undocumented arg '{p}'"
        for p in params
        if not re.search(rf"^\s+{re.escape(p)}:", doc, re.M)
    )
    if _has_return_value(node) and "Returns:" not in doc:
        errors.append(f"{prefix} missing Returns: section")
    if _has_direct_raise(node) and "Raises:" not in doc:
        errors.append(f"{prefix} missing Raises: section")
    return errors


def _is_tuple_subscript(node: ast.AST) -> bool:
    """Return True when `node` represents a `tuple[...]` subscript annotation.

    Args:
        node: AST node to inspect.
    Returns:
        True when `node` is a `Subscript` targeting the bare name `tuple`.
    """
    return isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "tuple"


def _is_homogeneous_tuple(elts: list[ast.expr]) -> bool:
    """Return True when tuple slice elements match `tuple[T, ...]`.

    Args:
        elts: List of slice element AST expressions from a `tuple[...]` annotation.
    Returns:
        True when there are exactly two elements ending with an ellipsis literal.
    """
    return len(elts) == 2 and isinstance(elts[1], ast.Constant) and elts[1].value is Ellipsis


def _tuple_violation(node: ast.Subscript, label: str) -> str | None:
    """Check one `tuple[...]` AST subscript for complex positional usage.

    Args:
        node: Subscript AST node targeting `tuple`.
        label: Relative file path label used in error messages.
    Returns:
        Actionable violation string, or `None` when the tuple annotation is idiomatic.
    """
    elts = list(node.slice.elts) if isinstance(node.slice, ast.Tuple) else [node.slice]
    if _is_homogeneous_tuple(elts):
        inner = elts[0]
        if isinstance(inner, ast.Subscript) and _is_tuple_subscript(inner):
            inner_elts = list(inner.slice.elts) if isinstance(inner.slice, ast.Tuple) else [inner.slice]
            if not _is_homogeneous_tuple(inner_elts):
                return f"{label}:{node.lineno}: nested fixed-length tuple; use @dataclass(frozen=True)"
        return None
    if len(elts) >= 3:
        return (
            f"{label}:{node.lineno}: fixed-length tuple has {len(elts)} elements "
            "(max 2); use @dataclass(frozen=True)"
        )
    if any(_is_tuple_subscript(elt) for elt in elts):
        return f"{label}:{node.lineno}: nested tuple annotation; use @dataclass(frozen=True)"
    return None


def _check_complex_tuples(tree: ast.Module, label: str) -> list[str]:
    """Flag fixed-length tuples with 3+ elements or nested tuple annotations.

    Args:
        tree: Parsed module AST to walk for `tuple[...]` subscript nodes.
        label: Relative file path label used in violation messages.
    Returns:
        List of tuple-readability violations found in `tree`.
    """
    violations = [
        _tuple_violation(node, label)
        for node in ast.walk(tree)
        if isinstance(node, ast.Subscript) and _is_tuple_subscript(node)
    ]
    return [msg for msg in violations if msg is not None]


def _check_single_function(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    lines: list[str],
    context: FunctionAuditContext,
) -> list[str]:
    """Audit clean-code limits, typing, and docstring parity on one function.

    Args:
        node: Parsed function or method AST node.
        lines: Source file lines used to measure executable line count.
        context: Immutable `FunctionAuditContext` with label and thresholds.
    Returns:
        List of clean-code and docstring violations on this function.
    """
    prefix = f"{context.label}:{node.lineno}: function '{node.name}'"
    exec_lines = _executable_line_count(node, lines)
    errors = _check_fn_docstring(node, prefix)
    if node.returns is None:
        errors.append(f"{prefix} missing return type annotation")
    if exec_lines > context.config.max_fn_lines:
        errors.append(f"{prefix} has {exec_lines} executable lines (max {context.config.max_fn_lines})")
    if _positional_count(node) > context.config.max_pos_args:
        errors.append(f"{prefix} exceeds {context.config.max_pos_args} positional args")
    if _max_loop_depth(node) > context.config.max_loop_depth:
        errors.append(f"{prefix} exceeds loop depth {context.config.max_loop_depth}")
    return errors


def audit_python_source(source: str, label: str, config: ValidationConfig) -> list[str]:
    """Audit a single Python source string against HSOM clean-code & docstring rules.

    Args:
        source: Raw UTF-8 Python module source text to parse and inspect.
        label: Relative file path or synthetic name printed in violation messages.
        config: Active validation configuration holding clean-code thresholds.
    Returns:
        List of actionable violation strings; empty when fully compliant.
    Remarks:
        Exposed as a pure helper so CI and unit tests can audit synthetic source strings.
    See Also:
        tests/README.md — Check #11 (`validate_python_standards`).
    """
    tree = ast.parse(source, filename=label)
    lines = source.splitlines()
    errors = _check_line_lengths(source, label, config.max_line_length)
    if not ast.get_docstring(tree):
        errors.append(f"{label}:1: missing module docstring")
    errors.extend(_check_constant_docstrings(tree, label))
    errors.extend(_check_class_docstrings(tree, label))
    errors.extend(_check_complex_tuples(tree, label))
    context = FunctionAuditContext(label=label, config=config)
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for fn in funcs:
        errors.extend(_check_single_function(fn, lines, context))
    return errors


def validate_python_standards(config: ValidationConfig) -> CheckResult:
    """Audit every Python file for clean-code limits and JS/TS docstring parity.

    Args:
        config: Active validation configuration containing thresholds and `repo_root`.
    Returns:
        Check outcome reporting how many Python files passed AST verification.
    Remarks:
        Self-enforces HSOM's 20-executable-line limit and full PEP 257 docstrings.
    See Also:
        tests/README.md — Check #9 (`validate_python_standards`).
    """
    py_files = [p for p in _iter_scannable_files(config.repo_root) if p.suffix == ".py"]
    errors = [
        err for path in py_files
        for err in audit_python_source(
            path.read_text(encoding="utf-8"), str(path.relative_to(config.repo_root)), config,
        )
    ]
    return make_result("Python Standards", f"{len(py_files)} files audited", errors)


def run_all_checks(config: ValidationConfig) -> ValidationReport:
    """Execute all eleven validation checks and return an aggregate report.

    Args:
        config: Active validation configuration passed into each check function.
    Returns:
        Immutable `ValidationReport` summarizing all eleven check outcomes.
    Remarks:
        Central dispatch registry invoked by `main()`.
    See Also:
        tests/README.md — Sequence Diagram.
    """
    validators = (
        validate_manifest, validate_rules_file, validate_root_readme, validate_skills,
        validate_technical_readmes, validate_relative_links, validate_no_root_rule_files,
        validate_cross_agent_manifests, validate_eval_coverage,
        validate_public_hygiene, validate_python_standards,
    )
    return ValidationReport(results=tuple(fn(config) for fn in validators))


def _format_report(report: ValidationReport) -> str:
    """Render check results into readable stdout summary lines.

    Args:
        report: Completed `ValidationReport` containing ordered check outcomes.
    Returns:
        Multi-line human-readable status report with indented failure details.
    """
    lines: list[str] = []
    for item in report.results:
        status = "PASS" if item.passed else "FAIL"
        lines.append(f"[{status}] {item.name}: {item.detail}")
        lines.extend(f"       - {err}" for err in item.errors)
    return "\n".join(lines)


def main() -> int:
    """Run the validation suite against the repository root and return exit code.

    Returns:
        `0` when all nine checks pass, `1` when any check fails.
    Remarks:
        CLI entrypoint invoked locally and from `.github/workflows/validate.yml`.
    See Also:
        tests/README.md — Business Process Flow.
    """
    config = build_default_config(Path(__file__).resolve().parent.parent)
    report = run_all_checks(config)
    print(_format_report(report))
    return 0 if report.is_valid() else 1


if __name__ == "__main__":
    raise SystemExit(main())
