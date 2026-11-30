"""Regression outcomes specified in TASK-014-R2, including guard evidence."""

from operator import itemgetter
from pathlib import Path
import unittest

from scripts.evaluate_baseline import parse_dataset_json
from thai_ai.candidates import collect_candidates
from thai_ai.engine import process_text
from thai_ai.matching import _DEFAULT_RULES, _find_matches
from thai_ai.resolver import decide


_DATA = Path(__file__).resolve().parents[1] / "datasets/regression"
_AMENDMENT = parse_dataset_json((_DATA / "v0.1-task-014-amendment.json").read_text(encoding="utf-8"))
_R6 = parse_dataset_json((_DATA / "v0.1.json").read_text(encoding="utf-8"))
_TASK013 = parse_dataset_json((_DATA / "v0.1-task-013-amendment.json").read_text(encoding="utf-8"))
_TEMPLATES = {**_R6["response_templates"], **_TASK013["response_templates"]}
_CASES = [
    *_AMENDMENT["cases"],
    *(_AMENDMENT["no_match"] | case for case in _AMENDMENT["no_match_cases"]),
]
_BY_ID = {case["case_id"]: case for case in _CASES}


class ThaiLanguagePatternTests(unittest.TestCase):
    def test_public_results_and_decision_paths(self):
        for case in _CASES:
            with self.subTest(case_id=case["case_id"]):
                raw = case["input"]
                template = _TEMPLATES[case["response_template"]]
                result, decision = process_text(raw), decide(raw)
                self.assertEqual(
                    (result.intent, result.response, result.rule_id, decision.path),
                    (case["expected_intent"], template["text"], case["rule_id"], case["path"]),
                )
                self.assertEqual((result.intent, result.rule_id), (decision.intent, decision.rule_id))

    def test_candidate_spans_and_role_evidence(self):
        for case in _CASES:
            with self.subTest(case_id=case["case_id"]):
                raw = case["input"]
                collection, decision = collect_candidates(raw), decide(raw)
                self.assertEqual(collection.raw_text, raw)
                self.assertEqual(collection.matching_text, case.get("matching_text", raw))
                self.assertEqual(collection.candidates, decision.evidence.candidates)
                spans = [
                    [candidate.rule_id, candidate.intent, list(span)]
                    for candidate in collection.candidates
                    for span in candidate.spans
                ]
                self.assertEqual(spans, sorted(case["candidates"], key=itemgetter(0)))
                self.assertEqual(decision.selection_basis, case["selection_basis"])
                contexts = [
                    [context.source, list(context.context_span),
                     [[role.role, role.rule_id, list(role.span)] for role in context.roles]]
                    for context in decision.evidence.context
                ]
                self.assertEqual(contexts, case.get("role_evidence", []))

    def test_reported_and_guarded_matches_have_the_approved_scope_and_span(self):
        for case in _AMENDMENT["no_match_cases"]:
            if "scoped_matches" in case:
                with self.subTest(case_id=case["case_id"]):
                    matches = _find_matches(case["input"], _DEFAULT_RULES)
                    self.assertEqual(
                        [[match.rule.rule_id, match.scope, match.pair_side, list(match.span)]
                         for match in matches],
                        case["scoped_matches"],
                    )

    def test_c08_and_ambiguity_are_deterministic_when_rules_are_reordered(self):
        for case_id in ("L40", "R2-AMBIGUOUS-NEW"):
            with self.subTest(case_id=case_id):
                raw = _BY_ID[case_id]["input"]
                result, decision = process_text(raw), decide(raw)
                for rules in (_DEFAULT_RULES[::-1], _DEFAULT_RULES):
                    self.assertEqual(process_text(raw, rules=rules), result)
                    self.assertEqual(decide(raw, rules=rules), decision)

    def test_outer_padding_uses_the_same_matching_view_and_public_result(self):
        plain, padded = (_BY_ID[case_id]["input"] for case_id in ("L01", "L51"))
        self.assertEqual(process_text(plain), process_text(padded))
        self.assertEqual(decide(plain), decide(padded))
        self.assertEqual(collect_candidates(padded).matching_text, plain)
