"""TASK-015 acceptance cases from independently specified semantic contrasts."""

from operator import itemgetter
from pathlib import Path
import unittest

from scripts.evaluate_baseline import parse_dataset_json
from tests.runtime_fixtures import load_response_templates
from thai_ai.candidates import collect_candidates
from thai_ai.engine import process_text
from thai_ai.matching import _DEFAULT_RULES, _find_matches
from thai_ai.registry import RuleRegistry
from thai_ai.resolver import decide


_DATA = Path(__file__).resolve().parents[1] / "datasets/regression"
_AMENDMENT = parse_dataset_json((_DATA / "v0.1-task-015-amendment.json").read_text(encoding="utf-8"))
_TEMPLATES = load_response_templates()
_CASES = [
    *_AMENDMENT["cases"],
    *(_AMENDMENT["no_match"] | case for case in _AMENDMENT["no_match_cases"]),
]
_BY_ID = {case["case_id"]: case for case in _CASES}


class ThaiSemanticPatternTests(unittest.TestCase):
    def test_public_result_and_decision_path(self):
        for case in _CASES:
            with self.subTest(case_id=case["case_id"]):
                raw = case["input"]
                result, decision = process_text(raw), decide(raw)
                template = _TEMPLATES[case["response_template"]]
                self.assertEqual(
                    (result.intent, result.rule_id, decision.path, result.response),
                    (case["expected_intent"], case["rule_id"], case["path"], template["text"]),
                )
                self.assertEqual((decision.intent, decision.rule_id), (result.intent, result.rule_id))

    def test_candidate_spans_and_role_evidence(self):
        for case in _CASES:
            with self.subTest(case_id=case["case_id"]):
                raw = case["input"]
                collection, decision = collect_candidates(raw), decide(raw)
                self.assertEqual((collection.raw_text, collection.matching_text), (raw, raw))
                self.assertEqual(collection.candidates, decision.evidence.candidates)
                self.assertEqual(
                    [[candidate.rule_id, candidate.intent, list(span)]
                     for candidate in collection.candidates for span in candidate.spans],
                    sorted(case["candidates"], key=itemgetter(0)),
                )
                self.assertEqual(decision.selection_basis, case["selection_basis"])
                self.assertEqual(
                    [[context.source, list(context.context_span),
                      [[role.role, role.rule_id, list(role.span)] for role in context.roles]]
                     for context in decision.evidence.context],
                    case.get("role_evidence", []),
                )

    def test_quoted_and_guarded_matches_have_the_expected_scope(self):
        for case in _AMENDMENT["no_match_cases"]:
            if "scoped_matches" in case:
                with self.subTest(case_id=case["case_id"]):
                    matches = _find_matches(case["input"], _DEFAULT_RULES)
                    self.assertEqual(
                        [[match.rule.rule_id, match.scope, match.pair_side, list(match.span)]
                         for match in matches],
                        case["scoped_matches"],
                    )

    def test_registry_keeps_metadata_and_owns_approved_phrases(self):
        registry = RuleRegistry(_DEFAULT_RULES)
        for rule_id, metadata in _AMENDMENT["rule_metadata"].items():
            with self.subTest(rule_id=rule_id):
                rule = registry.by_id[rule_id]
                self.assertEqual([rule.intent, rule.priority, rule.specificity], metadata)
        for case_id in _AMENDMENT["approved_case_ids"]:
            with self.subTest(case_id=case_id):
                case = _BY_ID[case_id]
                owners = [rule.rule_id for rule in registry.rules if case["input"] in rule.phrases]
                self.assertEqual(owners, [case["rule_id"]])

    def test_approved_and_mixed_results_are_deterministic_when_rules_are_reordered(self):
        for case_id in (*_AMENDMENT["approved_case_ids"], "C20", "C21", "M01", "M02"):
            with self.subTest(case_id=case_id):
                raw = _BY_ID[case_id]["input"]
                result, decision = process_text(raw), decide(raw)
                for rules in (_DEFAULT_RULES[::-1], _DEFAULT_RULES):
                    self.assertEqual(process_text(raw, rules=rules), result)
                    self.assertEqual(decide(raw, rules=rules), decision)
