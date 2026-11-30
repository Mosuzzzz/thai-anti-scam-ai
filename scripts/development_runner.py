"""Collect Engine outcomes and verify the V0.1 development evaluation inputs."""

import argparse
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
from importlib.machinery import SourceFileLoader
from pathlib import Path
import platform
import re
import subprocess
import sys
from threading import Lock, get_ident
import unicodedata
from unittest.mock import patch

from scripts.evaluate_baseline import INTENTS, parse_dataset_json, validate_dataset
from scripts.evaluate_development import (
    ContractFailureOutcome, EvaluationSample, ExceptionOutcome, ExceptionSnapshot, ResultOutcome,
    evaluate_development,
)
from thai_ai.result import Result


_ROOT = Path(__file__).resolve().parents[1]
_DATASET = "datasets/development/v0.1.json"
_REGRESSION = "datasets/regression/v0.1.json"
_AMENDMENT = "datasets/regression/v0.1-task-013-amendment.json"
_RESPONSE_AMENDMENT = "datasets/regression/v0.1-task-015-response-amendment.json"
_BASELINE = "reports/baseline-v0.1.json"
_PINNED = {
    _DATASET: "dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed",
    _REGRESSION: "5d300acdadcb48d3bce4ea98bf9564a6e5346b81b45864a3c6b843199cc9b948",
    _AMENDMENT: "5d3f834da2c2c3a7972d7bd598b7cec0d54f1926c90d94e31628861a25959cfd",
    _RESPONSE_AMENDMENT: "d984d9f6ad2f15e1e38c85df6436e8d83dec674f2976eb8016ef3df742a2379b",
    "docs/v0.1-regression-spec.md": "b72681fc9688fca7d9c38b921b3d3aae031d73fbd0cd0c5767647aa5d09b65a7",
    _BASELINE: "c1219b9eab5e806e181e0d02c6525349e8da9f9aee9fdad77636246d7a79e38e",
}
_COLLECTION_LOCK = Lock()
_OFFSET = re.compile(r"^(?:surrogate|disallowed_control|bidi_control) at code-point offset ([0-9]+) \(")
_RULE_ID = re.compile(r"[a-z0-9][a-z0-9.-]*")
_INTERNAL_CHECKS = ("decision_record", "template_path", "registry_snapshot", "winner_reference")


class IntegrityError(RuntimeError):
    """The captured run cannot be tied to the approved inputs or source."""


def _sha256(data: bytes) -> str:
    return sha256(data).hexdigest()


