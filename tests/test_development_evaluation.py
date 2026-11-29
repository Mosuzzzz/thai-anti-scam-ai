"""Test-first specifications for the Development Evaluation Core."""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, replace
from fractions import Fraction
from importlib import import_module
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from thai_ai.result import Result


_CORE_MODULE = "scripts.evaluate_development"
_DATASET = Path(__file__).resolve().parents[1] / "datasets/development/v0.1.json"
_INTENTS = (
    "GREETING", "BOT_IDENTITY", "BOT_CAPABILITIES", "THANKS",
    "FAREWELL", "HELP", "UNKNOWN", "EMPTY_INPUT",
)
_IDS = tuple(f"DEV-V01-{index:03d}" for index in range(1, 33))
_LABELS = dict(zip(_IDS, (label for label in _INTENTS for _ in range(4)), strict=True))
_CORRECT_UNKNOWN = _IDS[24:28]


@dataclass(frozen=True)
class ExceptionFixture:
    exception_type: str
    message: str
    offset: int | None = None
    causes: tuple["ExceptionFixture", ...] = ()

    def snapshot(self, core):
        return core.ExceptionSnapshot(
            self.exception_type, self.message, self.offset,
            tuple(cause.snapshot(core) for cause in self.causes),
        )


@dataclass(frozen=True)
class OutcomeFixture:
    kind: str
    payload: Result | ExceptionFixture | str
    issues: tuple[str, ...] = ()

    def outcome(self, core):
        match self.kind:
            case "result":
                return core.ResultOutcome(self.payload, self.issues)
            case "invalid_result":
                return core.ContractFailureOutcome(self.payload, self.issues)
            case "exception":
                return core.ExceptionOutcome(self.payload.snapshot(core))
            case "missing":
                return core.MissingOutcome(self.payload)
        raise AssertionError(f"Unsupported test fixture kind: {self.kind}")


@dataclass(frozen=True)
class KnownAnswer:
    primary: dict[str, OutcomeFixture]
    # Expected row index, predicted column index and cell count.
    nonzero_cells: tuple[tuple[int, int, int], ...]
    correct_ids: tuple[str, ...]
    incorrect_ids: tuple[str, ...]
    primary_counts: tuple[int, int, int, int]
    accuracy: Fraction | None
    macro_f1: Fraction | None
    baseline_delta: tuple[Fraction, Fraction] | None


def _result(label, *, response="ข้อความตอบในชุดทดสอบ", rule_id=None):
    if rule_id is None and label not in ("UNKNOWN", "EMPTY_INPUT"):
        rule_id = "fixture.direct"
    return OutcomeFixture("result", Result(label, response, rule_id))


def _invalid_response(label):
    # A malformed boundary return still has an exact Result type and a usable intent.
    fixture = _result(label)
    object.__setattr__(fixture.payload, "response", "")
    return replace(fixture, issues=("invalid_response",))


def _error_fixture():
    return ExceptionFixture(
        "builtins.ValueError", "disallowed_control at code-point offset 1 (U+0000)", 1,
        (ExceptionFixture("builtins.RuntimeError", "fixture cause"),),
    )


