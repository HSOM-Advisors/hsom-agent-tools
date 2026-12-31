"""CLI runner for HSOM Agent Tools lightweight BYOK Golden Evals.

Defaults to `--dry-run` (Tier 0, zero credits) to validate `scenarios.json` and
execute grader pass/fail self-tests. Passing `--runner agy` runs selected
scenarios via headless `agy -p` inside an isolated temporary workspace.

Remarks:
    Uses Python 3 standard library only (`MPL-2.0`).
See Also:
    tests/evals/README.md for Credit-Tuning Playbook and 4 Mermaid diagrams.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile

EVALS_DIR: Path = Path(__file__).resolve().parent
"""Directory containing `scenarios.json`, `graders.py`, and this runner."""

if str(EVALS_DIR) not in sys.path:
    sys.path.insert(0, str(EVALS_DIR))

from graders import (  # noqa: E402
    GRADER_REGISTRY,
    EvalScenario,
    GraderOutcome,
    GraderSpec,
    ScenarioResult,
    evaluate_scenario,
    run_self_tests,
)

DEFAULT_SCENARIOS_PATH: Path = EVALS_DIR / "scenarios.json"
"""Default JSON catalog defining holistic behavioral evaluation scenarios."""

RESULTS_DIR: Path = EVALS_DIR / "results"
"""Git-ignored directory storing timestamped JSON reports from live runs."""


@dataclass(frozen=True)
class RunOptions:
    """Immutable runtime options parsed for one eval runner invocation.

    Attributes:
        scenarios_path: Path to the `scenarios.json` scenario catalog file.
        runner: Execution mode (`dry-run` or `agy`).
        scenario_filter: Optional exact `scenario_id` filter to reduce credits.
        capability_filter: Optional `target_capability` filter for targeted checks.
        effort: Reasoning effort forwarded to `agy --effort` in live mode.
        model: Optional model name forwarded to `agy --model` in live mode.
        timeout_seconds: Per-scenario timeout passed to `agy --print-timeout`.
    Remarks:
        Encapsulates CLI flags cleanly to respect the 3-positional-arg ceiling.
    See Also:
        tests/evals/README.md — Credit-Tuning Playbook.
    """

    scenarios_path: Path
    runner: str
    scenario_filter: str
    capability_filter: str
    effort: str
    model: str
    timeout_seconds: int


def _parse_scenario(raw: dict[str, object]) -> EvalScenario:
    """Deserialize one scenario object from `scenarios.json`.

    Args:
        raw: JSON object describing a single evaluation scenario.
    Returns:
        Immutable `EvalScenario` instance with typed `GraderSpec` entries.
    """
    raw_graders = raw.get("graders", [])
    specs = tuple(
        GraderSpec(kind=str(item["kind"]), params=dict(item.get("params", {})))
        for item in (raw_graders if isinstance(raw_graders, list) else [])
    )
    return EvalScenario(
        scenario_id=str(raw["id"]),
        target_capability=str(raw["target_capability"]),
        category=str(raw["category"]),
        credit_budget=str(raw.get("credit_budget", "low")),
        fixture_note=str(raw.get("fixture_note", "")),
        prompt=str(raw["prompt"]),
        graders=specs,
    )


def load_scenarios(path: Path) -> tuple[EvalScenario, ...]:
    """Load and structurally validate all scenarios from a JSON catalog.

    Args:
        path: Filesystem path to `scenarios.json`.
    Returns:
        Ordered tuple of validated `EvalScenario` objects.
    Raises:
        ValueError: If schema fields are missing or any grader kind is unknown.
    Remarks:
        Ensures broken scenario specs fail immediately before invoking any LLM.
    See Also:
        tests/evals/README.md — Business Process Flow.
    """
    payload = json.loads(path.read_text(encoding="utf-8"))
    entries = payload.get("scenarios")
    if not isinstance(entries, list) or not entries:
        raise ValueError("scenarios.json must define a non-empty 'scenarios' list")
    scenarios = tuple(_parse_scenario(item) for item in entries)
    for item in scenarios:
        unknown = [spec.kind for spec in item.graders if spec.kind not in GRADER_REGISTRY]
        if unknown:
            raise ValueError(f"{item.scenario_id}: unknown grader(s) {unknown}")
    return scenarios


def filter_scenarios(scenarios: tuple[EvalScenario, ...], options: RunOptions) -> tuple[EvalScenario, ...]:
    """Filter scenarios by optional ID or capability selector.

    Args:
        scenarios: Full loaded tuple of evaluation scenarios.
        options: Runtime options carrying optional filter strings.
    Returns:
        Subset tuple matching configured filters.
    Raises:
        ValueError: If filters match zero scenarios.
    """
    selected = tuple(
        item for item in scenarios
        if (not options.scenario_filter or item.scenario_id == options.scenario_filter)
        and (not options.capability_filter or item.target_capability == options.capability_filter)
    )
    if not selected:
        raise ValueError("No eval scenarios matched the supplied filters")
    return selected


def _extract_response_text(stdout: str) -> str:
    """Extract assistant text from `agy --output-format json` output safely.

    Args:
        stdout: Raw stdout string returned by the headless `agy` subprocess.
    Returns:
        Extracted response text, falling back to raw stdout when not JSON.
    """
    try:
        parsed = json.loads(stdout)
    except json.JSONDecodeError:
        return stdout
    if isinstance(parsed, dict):
        for key in ("response", "text", "result", "content"):
            if isinstance(parsed.get(key), str):
                return parsed[key]
    return stdout


def _invoke_agy(scenario: EvalScenario, options: RunOptions) -> str:
    """Execute one scenario prompt via headless `agy -p` in a temp workspace.

    Args:
        scenario: Target `EvalScenario` supplying the prompt text.
        options: Live execution options (effort, model, timeout).
    Returns:
        Response text extracted from the `agy` invocation.
    """
    cmd = [
        "agy", "-p", scenario.prompt,
        "--output-format", "json",
        "--effort", options.effort,
        "--print-timeout", f"{options.timeout_seconds}s",
    ]
    if options.model:
        cmd.extend(["--model", options.model])
    with tempfile.TemporaryDirectory(prefix="hsom-eval-") as temp_dir:
        proc = subprocess.run(cmd, cwd=temp_dir, capture_output=True, text=True, check=False)
    return _extract_response_text(proc.stdout if proc.returncode == 0 else proc.stderr)


def _run_dry_mode(scenarios: tuple[EvalScenario, ...]) -> int:
    """Validate loaded scenarios and run deterministic grader self-tests.

    Args:
        scenarios: Filtered scenario tuple verified structurally.
    Returns:
        `0` when all self-tests pass, `1` when any self-test fails.
    """
    outcomes: list[GraderOutcome] = run_self_tests()
    print(f"[DRY-RUN] {len(scenarios)} scenario(s) validated; {len(outcomes)} grader self-tests:")
    for item in outcomes:
        status = "PASS" if item.passed else "FAIL"
        print(f"  [{status}] {item.kind}: {item.detail}")
    return 0 if all(item.passed for item in outcomes) else 1


def _write_live_report(results: tuple[ScenarioResult, ...], options: RunOptions) -> Path:
    """Persist timestamped JSON evaluation results into `tests/evals/results/`.

    Args:
        results: Completed tuple of `ScenarioResult` records.
        options: Runtime options recorded alongside results for auditability.
    Returns:
        Filesystem path of the newly written JSON report.
    """
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = RESULTS_DIR / f"eval-{stamp}.json"
    payload = {
        "timestamp": stamp,
        "effort": options.effort,
        "model": options.model or "default",
        "results": [asdict(item) for item in results],
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return out_path


def _run_live_mode(scenarios: tuple[EvalScenario, ...], options: RunOptions) -> int:
    """Execute selected scenarios via `agy` and grade responses deterministically.

    Args:
        scenarios: Filtered scenario tuple to execute.
        options: Live runner options (`effort`, `model`, `timeout_seconds`).
    Returns:
        `0` when every scenario passes all graders, `1` otherwise.
    """
    results = tuple(evaluate_scenario(item, _invoke_agy(item, options)) for item in scenarios)
    report_path = _write_live_report(results, options)
    for res in results:
        status = "PASS" if res.passed else "FAIL"
        print(f"[{status}] {res.scenario_id}")
        for out in res.outcomes:
            mark = "ok" if out.passed else "FAIL"
            print(f"  - ({mark}) {out.kind}: {out.detail}")
    print(f"Report written to {report_path}")
    return 0 if all(item.passed for item in results) else 1


def _parse_args(argv: list[str] | None) -> RunOptions:
    """Parse CLI arguments into an immutable `RunOptions` structure.

    Args:
        argv: Optional list of CLI argument strings; defaults to `sys.argv[1:]`.
    Returns:
        Populated `RunOptions` governing dry-run or live execution.
    """
    parser = argparse.ArgumentParser(description="Run HSOM Agent Tools behavioral evals.")
    parser.add_argument("--scenarios", type=Path, default=DEFAULT_SCENARIOS_PATH)
    parser.add_argument("--runner", choices=("dry-run", "agy"), default="dry-run")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--scenario", default="")
    parser.add_argument("--capability", default="")
    parser.add_argument("--effort", choices=("low", "medium", "high"), default="low")
    parser.add_argument("--model", default="")
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args(argv)
    mode = "dry-run" if args.dry_run else args.runner
    return RunOptions(
        scenarios_path=args.scenarios.resolve(), runner=mode,
        scenario_filter=args.scenario, capability_filter=args.capability,
        effort=args.effort, model=args.model, timeout_seconds=args.timeout,
    )


def main(argv: list[str] | None = None) -> int:
    """Run the Golden Eval harness CLI and return process exit code.

    Args:
        argv: Optional argument list forwarded to `_parse_args`.
    Returns:
        `0` when dry-run self-tests or live scenario graders all pass; `1` otherwise.
    Remarks:
        Defaults to `--dry-run` so accidental invocations never consume credits.
    See Also:
        tests/evals/README.md — Business Process Flow.
    """
    options = _parse_args(argv)
    scenarios = filter_scenarios(load_scenarios(options.scenarios_path), options)
    if options.runner == "dry-run":
        return _run_dry_mode(scenarios)
    return _run_live_mode(scenarios, options)


if __name__ == "__main__":
    raise SystemExit(main())
