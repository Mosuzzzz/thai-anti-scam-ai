"""Read approved expectations without running the specification validator."""

from pathlib import Path

from scripts.evaluate_baseline import parse_dataset_json


_SPEC_PATH = Path(__file__).resolve().parents[1] / "datasets/regression/v0.1.json"


def load_response_templates() -> dict:
    """Read the response oracle in R6, TASK-013, then TASK-015-R3 order."""
    templates = {}
    for path in (
        _SPEC_PATH,
        _SPEC_PATH.with_name("v0.1-task-013-amendment.json"),
        _SPEC_PATH.with_name("v0.1-task-015-response-amendment.json"),
    ):
        specification = parse_dataset_json(path.read_text(encoding="utf-8"))
        templates.update(specification["response_templates"])
    return templates


def load_cases(category: str) -> list[dict]:
    specification = parse_dataset_json(_SPEC_PATH.read_text(encoding="utf-8"))
    return [
        case for case in specification["cases"]
        if case["status"] == "mandatory" and case["category"] == category
    ]