def _known_answers():
    perfect = {sample_id: _result(label) for sample_id, label in _LABELS.items()}
    diagonal = tuple((i, i, 4) for i in range(8))
    perfect_delta = Fraction(175, 2), Fraction(875, 9)
    mixed_wrong = tuple(_IDS[i - 1] for i in (4, 21, 22, 24))
    exception = OutcomeFixture("exception", _error_fixture())
    invalid_dict = OutcomeFixture("invalid_result", "builtins.dict", ("invalid_result_type",))
    invalid_label = OutcomeFixture("invalid_result", "thai_ai.result.Result", ("invalid_intent",))
    return {
        "always_unknown": KnownAnswer(
            dict.fromkeys(_IDS, _result("UNKNOWN")), tuple((i, 6, 4) for i in range(8)),
            _CORRECT_UNKNOWN, tuple(i for i in _IDS if i not in _CORRECT_UNKNOWN),
            (4, 28, 0, 0), Fraction(1, 8), Fraction(1, 36), (Fraction(0), Fraction(0)),
        ),
        "perfect": KnownAnswer(
            perfect, diagonal, _IDS, (), (32, 0, 0, 0), Fraction(1), Fraction(1), perfect_delta,
        ),
        "mixed": KnownAnswer(
            {**perfect, _IDS[3]: _result("HELP"), _IDS[20]: _result("GREETING"),
             _IDS[21]: _result("GREETING"), _IDS[23]: _result("UNKNOWN")},
            ((0, 0, 3), (0, 5, 1), (1, 1, 4), (2, 2, 4), (3, 3, 4), (4, 4, 4),
             (5, 0, 2), (5, 5, 1), (5, 6, 1), (6, 6, 4), (7, 7, 4)),
            tuple(i for i in _IDS if i not in mixed_wrong), mixed_wrong,
            (28, 4, 0, 0), Fraction(7, 8), Fraction(31, 36), (Fraction(75), Fraction(250, 3)),
        ),
        "partial": KnownAnswer(
            {**perfect, _IDS[0]: exception, _IDS[1]: invalid_dict, _IDS[2]: exception,
             _IDS[3]: invalid_label, _IDS[4]: _invalid_response("BOT_IDENTITY"),
             _IDS[5]: _invalid_response("GREETING"), _IDS[20]: _result("UNKNOWN")},
            ((1, 0, 1), (1, 1, 3), (2, 2, 4), (3, 3, 4), (4, 4, 4),
             (5, 5, 3), (5, 6, 1), (6, 6, 4), (7, 7, 4)),
            tuple(i for i in _IDS[4:] if i not in (_IDS[5], _IDS[20])), (_IDS[5], _IDS[20]),
            (25, 1, 2, 4), Fraction(13, 14), Fraction(52, 63), None,
        ),
        "all_failures": KnownAnswer(
            {sample_id: exception if index % 2 else invalid_dict
             for index, sample_id in enumerate(_IDS, start=1)},
            (), (), (), (0, 0, 16, 16), None, None, None,
        ),
        "complete_with_contract_failure": KnownAnswer(
            {**perfect, _IDS[4]: _invalid_response("BOT_IDENTITY")},
            diagonal, _IDS, (), (31, 0, 0, 1), Fraction(1), Fraction(1), perfect_delta,
        ),
    }


def _samples():
    dataset = json.loads(_DATASET.read_text(encoding="utf-8"))
    return tuple((item["id"], item["input"], item["expected_intent"]) for item in dataset["samples"])


class KnownAnswerFixtureTests(unittest.TestCase):
    """Verify the test data independently while the Core is still unimplemented."""

    def test_development_ids_labels_and_raw_whitespace(self):
        samples = _samples()
        self.assertEqual(tuple(sample_id for sample_id, _, _ in samples), _IDS)
        self.assertEqual({sample_id: label for sample_id, _, label in samples}, _LABELS)
        self.assertEqual(tuple(raw for _, raw, _ in samples[-4:]), ("", " ", "\t", "\n \t"))

    def test_fixture_predictions_reproduce_the_predeclared_matrices(self):
        for name, answer in _known_answers().items():
            with self.subTest(fixture=name):
                self.assertEqual(set(answer.primary), set(_IDS))
                predictions = {
                    sample_id: item.payload.intent
                    for sample_id, item in answer.primary.items()
                    if item.kind == "result"
                }
                expected = Counter({
                    (_INTENTS[row], _INTENTS[column]): count
                    for row, column, count in answer.nonzero_cells
                })
                self.assertEqual(
                    Counter((_LABELS[sample_id], label) for sample_id, label in predictions.items()),
                    expected,
                )
                self.assertEqual(
                    tuple(i for i in predictions if predictions[i] == _LABELS[i]), answer.correct_ids,
                )
                self.assertEqual(
                    tuple(i for i in predictions if predictions[i] != _LABELS[i]), answer.incorrect_ids,
                )
                self.assertEqual(sum(answer.primary_counts), len(_IDS))
                evaluated = len(predictions)
                accuracy = Fraction(len(answer.correct_ids), evaluated) if evaluated else None
                self.assertEqual(accuracy, answer.accuracy)
                f1_scores = []
                for intent in _INTENTS:
                    matching_ids = {i for i in predictions if predictions[i] == _LABELS[i] == intent}
                    occurrences = sum(int(_LABELS[i] == intent) + int(label == intent)
                                      for i, label in predictions.items())
                    f1_scores.append(Fraction(2 * len(matching_ids), occurrences) if occurrences else None)
                macro_f1 = sum(f1_scores) / len(_INTENTS) if None not in f1_scores else None
                self.assertEqual(macro_f1, answer.macro_f1)
                if answer.baseline_delta is not None:
                    self.assertEqual(
                        ((accuracy - Fraction(1, 8)) * 100, (macro_f1 - Fraction(1, 36)) * 100),
                        answer.baseline_delta,
                    )
        partial = _known_answers()["partial"].primary
        self.assertIs(type(partial[_IDS[4]].payload), Result)
        self.assertEqual(partial[_IDS[4]].payload.response, "")
        self.assertEqual(partial[_IDS[4]].payload.intent, "BOT_IDENTITY")
        self.assertEqual(partial[_IDS[5]].payload.intent, "GREETING")


