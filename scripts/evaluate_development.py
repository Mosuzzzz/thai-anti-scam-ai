"""Compute Development Evaluation results from independently collected outcomes."""

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, fields
from fractions import Fraction

from scripts.evaluate_baseline import INTENTS
from thai_ai.result import Result


@dataclass(frozen=True)
class EvaluationSample:
    sample_id: str
    raw_text: str
    expected_intent: str


@dataclass(frozen=True)
class ResultOutcome:
    result: Result
    contract_issues: tuple[str, ...]


@dataclass(frozen=True)
class ContractFailureOutcome:
    result_type: str
    issues: tuple[str, ...]


@dataclass(frozen=True)
class ExceptionSnapshot:
    exception_type: str
    message: str
    raw_code_point_offset: int | None = None
    cause_chain: tuple["ExceptionSnapshot", ...] = ()
    complete: bool = True


@dataclass(frozen=True)
class ExceptionOutcome:
    snapshot: ExceptionSnapshot


@dataclass(frozen=True)
class MissingOutcome:
    reason: str


type Outcome = ResultOutcome | ContractFailureOutcome | ExceptionOutcome | MissingOutcome

_RESULT_FIELDS = ("intent", "response", "rule_id")
_EXCEPTION_FIELDS = ("exception_type", "message", "raw_code_point_offset", "cause_chain")
_CLASSIFICATIONS = ("correct", "incorrect", "runtime_exception", "invalid_result_or_contract_failure")


def _public_result(result: Result) -> dict:
    values = {}
    for field in _RESULT_FIELDS:
        value = getattr(result, field, ...)
        if type(value) is str or (field == "rule_id" and value is None):
            values[field] = value
    return values


def _outcome_details(outcome: Outcome) -> dict:
    match outcome:
        case ResultOutcome(result, _):
            if type(result) is Result:
                values = _public_result(result)
                if values.get("intent") in INTENTS:
                    return values
            raise ValueError("ResultOutcome requires an exact Result with a scorable intent")
        case ExceptionOutcome(snapshot):
            return asdict(snapshot)
        case ContractFailureOutcome(result_type, issues):
            return {"result_type": result_type, "issues": list(issues)}
        case MissingOutcome(reason):
            return {"reason": reason}
    raise TypeError(f"Unsupported outcome: {type(outcome).__name__}")


def _compare(primary: Outcome, evidence: Outcome, left: dict, right: dict) -> dict:
    if isinstance(primary, MissingOutcome) or isinstance(evidence, MissingOutcome):
        return {"status": "not_verified", "reason": "missing_outcome", "differing_fields": []}
    if isinstance(primary, ExceptionOutcome) != isinstance(evidence, ExceptionOutcome):
        return {"status": "mismatch", "differing_fields": ["outcome_kind"]}
    if isinstance(primary, ContractFailureOutcome) or isinstance(evidence, ContractFailureOutcome):
        return {"status": "not_verified", "reason": "public_result_unavailable", "differing_fields": []}
    exception = isinstance(primary, ExceptionOutcome)
    keys = _EXCEPTION_FIELDS if exception else _RESULT_FIELDS
    incomplete_snapshot = exception and not (left["complete"] and right["complete"])
    # A truncated cause chain cannot establish a difference solely by its length.
    differing = [
        name for name in keys if name in left and name in right and left[name] != right[name]
        and not (incomplete_snapshot and name == "cause_chain")
    ]
    if differing:
        return {"status": "mismatch", "differing_fields": differing}
    if incomplete_snapshot or any(name not in left or name not in right for name in keys):
        return {"status": "not_verified", "reason": "public_comparison_incomplete", "differing_fields": []}
    return {"status": "match", "differing_fields": []}


def _sample_result(sample: EvaluationSample, primary: Outcome, evidence: Outcome) -> dict:
    left, right = _outcome_details(primary), _outcome_details(evidence)
    predicted = primary.result.intent if isinstance(primary, ResultOutcome) else None
    intent_status = (
        "unscorable" if predicted is None else "correct" if predicted == sample.expected_intent else "incorrect"
    )
    issues = ()
    match primary:
        case MissingOutcome():
            primary_status = "missing"
        case ExceptionOutcome():
            primary_status = "runtime_exception"
        case ContractFailureOutcome(_, issues):
            primary_status = "invalid_result_or_contract_failure"
        case ResultOutcome(_, issues):
            primary_status = "invalid_result_or_contract_failure" if issues else intent_status
    evidence_status = {
        ResultOutcome: "result", ExceptionOutcome: "runtime_exception",
        ContractFailureOutcome: "invalid_result_or_contract_failure", MissingOutcome: "missing",
    }[type(evidence)]
    return {
        "expected_intent": sample.expected_intent, "predicted_intent": predicted,
        "intent_status": intent_status, "primary_status": primary_status, "evidence_status": evidence_status,
        "primary_result": left, "evidence_result": right, "contract_issues": list(issues),
        "public_comparison": _compare(primary, evidence, left, right),
    }


def _ratio(numerator: int, denominator: int) -> dict:
    if denominator == 0:
        return {"value": None, "status": "not_computable"}
    return {"value": Fraction(numerator, denominator), "status": "computed"}


