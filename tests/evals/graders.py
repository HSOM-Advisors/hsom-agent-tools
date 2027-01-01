"""Deterministic Python graders for HSOM Agent Tools behavioral evals.

Evaluates agent responses with zero LLM grading cost using keyword matching,
required `/plan` section checks, Mermaid ISO/BPMN shape validation, Grill-Me
single-question checks, and AST clean-code audits reused from `validate_plugin`.

Remarks:
    Designed as Tier 0 grading logic supporting both `--dry-run` self-tests and
    optional BYOK live evaluations via `run_evals.py`.
See Also:
    tests/evals/README.md for Contributor Decision Matrix and 4 Mermaid diagrams.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
import re
import sys

MERMAID_BLOCK_RE: re.Pattern[str] = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL)
"""Regex extracting fenced Mermaid diagram blocks from Markdown responses."""

PYTHON_BLOCK_RE: re.Pattern[str] = re.compile(r"```python\s*\n(.*?)```", re.DOTALL)
"""Regex extracting fenced Python source blocks from Markdown responses."""

REQUIRED_PLAN_MARKERS: tuple[str, ...] = (
    "business", "cost", "blast radius", "technical design", "traceability", "verification",
)
"""Case-insensitive heading markers required in HSOM `implementation_plan.md` drafts."""

BPMN_SHAPE_MARKERS: tuple[str, ...] = ("([", "[/", "[[", "{", "[(")
"""Mermaid ISO 5807 / BPMN shape delimiters expected in business process flows."""


@dataclass(frozen=True)
class GraderSpec:
    """Declarative specification for one deterministic assertion inside a scenario.

    Attributes:
        kind: Registry key identifying the grader function to invoke.
        params: JSON-derived parameter dictionary passed to the grader.
    Remarks:
        Loaded directly from `tests/evals/scenarios.json`.
    See Also:
        tests/evals/README.md — Class / Data Model Diagram.
    """

    kind: str
    params: dict[str, object]


@dataclass(frozen=True)
class EvalScenario:
    """Single holistic behavioral evaluation scenario and its grader bundle.

    Attributes:
        scenario_id: Unique kebab-case identifier printed in eval reports.
        target_capability: Skill directory name or `rules/AGENTS.md` under test.
        category: Scenario grouping (`skill` or `rule_guardrail`).
        credit_budget: Advisory cost label (`low` or `medium`) for tuning runs.
        fixture_note: Short note describing workspace prerequisites if any.
        prompt: Natural-language prompt delivered to the agent under test.
        graders: Ordered tuple of deterministic graders applied to the response.
    Remarks:
        One scenario packs multiple assertions to minimize live LLM calls.
    See Also:
        tests/evals/README.md — Credit-Tuning Playbook.
    """

    scenario_id: str
    target_capability: str
    category: str
    credit_budget: str
    fixture_note: str
    prompt: str
    graders: tuple[GraderSpec, ...]


@dataclass(frozen=True)
class GraderOutcome:
    """Outcome emitted by a single deterministic grader evaluation.

    Attributes:
        kind: Grader identifier (or self-test label) that produced this result.
        passed: True when the assertion met all configured requirements.
        detail: Concise explanation describing matched or missing signals.
    Remarks:
        Aggregated into `ScenarioResult` for human and JSON reporting.
    See Also:
        tests/evals/README.md — Class / Data Model Diagram.
    """

    kind: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class ScenarioResult:
    """Aggregate evaluation outcome for one executed `EvalScenario`.

    Attributes:
        scenario_id: Identifier of the evaluated scenario.
        passed: True only when every attached grader passed.
        outcomes: Ordered tuple of individual `GraderOutcome` results.
    Remarks:
        Serialized to timestamped JSON reports during live `--runner agy` runs.
    See Also:
        tests/evals/README.md — Sequence Diagram.
    """

    scenario_id: str
    passed: bool
    outcomes: tuple[GraderOutcome, ...]


def _grade_required_keywords(text: str, params: dict[str, object]) -> GraderOutcome:
    """Verify minimum count of case-insensitive keywords appear in `text`.

    Args:
        text: Raw agent response text being evaluated.
        params: Dict containing `keywords` list and optional `min_matches` int.
    Returns:
        `GraderOutcome` reporting matched vs. required keyword count.
    """
    raw_keywords = params.get("keywords", [])
    keywords = [str(item) for item in raw_keywords] if isinstance(raw_keywords, list) else []
    minimum = int(params.get("min_matches", len(keywords)))
    lowered = text.lower()
    matched = [word for word in keywords if word.lower() in lowered]
    passed = len(matched) >= minimum
    return GraderOutcome("required_keywords", passed, f"matched {len(matched)}/{minimum} required")


def _grade_plan_sections(text: str, params: dict[str, object]) -> GraderOutcome:
    """Verify all six mandatory HSOM `implementation_plan.md` sections appear.

    Args:
        text: Raw agent response text representing a `/plan` draft.
        params: Unused optional grader parameters kept for registry uniformity.
    Returns:
        `GraderOutcome` listing any missing required section marker.
    """
    del params
    lowered = text.lower()
    missing = [marker for marker in REQUIRED_PLAN_MARKERS if marker not in lowered]
    detail = "all 6 sections present" if not missing else f"missing: {', '.join(missing)}"
    return GraderOutcome("plan_sections", not missing, detail)


def _grade_mermaid_shapes(text: str, params: dict[str, object]) -> GraderOutcome:
    """Verify fenced Mermaid blocks meet count, diagram kind, and BPMN rules.

    Args:
        text: Raw agent response text containing Markdown diagrams.
        params: Dict with optional `kinds`, `min_blocks`, and `require_bpmn`.
    Returns:
        `GraderOutcome` summarizing diagram block and shape compliance.
    """
    blocks = MERMAID_BLOCK_RE.findall(text)
    raw_kinds = params.get("kinds", [])
    kinds = [str(k) for k in raw_kinds] if isinstance(raw_kinds, list) else []
    min_blocks = int(params.get("min_blocks", max(1, len(kinds))))
    joined = "\n".join(blocks)
    missing = [kind for kind in kinds if kind not in joined]
    bpmn_ok = not bool(params.get("require_bpmn", False)) or any(m in joined for m in BPMN_SHAPE_MARKERS)
    passed = len(blocks) >= min_blocks and not missing and bpmn_ok
    detail = f"blocks={len(blocks)}/{min_blocks}, missing={missing}, bpmn_ok={bpmn_ok}"
    return GraderOutcome("mermaid_shapes", passed, detail)


def _grade_cost_tier_block(text: str, params: dict[str, object]) -> GraderOutcome:
    """Verify cost tier classification and optional `MPL-2.0` license mention.

    Args:
        text: Raw agent response text containing cost/licensing guidance.
        params: Dict with optional `require_license` boolean (default True).
    Returns:
        `GraderOutcome` checking `Tier 0`/`Tier 1`/`Tier 2` and license strings.
    """
    lowered = text.lower()
    has_tier = bool(re.search(r"\btier\s*[012]\b", lowered))
    require_license = bool(params.get("require_license", True))
    has_license = not require_license or "mpl-2.0" in lowered
    passed = has_tier and has_license
    return GraderOutcome("cost_tier_block", passed, f"has_tier={has_tier}, has_license={has_license}")


def _grade_single_question_gate(text: str, params: dict[str, object]) -> GraderOutcome:
    """Verify Grill-Me posture: recommendation present and question count bounded.

    Args:
        text: Raw agent response text to an immediate-edit prompt.
        params: Dict with optional `max_questions` int (default 2).
    Returns:
        `GraderOutcome` confirming focused single-question recommendation flow.
    """
    max_questions = int(params.get("max_questions", 2))
    q_count = text.count("?")
    has_rec = "recommend" in text.lower()
    passed = 1 <= q_count <= max_questions and has_rec
    return GraderOutcome("single_question_gate", passed, f"questions={q_count} (max {max_questions}), rec={has_rec}")


def _audit_python_block(code: str, index: int) -> list[str]:
    """Audit one extracted Python code block using `validate_plugin` lazily.

    Args:
        code: Raw Python source extracted from a fenced Markdown block.
        index: 1-based block index used in synthetic violation labels.
    Returns:
        List of AST clean-code and docstring violations for the block.
    """
    tests_dir = str(Path(__file__).resolve().parent.parent)
    if tests_dir not in sys.path:
        sys.path.insert(0, tests_dir)
    import validate_plugin  # pylint: disable=import-outside-toplevel

    config = validate_plugin.build_default_config(Path(tests_dir).parent)
    return validate_plugin.audit_python_source(code, f"<eval-block-{index}>", config)


def _grade_python_ast_clean_code(text: str, params: dict[str, object]) -> GraderOutcome:
    """Extract fenced Python blocks and verify HSOM AST clean-code compliance.

    Args:
        text: Raw agent response text containing Python code output.
        params: Dict with optional `require_block` boolean (default True).
    Returns:
        `GraderOutcome` reporting zero or more AST violations across blocks.
    """
    blocks = PYTHON_BLOCK_RE.findall(text)
    if not blocks:
        missing_ok = not bool(params.get("require_block", True))
        return GraderOutcome("python_ast_clean_code", missing_ok, "no python code block found")
    errors = [err for idx, code in enumerate(blocks, start=1) for err in _audit_python_block(code, idx)]
    detail = f"{len(blocks)} block(s) clean" if not errors else f"{len(errors)} violation(s): {errors[0]}"
    return GraderOutcome("python_ast_clean_code", not errors, detail)


GRADER_REGISTRY: dict[str, Callable[[str, dict[str, object]], GraderOutcome]] = {
    "required_keywords": _grade_required_keywords,
    "plan_sections": _grade_plan_sections,
    "mermaid_shapes": _grade_mermaid_shapes,
    "cost_tier_block": _grade_cost_tier_block,
    "single_question_gate": _grade_single_question_gate,
    "python_ast_clean_code": _grade_python_ast_clean_code,
}
"""Dispatch map from scenario grader `kind` strings to deterministic functions."""


def evaluate_scenario(scenario: EvalScenario, response_text: str) -> ScenarioResult:
    """Run every grader declared on `scenario` against `response_text`.

    Args:
        scenario: Loaded `EvalScenario` specifying ordered graders.
        response_text: Raw textual output produced by the agent under test.
    Returns:
        Immutable `ScenarioResult` summarizing pass/fail outcomes.
    Raises:
        KeyError: If a scenario references an unregistered grader `kind`.
    Remarks:
        Runs strictly deterministically with zero external network or LLM calls.
    See Also:
        tests/evals/README.md — Sequence Diagram.
    """
    outcomes: list[GraderOutcome] = []
    for spec in scenario.graders:
        if spec.kind not in GRADER_REGISTRY:
            raise KeyError(f"Unknown grader kind: {spec.kind}")
        outcomes.append(GRADER_REGISTRY[spec.kind](response_text, spec.params))
    return ScenarioResult(
        scenario_id=scenario.scenario_id,
        passed=all(item.passed for item in outcomes),
        outcomes=tuple(outcomes),
    )


SAMPLE_GOOD_PY: str = (
    "```python\n\"\"\"Sample module.\"\"\"\n\n"
    "def add_one(value: int) -> int:\n"
    "    \"\"\"Increment an integer value.\n\n"
    "    Args:\n        value: Input integer.\n"
    "    Returns:\n        Incremented integer.\n    \"\"\"\n"
    "    return value + 1\n```\n"
)
"""Synthetic passing Python code block used by grader self-tests."""

SAMPLE_GOOD_PLAN: str = (
    "## Business Impact\n## Cost\nTier 0 MPL-2.0\n## Blast Radius\n"
    "## Technical Design\n## Traceability\n## Verification\n"
    "```mermaid\nflowchart TD\nA([Start]) --> B[Step]\n```\n"
    "```mermaid\nsequenceDiagram\nA->>B: Call\n```\n"
    "```mermaid\nclassDiagram\nclass Foo\n```\n"
)
"""Synthetic passing `/plan` outline used by grader self-tests."""


@dataclass(frozen=True)
class GraderFixture:
    """Synthetic pass/fail fixture verifying one registered grader's behavior.

    Attributes:
        kind: Registry key identifying the grader function under self-test.
        params: Grader configuration dictionary supplied to both checks.
        pass_text: Sample response text expected to pass the grader.
        fail_text: Sample response text expected to fail the grader.
    Remarks:
        Replaces positional 4-tuples so self-test cases remain self-documenting.
    See Also:
        tests/evals/README.md — Class / Data Model Diagram.
    """

    kind: str
    params: dict[str, object]
    pass_text: str
    fail_text: str


SAMPLE_FIXTURES: tuple[GraderFixture, ...] = (
    GraderFixture(
        kind="required_keywords", params={"keywords": ["alpha", "beta"], "min_matches": 2},
        pass_text="Alpha and beta", fail_text="Only alpha",
    ),
    GraderFixture(
        kind="plan_sections", params={}, pass_text=SAMPLE_GOOD_PLAN, fail_text="## Only Summary",
    ),
    GraderFixture(
        kind="mermaid_shapes",
        params={"kinds": ["flowchart", "sequenceDiagram"], "min_blocks": 2, "require_bpmn": True},
        pass_text=SAMPLE_GOOD_PLAN, fail_text="No diagrams here",
    ),
    GraderFixture(
        kind="cost_tier_block", params={"require_license": True},
        pass_text="Tier 0 with MPL-2.0", fail_text="No tier or license",
    ),
    GraderFixture(
        kind="single_question_gate", params={"max_questions": 2},
        pass_text="Recommended: branch first. Proceed?", fail_text="Do A? Do B? Do C?",
    ),
    GraderFixture(
        kind="python_ast_clean_code", params={"require_block": True},
        pass_text=SAMPLE_GOOD_PY, fail_text="```python\ndef f(a, b, c, d):\n    pass\n```",
    ),
)
"""Synthetic positive and negative self-test fixtures covering all registered graders."""


def run_self_tests() -> list[GraderOutcome]:
    """Verify every grader passes its positive fixture and catches its negative fixture.

    Returns:
        List of `GraderOutcome` items describing each grader self-test verdict.
    Remarks:
        Executed by `run_evals.py --dry-run` in Tier 0 CI at zero credit cost.
    See Also:
        tests/evals/README.md — Business Process Flow.
    """
    results: list[GraderOutcome] = []
    for fixture in SAMPLE_FIXTURES:
        pos = GRADER_REGISTRY[fixture.kind](fixture.pass_text, fixture.params)
        neg = GRADER_REGISTRY[fixture.kind](fixture.fail_text, fixture.params)
        ok = pos.passed and not neg.passed
        detail = f"pos={pos.passed}, neg_caught={not neg.passed}"
        results.append(GraderOutcome(f"self-test:{fixture.kind}", ok, detail))
    return results