class DevelopmentEvaluationTests(unittest.TestCase):
    def setUp(self):
        try:
            self.core = import_module(_CORE_MODULE)
        except ModuleNotFoundError as error:
            if error.name != _CORE_MODULE:
                raise
            self.fail(f"Approved Evaluation Core is not implemented: {_CORE_MODULE}.evaluate_development")

    def run_core(self, primary, evidence, *, samples=None):
        sample_rows = _samples() if samples is None else samples
        result = self.core.evaluate_development(
            tuple(self.core.EvaluationSample(*row) for row in sample_rows),
            {sample_id: item.outcome(self.core) for sample_id, item in primary.items()},
            {sample_id: item.outcome(self.core) for sample_id, item in evidence.items()},
        )
        self.assertIsInstance(result, Mapping)
        self.assertIsInstance(result["samples"], Mapping)
        self.assertEqual(set(result["samples"]), {row[0] for row in sample_rows})
        return result

    def assert_metric(self, metric, expected, *, status=None, denominator=None):
        expected_status = status or ("not_computable" if expected is None else "computed")
        self.assertEqual(metric["status"], expected_status)
        value = metric["value"]
        if expected is None:
            self.assertIsNone(value)
        elif type(value) is float:
            self.assertAlmostEqual(value, float(expected), places=12)
        else:
            self.assertIn(type(value), (Fraction, int))
            self.assertEqual(value, expected)
        if denominator is not None:
            self.assertEqual(metric["denominator"], denominator)

    def assert_scores_suppressed(self, result, reason):
        self.assertIn(reason, result["suppression_reasons"])
        for key in ("accuracy", "macro_f1"):
            self.assert_metric(result["full_set_metrics"][key], None, status="suppressed")
        for key in ("accuracy_delta", "macro_f1_delta"):
            self.assert_metric(result["baseline_comparison"][key], None, status="suppressed")
        self.assertNotIn("official_gate", result)

    def check_answer(self, name):
        answer = _known_answers()[name]
        result = self.run_core(answer.primary, answer.primary)
        metrics = result["primary_metrics"]
        evaluated = len(answer.correct_ids) + len(answer.incorrect_ids)
        expected_counts = dict(zip(
            ("correct", "incorrect", "runtime_exception", "invalid_result_or_contract_failure"),
            answer.primary_counts, strict=True,
        ))
        self.assertEqual(metrics["classification_counts"], expected_counts)
        self.assertEqual(metrics["coverage"], {"evaluated": evaluated, "total": 32})
        self.assertEqual(metrics["correct"], len(answer.correct_ids))
        self.assertEqual(metrics["incorrect"], len(answer.incorrect_ids))
        self.assertEqual(metrics["unscorable"], 32 - evaluated)
        self.assertEqual(metrics["missing_primary_count"], 0)
        rows = result["samples"]
        self.assertEqual({i for i, row in rows.items() if row["intent_status"] == "correct"},
                         set(answer.correct_ids))
        self.assertEqual({i for i, row in rows.items() if row["intent_status"] == "incorrect"},
                         set(answer.incorrect_ids))
        self.assertEqual({i for i, row in rows.items() if row["intent_status"] == "unscorable"},
                         set(_IDS) - set(answer.correct_ids) - set(answer.incorrect_ids))
        matrix = metrics["confusion_matrix"]
        self.assertEqual(tuple(matrix), _INTENTS)
        nonzero = {(row, column): count for row, column, count in answer.nonzero_cells}
        for row_index, expected in enumerate(_INTENTS):
            self.assertEqual(tuple(matrix[expected]), _INTENTS)
            for column_index, predicted in enumerate(_INTENTS):
                count = matrix[expected][predicted]
                self.assertIs(type(count), int)
                self.assertEqual(count, nonzero.get((row_index, column_index), 0))
        self.assertEqual(sum(sum(row.values()) for row in matrix.values()), evaluated)
        self.assert_metric(metrics["accuracy"], answer.accuracy)
        self.assert_metric(metrics["macro_f1"], answer.macro_f1)
        if answer.baseline_delta is None:
            self.assert_scores_suppressed(result, "incomplete_coverage")
        else:
            self.assertEqual(result["reproducibility"]["status"], "match")
            self.assert_metric(result["full_set_metrics"]["accuracy"], answer.accuracy)
            self.assert_metric(result["full_set_metrics"]["macro_f1"], answer.macro_f1)
            for key, expected in zip(
                ("accuracy_delta", "macro_f1_delta"), answer.baseline_delta, strict=True,
            ):
                self.assert_metric(result["baseline_comparison"][key], expected)
        return result

    def assert_per_intent(self, row, supports, denominators, values):
        self.assertEqual(
            tuple(row[key] for key in ("dataset_support", "evaluated_support", "predicted_support")), supports,
        )
        for key, value, denominator in zip(
            ("precision", "recall", "f1"), values, denominators, strict=True,
        ):
            self.assert_metric(row[key], value, denominator=denominator)

    def test_always_unknown_known_answer_and_zero_denominators(self):
        per_intent = self.check_answer("always_unknown")["primary_metrics"]["per_intent"]
        for intent in _INTENTS:
            with self.subTest(intent=intent):
                if intent == "UNKNOWN":
                    self.assert_per_intent(per_intent[intent], (4, 4, 32), (32, 4, 36),
                                           (Fraction(1, 8), 1, Fraction(2, 9)))
                else:
                    self.assert_per_intent(per_intent[intent], (4, 4, 0), (0, 4, 4), (None, 0, 0))

    def test_perfect_known_answer_has_unit_metrics_for_each_intent(self):
        per_intent = self.check_answer("perfect")["primary_metrics"]["per_intent"]
        for intent in _INTENTS:
            with self.subTest(intent=intent):
                self.assert_per_intent(per_intent[intent], (4, 4, 4), (4, 4, 8), (1, 1, 1))

    def test_mixed_known_answer_uses_expected_rows_and_predicted_columns(self):
        per_intent = self.check_answer("mixed")["primary_metrics"]["per_intent"]
        for intent in _INTENTS:
            with self.subTest(intent=intent):
                match intent:
                    case "GREETING":
                        self.assert_per_intent(per_intent[intent], (4, 4, 5), (5, 4, 9),
                                               (Fraction(3, 5), Fraction(3, 4), Fraction(2, 3)))
                    case "HELP":
                        self.assert_per_intent(per_intent[intent], (4, 4, 2), (2, 4, 6),
                                               (Fraction(1, 2), Fraction(1, 4), Fraction(1, 3)))
                    case "UNKNOWN":
                        self.assert_per_intent(per_intent[intent], (4, 4, 5), (5, 4, 9),
                                               (Fraction(4, 5), 1, Fraction(8, 9)))
                    case _:
                        self.assert_per_intent(per_intent[intent], (4, 4, 4), (4, 4, 8), (1, 1, 1))

    def test_partial_known_answer_retains_computable_metrics_and_suppresses_full_set(self):
        result = self.check_answer("partial")
        per_intent = result["primary_metrics"]["per_intent"]
        self.assert_per_intent(per_intent["GREETING"], (4, 0, 1), (1, 0, 1), (0, None, 0))
        for intent in ("BOT_IDENTITY", "HELP"):
            self.assert_per_intent(per_intent[intent], (4, 4, 3), (3, 4, 7),
                                   (1, Fraction(3, 4), Fraction(6, 7)))
        self.assert_per_intent(per_intent["UNKNOWN"], (4, 4, 5), (5, 4, 9),
                               (Fraction(4, 5), 1, Fraction(8, 9)))
        for intent in ("BOT_CAPABILITIES", "THANKS", "FAREWELL", "EMPTY_INPUT"):
            self.assert_per_intent(per_intent[intent], (4, 4, 4), (4, 4, 8), (1, 1, 1))
        self.assertEqual(result["samples"][_IDS[0]]["primary_status"], "runtime_exception")
        self.assertEqual(result["samples"][_IDS[3]]["intent_status"], "unscorable")
        for sample_id, status in ((_IDS[4], "correct"), (_IDS[5], "incorrect")):
            row = result["samples"][sample_id]
            self.assertEqual(row["intent_status"], status)
            self.assertEqual(row["primary_status"], "invalid_result_or_contract_failure")
            self.assertIn("invalid_response", row["contract_issues"])

    def test_all_failures_known_answer_never_divides_by_zero(self):
        result = self.check_answer("all_failures")
        for intent, row in result["primary_metrics"]["per_intent"].items():
            with self.subTest(intent=intent):
                self.assert_per_intent(row, (4, 0, 0), (0, 0, 0), (None, None, None))

    def test_correct_intent_with_invalid_response_retains_full_intent_coverage(self):
        result = self.check_answer("complete_with_contract_failure")
        row = result["samples"][_IDS[4]]
        self.assertEqual(row["intent_status"], "correct")
        self.assertEqual(row["primary_status"], "invalid_result_or_contract_failure")
        self.assertIn("invalid_response", row["contract_issues"])

    def test_correct_intent_with_invalid_rule_id_is_eligible_independently(self):
        primary = _known_answers()["perfect"].primary.copy()
        outcome = _result("BOT_IDENTITY")
        object.__setattr__(outcome.payload, "rule_id", "INVALID ID")
        primary[_IDS[4]] = replace(outcome, issues=("invalid_rule_id",))
        result = self.run_core(primary, primary)
        self.assertEqual(result["primary_metrics"]["coverage"], {"evaluated": 32, "total": 32})
        row = result["samples"][_IDS[4]]
        self.assertEqual(row["intent_status"], "correct")
        self.assertEqual(row["primary_status"], "invalid_result_or_contract_failure")
        self.assertIn("invalid_rule_id", row["contract_issues"])

    def test_one_null_f1_makes_macro_f1_not_computable(self):
        primary = _known_answers()["perfect"].primary.copy()
        for sample_id in _IDS[:4]:
            primary[sample_id] = OutcomeFixture("exception", _error_fixture())
        result = self.run_core(primary, primary)
        metrics = result["primary_metrics"]
        self.assertEqual(metrics["coverage"], {"evaluated": 28, "total": 32})
        self.assert_metric(metrics["per_intent"]["GREETING"]["f1"], None, denominator=0)
        for intent in _INTENTS[1:]:
            self.assert_metric(metrics["per_intent"][intent]["f1"], 1, denominator=8)
        self.assert_metric(metrics["macro_f1"], None)
        self.assert_scores_suppressed(result, "incomplete_coverage")

    def test_identical_public_results_match_without_internal_instrumentation(self):
        primary = _known_answers()["perfect"].primary
        # Construct separate Result objects, including results whose rule_id is None.
        evidence = {i: replace(outcome, payload=replace(outcome.payload)) for i, outcome in primary.items()}
        self.assertIsNot(primary[_IDS[0]].payload, evidence[_IDS[0]].payload)
        self.assertIsNone(primary[_IDS[-1]].payload.rule_id)
        result = self.run_core(primary, evidence)
        self.assertEqual(result["reproducibility"]["status"], "match")
        self.assertFalse(result["suppression_reasons"])
        self.assertNotIn("official_gate", result)
        for row in result["samples"].values():
            self.assertEqual(row["public_comparison"]["status"], "match")

    def test_identical_exception_snapshots_match_across_separate_calls(self):
        primary = _known_answers()["perfect"].primary.copy()
        evidence = primary.copy()
        first, second = _error_fixture(), _error_fixture()
        self.assertIsNot(first, second)
        primary[_IDS[0]] = OutcomeFixture("exception", first)
        evidence[_IDS[0]] = OutcomeFixture("exception", second)
        result = self.run_core(primary, evidence)
        self.assertEqual(result["reproducibility"]["status"], "match")
        row = result["samples"][_IDS[0]]
        self.assertEqual(row["primary_status"], "runtime_exception")
        self.assertEqual(row["public_comparison"]["status"], "match")
        self.assertEqual(result["primary_metrics"]["unscorable"], 1)

    def test_exception_snapshot_mismatch_checks_type_message_position_and_cause(self):
        primary = _known_answers()["perfect"].primary.copy()
        exception = _error_fixture()
        primary[_IDS[0]] = OutcomeFixture("exception", exception)
        changes = {
            "exception_type": replace(exception, exception_type="builtins.TypeError"),
            "message": replace(exception, message="different fixture message"),
            "raw_code_point_offset": replace(exception, offset=2),
            "cause_chain": replace(exception, causes=(ExceptionFixture("builtins.KeyError", "fixture cause"),)),
        }
        for field, different in changes.items():
            with self.subTest(field=field):
                evidence = {**primary, _IDS[0]: OutcomeFixture("exception", different)}
                result = self.run_core(primary, evidence)
                self.assertEqual(result["reproducibility"]["status"], "mismatch")
                comparison = result["samples"][_IDS[0]]["public_comparison"]
                self.assertEqual(comparison["status"], "mismatch")
                self.assertIn(field, comparison["differing_fields"])
                self.assert_scores_suppressed(result, "reproducibility_mismatch")

    def test_result_and_exception_mismatch_does_not_replace_either_primary_kind(self):
        correct = _known_answers()["perfect"].primary
        error = {**correct, _IDS[0]: OutcomeFixture("exception", _error_fixture())}
        for primary, evidence, status, scored in (
            (correct, error, "correct", 32),
            (error, correct, "runtime_exception", 31),
        ):
            with self.subTest(primary=status):
                result = self.run_core(primary, evidence)
                row = result["samples"][_IDS[0]]
                self.assertEqual(row["primary_status"], status)
                self.assertEqual(row["public_comparison"]["status"], "mismatch")
                self.assertEqual(result["reproducibility"]["status"], "mismatch")
                self.assertEqual(result["primary_metrics"]["coverage"]["evaluated"], scored)
                self.assert_metric(result["primary_metrics"]["accuracy"], 1)
                self.assert_scores_suppressed(result, "reproducibility_mismatch")

    def test_each_public_field_mismatch_keeps_primary_result_and_metrics(self):
        primary = _known_answers()["perfect"].primary
        first = primary[_IDS[0]]
        for field, changed in (
            ("intent", "THANKS"), ("response", "ข้อความต่างกัน"), ("rule_id", "fixture.other"),
        ):
            with self.subTest(field=field):
                evidence = {**primary, _IDS[0]: replace(first, payload=replace(first.payload, **{field: changed}))}
                result = self.run_core(primary, evidence)
                row = result["samples"][_IDS[0]]
                self.assertEqual(row["primary_result"][field], getattr(first.payload, field))
                self.assertEqual(row["evidence_result"][field], changed)
                self.assertEqual(row["intent_status"], "correct")
                self.assertEqual(row["public_comparison"]["status"], "mismatch")
                self.assertEqual(tuple(row["public_comparison"]["differing_fields"]), (field,))
                self.assertEqual(result["reproducibility"]["status"], "mismatch")
                self.assert_metric(result["primary_metrics"]["accuracy"], 1)
                self.assert_metric(result["primary_metrics"]["macro_f1"], 1)
                self.assert_scores_suppressed(result, "reproducibility_mismatch")

    def test_no_evidence_missing_key_and_explicit_missing_are_not_verified(self):
        primary = _known_answers()["perfect"].primary
        incomplete = {i: item for i, item in primary.items() if i != _IDS[0]}
        for evidence in (
            {}, incomplete, {**incomplete, _IDS[0]: OutcomeFixture("missing", "fixture missing evidence")},
        ):
            with self.subTest(evidence_count=len(evidence), explicit=_IDS[0] in evidence):
                result = self.run_core(primary, evidence)
                self.assertEqual(result["reproducibility"]["status"], "not_verified")
                self.assertEqual(result["samples"][_IDS[0]]["public_comparison"]["status"], "not_verified")
                self.assertEqual(result["primary_metrics"]["coverage"], {"evaluated": 32, "total": 32})
                self.assert_metric(result["primary_metrics"]["macro_f1"], 1)
                self.assert_scores_suppressed(result, "reproducibility_not_verified")

    def test_missing_primary_key_or_outcome_is_unscorable_even_with_evidence(self):
        evidence = _known_answers()["perfect"].primary
        incomplete = {i: item for i, item in evidence.items() if i != _IDS[0]}
        for primary in (
            incomplete, {**incomplete, _IDS[0]: OutcomeFixture("missing", "fixture missing primary")},
        ):
            with self.subTest(explicit=_IDS[0] in primary):
                result = self.run_core(primary, evidence)
                metrics = result["primary_metrics"]
                self.assertEqual(metrics["coverage"], {"evaluated": 31, "total": 32})
                self.assertEqual((metrics["correct"], metrics["incorrect"], metrics["unscorable"]), (31, 0, 1))
                self.assertEqual(metrics["missing_primary_count"], 1)
                row = result["samples"][_IDS[0]]
                self.assertEqual(row["intent_status"], "unscorable")
                self.assertEqual(row["primary_status"], "missing")
                self.assertEqual(row["public_comparison"]["status"], "not_verified")
                self.assertEqual(result["reproducibility"]["status"], "not_verified")
                self.assert_per_intent(metrics["per_intent"]["GREETING"], (4, 3, 3), (3, 3, 6), (1, 1, 1))
                self.assertEqual(metrics["confusion_matrix"]["GREETING"]["GREETING"], 3)
                self.assertEqual(sum(sum(r.values()) for r in metrics["confusion_matrix"].values()), 31)
                self.assert_metric(metrics["accuracy"], 1)
                self.assert_scores_suppressed(result, "incomplete_coverage")
                self.assertIn("reproducibility_not_verified", result["suppression_reasons"])

    def test_mismatch_has_precedence_over_a_missing_comparison(self):
        primary = _known_answers()["perfect"].primary
        evidence = {i: item for i, item in primary.items() if i != _IDS[0]}
        evidence[_IDS[1]] = _result("THANKS")
        result = self.run_core(primary, evidence)
        self.assertEqual(result["samples"][_IDS[0]]["public_comparison"]["status"], "not_verified")
        self.assertEqual(result["samples"][_IDS[1]]["public_comparison"]["status"], "mismatch")
        self.assertEqual(result["reproducibility"]["status"], "mismatch")
        self.assert_scores_suppressed(result, "reproducibility_mismatch")

    def test_non_result_evidence_cannot_verify_the_three_public_fields(self):
        primary = _known_answers()["perfect"].primary
        invalid = OutcomeFixture("invalid_result", "builtins.dict", ("invalid_result_type",))
        result = self.run_core(primary, {**primary, _IDS[0]: invalid})
        self.assertEqual(result["samples"][_IDS[0]]["public_comparison"]["status"], "not_verified")
        self.assertEqual(result["reproducibility"]["status"], "not_verified")
        self.assert_scores_suppressed(result, "reproducibility_not_verified")

    def test_core_rejects_duplicate_sample_and_unknown_outcome_ids(self):
        primary = _known_answers()["perfect"].primary
        samples = _samples()
        for sample_rows, primary_rows, evidence_rows, invalid_id in (
            ((*samples, samples[0]), primary, primary, _IDS[0]),
            (samples, {**primary, "unlinked-primary": _result("HELP")}, primary, "unlinked-primary"),
            (samples, primary, {**primary, "unlinked-evidence": _result("HELP")}, "unlinked-evidence"),
        ):
            with self.subTest(sample_id=invalid_id):
                with self.assertRaisesRegex(ValueError, invalid_id):
                    self.run_core(primary_rows, evidence_rows, samples=sample_rows)

    def test_core_is_pure_and_report_data_is_deterministic_by_id(self):
        primary = _known_answers()["mixed"].primary
        evidence = primary.copy()
        sample_rows = _samples()
        reversed_primary = dict(reversed(tuple(primary.items())))
        with (
            patch("thai_ai.engine.process_text", side_effect=AssertionError("Core called Engine")),
            patch("pathlib.Path.read_bytes", side_effect=AssertionError("Core read a file")),
            patch("pathlib.Path.read_text", side_effect=AssertionError("Core read a file")),
            patch("subprocess.run", side_effect=AssertionError("Core ran a subprocess")),
        ):
            first = self.run_core(primary, evidence, samples=sample_rows)
            second = self.run_core(reversed_primary, reversed_primary, samples=sample_rows[::-1])
        self.assertEqual(first, second)
        self.assertEqual(tuple(first["samples"]), _IDS)
        self.assertEqual(tuple(second["samples"]), _IDS)
        self.assertEqual(tuple(first["primary_metrics"]["confusion_matrix"]), _INTENTS)