def _matrix_metrics(matrix: dict, support: Counter) -> dict:
    classes = {}
    evaluated = correct = 0
    for name, row in matrix.items():
        tp = row[name]
        actual = sum(row.values())
        predicted = sum(other[name] for other in matrix.values())
        evaluated += actual
        correct += tp
        classes[name] = {
            "dataset_support": support[name], "evaluated_support": actual, "predicted_support": predicted,
            "precision": {**_ratio(tp, predicted), "denominator": predicted},
            "recall": {**_ratio(tp, actual), "denominator": actual},
            "f1": {**_ratio(2 * tp, actual + predicted), "denominator": actual + predicted},
        }
    scores = [item["f1"]["value"] for item in classes.values()]
    macro = ({"value": None, "status": "not_computable"} if None in scores
             else {"value": sum(scores) / len(INTENTS), "status": "computed"})
    total = sum(support.values())
    return {
        "coverage": {"evaluated": evaluated, "total": total}, "correct": correct,
        "incorrect": evaluated - correct, "unscorable": total - evaluated, "confusion_matrix": matrix,
        "per_intent": classes, "accuracy": _ratio(correct, evaluated), "macro_f1": macro,
    }


def _metrics(rows: dict) -> tuple[dict, dict]:
    matrix = {intent: dict.fromkeys(INTENTS, 0) for intent in INTENTS}
    baseline = {intent: dict.fromkeys(INTENTS, 0) for intent in INTENTS}
    support = Counter()
    classifications = Counter(row["primary_status"] for row in rows.values())
    for row in rows.values():
        expected = row["expected_intent"]
        support[expected] += 1
        baseline[expected]["UNKNOWN"] += 1
        if row["predicted_intent"] is not None:
            matrix[expected][row["predicted_intent"]] += 1
    primary = _matrix_metrics(matrix, support)
    primary["classification_counts"] = {status: classifications[status] for status in _CLASSIFICATIONS}
    primary["missing_primary_count"] = classifications["missing"]
    return primary, _matrix_metrics(baseline, support)


def _publication_metrics(primary: dict, baseline: dict, reasons: list[str]) -> tuple[dict, dict]:
    full_set, comparison = {}, {}
    for name in ("accuracy", "macro_f1"):
        value, reference = primary[name]["value"], baseline[name]["value"]
        if reasons:
            full_set[name] = {"value": None, "status": "suppressed", "reasons": list(reasons)}
            comparison[f"{name}_delta"] = dict(full_set[name])
        else:
            full_set[name] = {**primary[name], "reasons": []}
            delta = (value - reference) * 100 if value is not None and reference is not None else None
            comparison[f"{name}_delta"] = {
                "value": delta, "status": "not_computable" if delta is None else "computed", "reasons": [],
            }
    return full_set, comparison


def evaluate_development(
    samples: Sequence[EvaluationSample],
    primary_outcomes: Mapping[str, Outcome],
    evidence_outcomes: Mapping[str, Outcome],
) -> dict:
    """Evaluate per-ID outcomes without touching Engine, files, or Git."""
    by_id = {}
    for sample in samples:
        sample_id = sample.sample_id
        if type(sample_id) is not str or not sample_id.strip() or sample_id in by_id:
            raise ValueError(f"Invalid or duplicate Sample ID: {sample_id!r}")
        if (type(sample.raw_text) is not str or type(sample.expected_intent) is not str
                or sample.expected_intent not in INTENTS):
            raise ValueError(f"{sample_id}: invalid raw input or expected intent")
        by_id[sample_id] = sample
    for name, outcomes in (("Primary", primary_outcomes), ("Evidence", evidence_outcomes)):
        if extras := outcomes.keys() - by_id.keys():
            raise ValueError(f"{name} outcomes contain unknown Sample ID: {min(map(repr, extras))}")

    rows = {
        sample_id: _sample_result(
            by_id[sample_id], primary_outcomes.get(sample_id, MissingOutcome("missing_primary_key")),
            evidence_outcomes.get(sample_id, MissingOutcome("missing_evidence_key")),
        )
        for sample_id in sorted(by_id)
    }
    mismatches = [sample_id for sample_id, row in rows.items() if row["public_comparison"]["status"] == "mismatch"]
    unverified = [sample_id for sample_id, row in rows.items() if row["public_comparison"]["status"] == "not_verified"]
    reproducibility = "mismatch" if mismatches else "not_verified" if unverified or not rows else "match"
    primary, baseline = _metrics(rows)
    coverage = primary["coverage"]
    reasons = []
    if not coverage["total"] or coverage["evaluated"] != coverage["total"]:
        reasons.append("incomplete_coverage")
    if reproducibility != "match":
        reasons.append(f"reproducibility_{reproducibility}")
    full_set, comparison = _publication_metrics(primary, baseline, reasons)
    return {
        "samples": rows, "primary_metrics": primary, "baseline_metrics": baseline,
        "reproducibility": {"status": reproducibility, "mismatch_ids": mismatches, "not_verified_ids": unverified},
        "suppression_reasons": reasons, "full_set_metrics": full_set, "baseline_comparison": comparison,
    }


if __name__ == "__main__":
    from scripts.development_runner import main

    raise SystemExit(main())