def _git(root: Path, *args: str) -> bytes:
    command = ("git", "--no-optional-locks", *args)
    try:
        result = subprocess.run(command, cwd=root, capture_output=True, timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise IntegrityError(f"git {args[0]} could not be completed: {error}") from error
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise IntegrityError(f"git {args[0]} exited {result.returncode}: {detail}")
    return result.stdout


def _runtime_paths(root: Path) -> list[str]:
    return sorted(
        path.relative_to(root).as_posix() for path in (root / "thai_ai").rglob("*")
        if (path.is_file() or path.is_symlink()) and "__pycache__" not in path.parts
    )


def _snapshot(root: Path) -> dict:
    head = _git(root, "rev-parse", "--verify", "HEAD").decode("ascii").strip()
    if not re.fullmatch(r"[a-f0-9]{40}", head):
        raise IntegrityError("Expected a full HEAD SHA")
    status = _git(root, "status", "--porcelain=v1", "--untracked-files=all").decode("utf-8").splitlines()
    harness = [path.relative_to(root).as_posix() for directory in ("scripts", "tests")
               for path in (root / directory).rglob("*.py")]
    manifest = {name: _sha256((root / name).read_bytes())
                for name in sorted(set(_runtime_paths(root)) | set(_PINNED) | set(harness))}
    return {"head": head, "worktree": status, "manifest": manifest}


def _check_snapshot(root: Path, before: dict) -> None:
    for name, expected in _PINNED.items():
        if before["manifest"].get(name) != expected:
            raise IntegrityError(f"SHA-256 mismatch: {name}")
    head = before["head"]
    listed = _git(root, "ls-tree", "-r", "--name-only", "-z", head, "--", "thai_ai/").decode("utf-8")
    approved_paths = sorted(filter(None, listed.split("\0")))
    if (root / "thai_ai").is_symlink() or not approved_paths or approved_paths != _runtime_paths(root):
        raise IntegrityError("Runtime source file list differs from HEAD")
    for name in approved_paths:
        if (root / name).is_symlink():
            raise IntegrityError(f"Runtime source is a symlink: {name}")
        blob = _git(root, "cat-file", "blob", f"{head}:{name}")
        if _sha256(blob) != before["manifest"][name]:
            raise IntegrityError(f"Runtime source differs from HEAD: {name}")


def _import_origins(root: Path, manifest: dict) -> dict:
    origins = {}
    for name, module in sorted(tuple(sys.modules.items())):
        if name != "thai_ai" and not name.startswith("thai_ai."):
            continue
        spec = getattr(module, "__spec__", None)
        origin = spec.origin if spec else None
        source = getattr(module, "__file__", None)
        if (not origin or not source or type(spec.loader) is not SourceFileLoader
                or Path(source).resolve() != Path(origin).resolve()):
            raise IntegrityError(f"Cannot verify Runtime import origin: {name}")
        resolved = Path(source).resolve()
        if not resolved.is_relative_to(root / "thai_ai"):
            raise IntegrityError(f"Runtime imported from outside the checkout: {name}")
        relative = resolved.relative_to(root).as_posix()
        suffix = "/__init__.py" if spec.submodule_search_locations is not None else ".py"
        expected_path = name.replace(".", "/") + suffix
        if spec.name != name or relative != expected_path:
            raise IntegrityError(f"Unexpected Runtime source path for {name}: {relative}")
        if _sha256(resolved.read_bytes()) != manifest.get(relative):
            raise IntegrityError(f"Imported source differs from the snapshot: {name}")
        cache = getattr(module, "__cached__", None)
        if cache and Path(cache).exists():
            raise IntegrityError(f"Cached bytecode prevents source verification: {name}")
        origins[name] = relative
    if "thai_ai.engine" not in origins:
        raise IntegrityError("Engine import origin is unavailable")
    return origins


def _read_inputs(root: Path) -> dict:
    inputs = {}
    for key, path in (("dataset", _DATASET), ("regression", _REGRESSION),
                      ("amendment", _AMENDMENT), ("response_amendment", _RESPONSE_AMENDMENT),
                      ("baseline", _BASELINE)):
        raw = (root / path).read_bytes()
        if _sha256(raw) != _PINNED[path]:
            raise IntegrityError(f"SHA-256 mismatch while reading: {path}")
        inputs[key] = parse_dataset_json(raw.decode("utf-8"))
    return inputs


def _mapped_inputs(inputs: dict) -> tuple[list[EvaluationSample], dict]:
    samples = validate_dataset(inputs["dataset"])
    regression = inputs["regression"]
    if inputs["dataset"]["version"] != "v0.1" or regression["version"] != "v0.1" or len(samples) != 32:
        raise IntegrityError("Expected both V0.1 datasets and exactly 32 Development samples")
    linked = {}
    # Apply R6, then TASK-013, then the TASK-015-R3 wording by template ID.
    templates = {
        **regression["response_templates"],
        **inputs["amendment"]["response_templates"],
        **inputs["response_amendment"]["response_templates"],
    }
    for case in regression["cases"]:
        sample_id = case.get("source_sample_id")
        if sample_id is not None:
            if sample_id in linked:
                raise IntegrityError(f"Duplicate Regression link: {sample_id}")
            linked[sample_id] = case
    if extras := linked.keys() - {sample["id"] for sample in samples}:
        raise IntegrityError(f"Unknown Development IDs in Regression: {', '.join(sorted(extras))}")

    records, expectations = [], {}
    for sample in samples:
        sample_id = sample["id"]
        case = linked.get(sample_id, {})
        expected = case.get("expected_outcome", {})
        template = templates.get(expected.get("response_template"), {})
        if (case.get("fixture") != {"kind": "text", "value": sample["input"]}
                or case.get("status") != "mandatory" or case.get("category") != "intent"
                or expected.get("outcome") != "result" or expected.get("intent") != sample["expected_intent"]
                or (template.get("intent"), template.get("path")) != (expected["intent"], expected.get("path"))
                or type(template.get("text")) is not str or not template["text"].strip()
                or expected.get("rule_id") != (
                    "must_reference_winning_rule" if expected["path"] == "matched" else "must_be_none"
                )):
            raise IntegrityError(f"Inconsistent Development/Regression mapping: {sample_id}")
        records.append(EvaluationSample(sample_id, sample["input"], sample["expected_intent"]))
        expectations[sample_id] = {
            "case_id": case["case_id"], "expected_behavior": sample["expected_behavior"],
            "template_id": expected["response_template"], "template_text": template["text"],
            "template_rubric": template["rubric"], "path": expected["path"], "rule_id_policy": expected["rule_id"],
        }
    return records, expectations


def _check_baseline(baseline: dict, metrics: dict) -> None:
    if (baseline["baseline_strategy"] != "Always-UNKNOWN"
            or baseline["dataset"]["path"] != _DATASET or baseline["dataset"]["version"] != "v0.1"
            or baseline["dataset"]["sha256"] != _PINNED[_DATASET]
            or baseline["confusion_matrix_axes"] != {"rows": "expected_intent", "columns": "predicted_intent"}):
        raise IntegrityError("Reference Baseline metadata differs from the Development evaluation")
    expected = baseline["metrics"]
    if (expected["total_samples"] != metrics["coverage"]["total"]
            or expected["correct_predictions"] != metrics["correct"]
            or expected["incorrect_predictions"] != metrics["incorrect"]
            or expected["intent_accuracy"] != metrics["accuracy"]["value"]
            or expected["confusion_matrix"] != metrics["confusion_matrix"]):
        raise IntegrityError("Recomputed Always-UNKNOWN results differ from the Baseline Report")


def _qualified_type(value: object) -> str:
    value_type = type(value)
    return f"{value_type.__module__}.{value_type.__qualname__}"


def _exception_fields(error: BaseException) -> tuple[str, str, int | None, bool]:
    try:
        message = str(error)
    except Exception:
        return _qualified_type(error), "<exception message unavailable>", None, False
    offset = _OFFSET.match(message)
    return _qualified_type(error), message, int(offset[1]) if offset else None, True


def _exception_snapshot(error: Exception) -> ExceptionSnapshot:
    error_type, message, offset, complete = _exception_fields(error)
    seen = {id(error)}
    causes = []
    cause = error.__cause__
    while cause is not None and id(cause) not in seen:
        seen.add(id(cause))
        cause_type, cause_message, cause_offset, cause_complete = _exception_fields(cause)
        causes.append(ExceptionSnapshot(cause_type, cause_message, cause_offset, complete=cause_complete))
        complete = complete and cause_complete
        cause = cause.__cause__
    return ExceptionSnapshot(error_type, message, offset, tuple(causes), complete and cause is None)


def _collect_outcome(process, text: str):
    try:
        result = process(text)
    except Exception as error:
        return ExceptionOutcome(_exception_snapshot(error))
    if type(result) is not Result:
        return ContractFailureOutcome(_qualified_type(result), ("invalid_result_type",))
    intent = getattr(result, "intent", None)
    if type(intent) is not str or intent not in INTENTS:
        return ContractFailureOutcome(_qualified_type(result), ("invalid_intent",))
    issues = []
    response = getattr(result, "response", None)
    if (type(response) is not str or not response.strip()
            or any(0xD800 <= ord(char) <= 0xDFFF for char in response)):
        issues.append("invalid_response")
    rule_id = getattr(result, "rule_id", ...)
    if rule_id is None:
        valid_rule = intent in ("UNKNOWN", "EMPTY_INPUT")
    else:
        valid_rule = intent != "EMPTY_INPUT" and type(rule_id) is str and _RULE_ID.fullmatch(rule_id)
    if not valid_rule:
        issues.append("invalid_rule_id")
    return ResultOutcome(result, tuple(issues))


def _evidence_pass(engine, template_type, samples: list[EvaluationSample]) -> tuple[dict, dict]:
    captured, outcomes, evidence = {}, {}, {}
    current_thread = get_ident()

    def observe(original, key):
        def call(*args, **kwargs):
            returned = original(*args, **kwargs)
            if get_ident() == current_thread:
                captured.setdefault(key, []).append((args, kwargs, returned))
            return returned
        return call

    with ExitStack() as stack:
        for owner, attr, key in (
            (engine, "_decide_with_registry", "decide"), (engine, "select_response", "response"),
            (template_type, "get", "lookup"),
        ):
            stack.enter_context(patch.object(owner, attr, observe(getattr(owner, attr), key)))
        for sample in samples:
            captured.clear()
            outcomes[sample.sample_id] = _collect_outcome(engine.process_text, sample.raw_text)
            evidence[sample.sample_id] = captured.copy()
    return outcomes, evidence


def _check(actual, expected) -> dict:
    return {"status": "pass" if actual == expected else "fail", "actual": actual, "expected": expected}


def _internal_evidence(row: dict, expectation: dict, calls: dict) -> dict:
    pending = {key: {"status": "not_verified", "reason": "public_results_not_linked"}
               for key in _INTERNAL_CHECKS}
    if row["public_comparison"]["status"] != "match" or row["evidence_status"] != "result":
        return pending
    pending = {key: {"status": "not_verified", "reason": "instrumentation_unavailable"}
               for key in _INTERNAL_CHECKS}
    expected_key = [row["expected_intent"], expectation["path"]]
    if len(calls.get("lookup", [])) == 1:
        args, kwargs, _ = calls["lookup"][0]
        key = list(args[1:])
        if len(key) == 2 and not kwargs:
            pending["template_path"] = _check(key, expected_key)
    if len(calls.get("decide", [])) != 1 or len(calls.get("response", [])) != 1:
        return pending
    decision_args, _, decision = calls["decide"][0]
    response_args, response_kwargs, rendered = calls["response"][0]
    if type(rendered) is not Result or any(
        getattr(rendered, field, ...) != row["evidence_result"].get(field, ...)
        for field in ("intent", "response", "rule_id")
    ):
        return {key: {"status": "not_verified", "reason": "selected_result_does_not_match_evidence"}
                for key in _INTERNAL_CHECKS}
    if not response_args or response_args[0] is not decision:
        pending["decision_record"] = {"status": "fail", "reason": "different_decision_at_response"}
        return pending
    pending["decision_record"] = {
        **_check([decision.intent, decision.path], expected_key),
        "reason_code": decision.reason_code.value,
        "selection_basis": decision.selection_basis.value if decision.selection_basis is not None else None,
    }
    registry = response_kwargs.get("registry")
    shared = len(decision_args) == 2 and registry is decision_args[1]
    consistent = shared and all(
        candidate.rule_id in registry.by_id and (candidate.intent, candidate.priority, candidate.specificity)
        == (registry.by_id[candidate.rule_id].intent, registry.by_id[candidate.rule_id].priority,
            registry.by_id[candidate.rule_id].specificity)
        for candidate in decision.evidence.candidates
    )
    pending["registry_snapshot"] = _check(consistent, True)
    winner = decision.winner
    expected_rule = winner.rule_id if winner is not None else None
    rule = row["primary_result"].get("rule_id", ...)
    correct_policy = ((winner is not None) == (expectation["rule_id_policy"] == "must_reference_winning_rule"))
    valid_winner = (rule == expected_rule and correct_policy
                    and (winner is None or any(candidate is winner for candidate in decision.evidence.candidates))
                    and getattr(rendered, "rule_id", ...) == rule)
    pending["winner_reference"] = {
        "status": "pass" if valid_winner else "fail",
        "actual": rule if rule is not ... else None, "expected": expected_rule,
    }
    return pending


def _enrich(result: dict, expectations: dict, evidence: dict) -> None:
    for sample_id, row in result["samples"].items():
        expectation = expectations[sample_id]
        primary = row["primary_result"]
        row["regression_case_id"] = expectation["case_id"]
        row["expected_behavior"] = expectation["expected_behavior"]
        row["expected_template"] = expectation["template_id"]
        valid_response = (row["predicted_intent"] is not None and "invalid_response" not in row["contract_issues"]
                          and "response" in primary)
        row["response_template"] = (
            _check(primary["response"], expectation["template_text"]) if valid_response
            else {"status": "not_verified", "reason": "valid_primary_response_unavailable"}
        )
        row["internal_evidence"] = _internal_evidence(row, expectation, evidence.get(sample_id, {}))
        row["manual_review"] = {
            "status": "pending_review" if valid_response else "not_reviewable",
            "reviewer": None, "date": None, "criteria": expectation["template_rubric"], "evidence": None,
        }
        statuses = [row["response_template"]["status"], *(check["status"] for check in row["internal_evidence"].values())]
        if row["contract_issues"] or "fail" in statuses:
            row["contract_status"] = "fail"
        else:
            row["contract_status"] = "pass" if all(status == "pass" for status in statuses) else "not_verified"
        categories = list(row["contract_issues"])
        if row["primary_status"] in ("missing", "runtime_exception"):
            categories.append(row["primary_status"].upper())
        if row["intent_status"] == "incorrect":
            categories.append("INTENT_MISMATCH")
        if row["public_comparison"]["status"] == "mismatch":
            categories.append("EVIDENCE_MISMATCH")
        if row["response_template"]["status"] == "fail":
            categories.append("TEMPLATE_MISMATCH")
        categories.extend(key for key, check in row["internal_evidence"].items() if check["status"] == "fail")
        row["error_categories"] = categories
        row["root_cause"] = None
        row["recommended_investigation"] = (
            f'ตรวจผล Primary และหลักฐานเทียบกับ Regression {expectation["case_id"]}' if categories else None
        )
    counts = Counter(row["contract_status"] for row in result["samples"].values())
    result["contract"] = {status: counts[status] for status in ("pass", "fail", "not_verified")}


def _finish(result: dict, issues: list[str]) -> None:
    reasons = [reason for reason in result["suppression_reasons"] if reason.startswith("reproducibility_")]
    if issues:
        reasons.append("EVALUATION_INTEGRITY")
    result["integrity"] = {"status": "fail" if issues else "pass", "issues": issues}
    result["official_gate"] = {"status": "blocked" if reasons else "pass", "reasons": reasons}
    for final, candidate in (("official_metrics", "full_set_metrics"),
                             ("official_baseline_comparison", "baseline_comparison")):
        result[final] = {
            name: (
                {"value": None, "status": "suppressed", "reasons": [*metric["reasons"], "EVALUATION_INTEGRITY"]}
                if issues else dict(metric)
            )
            for name, metric in result[candidate].items()
        }


def run_evaluation(root: Path = _ROOT) -> dict:
    """Run the two Engine passes and build the shared Markdown/JSON record."""
    root = root.resolve()
    before, after, origins, dataset = {}, {}, {}, {}
    issues = []
    result = evaluate_development((), {}, {})
    expectations, evidence = {}, {}
    try:
        before = _snapshot(root)
        _check_snapshot(root, before)
        inputs = _read_inputs(root)
        samples, expectations = _mapped_inputs(inputs)
        dataset = {"path": _DATASET, "version": inputs["dataset"]["version"], "count": len(samples),
                   "sha256": _PINNED[_DATASET], "purpose": inputs["dataset"]["purpose"]}
        from thai_ai import engine, response

        origins = _import_origins(root, before["manifest"])
        with _COLLECTION_LOCK:
            primary = {sample.sample_id: _collect_outcome(engine.process_text, sample.raw_text)
                       for sample in samples}
            # Preserve primary diagnostics if collection cannot complete.
            result = evaluate_development(samples, primary, {})
            evidence_outcomes, evidence = _evidence_pass(engine, response._TemplateRegistry, samples)
            result = evaluate_development(samples, primary, evidence_outcomes)
        _check_baseline(inputs["baseline"], result["baseline_metrics"])
    except (IntegrityError, OSError, ValueError, KeyError, ImportError) as error:
        issues.append(str(error))
    if before:
        try:
            after = _snapshot(root)
            if after["head"] != before["head"]:
                issues.append("HEAD changed during evaluation")
            changed = {path for path in before["manifest"].keys() | after["manifest"].keys()
                       if before["manifest"].get(path) != after["manifest"].get(path)}
            if changed:
                issues.append(f"SHA-256 manifest changed during evaluation: {', '.join(sorted(changed))}")
            if origins:
                current = _import_origins(root, before["manifest"])
                if current != origins:
                    issues.append("Runtime import origins changed during evaluation")
        except (IntegrityError, OSError, ValueError) as error:
            issues.append(str(error))
    _enrich(result, expectations, evidence)
    _finish(result, issues)
    result["metadata"] = {
        "engine_version": "v0.1", "configuration": "default_rules", "dataset": dataset,
        "python_version": platform.python_version(), "python_implementation": platform.python_implementation(),
        "platform": f"{platform.system()} {platform.machine()}", "unicode_version": unicodedata.unidata_version,
        "head": before.get("head"), "head_after": after.get("head"),
        "worktree_before": before.get("worktree"), "worktree_after": after.get("worktree"),
        "manifest_before": before.get("manifest"), "manifest_after": after.get("manifest"),
        "source_import_paths": origins, "baseline_strategy": "Always-UNKNOWN",
        "evidence_case_count": len(expectations),
    }
    return result


def main() -> int:
    """Generate review reports from the repository checkout."""
    from scripts.development_report import write_reports

    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.parse_args()
    report = run_evaluation()
    try:
        paths = write_reports(report, _ROOT / "reports")
    except OSError as error:
        parser.exit(1, f"Report generation failed: {error}\n")
    for path in paths:
        print(path.relative_to(_ROOT).as_posix())
    if report["official_gate"]["status"] == "blocked":
        print("Official Evaluation blocked: " + ", ".join(report["official_gate"]["reasons"]), file=sys.stderr)
        for issue in report["integrity"]["issues"]:
            print(issue, file=sys.stderr)
        return 1
    return 0
