"""Test-first coverage of the TASK-013 conversational amendment."""

import json
from pathlib import Path
import unittest

from scripts.development_runner import _mapped_inputs, _read_inputs
from tests.runtime_fixtures import load_response_templates
from thai_ai.candidates import collect_candidates
from thai_ai.engine import process_text
from thai_ai.matching import _DEFAULT_RULES, _find_matches
from thai_ai.registry import RuleRegistry
from thai_ai.resolver import decide
from thai_ai.response import _TemplateRegistry


_ROOT = Path(__file__).resolve().parents[1]
_DATA = _ROOT / "datasets/regression"
_R6 = json.loads((_DATA / "v0.1.json").read_bytes())["response_templates"]
_AMENDMENT = json.loads((_DATA / "v0.1-task-013-amendment.json").read_bytes())
_APPROVED = load_response_templates()
_CASES = {case["case_id"]: case for case in _AMENDMENT["cases"]}
_CAPABILITY = _CASES["COV-CAPABILITIES"]
_HELP = _CASES["COV-HELP"]


class ConversationalCoverageTests(unittest.TestCase):
    def assert_amended_result(self, case, *, rules=None):
        result = process_text(case["input"]) if rules is None else process_text(case["input"], rules=rules)
        self.assertEqual(result.intent, case["expected_intent"])
        self.assertEqual(result.response, _APPROVED[case["response_template"]]["text"])
        self.assertEqual(result.rule_id, case["rule_id"])

    def test_approved_identity_template_through_the_engine(self):
        self.assert_amended_result(_CASES["COV-IDENTITY"])
        result = process_text("คุณเป็นบอตใช่ไหม")
        self.assertEqual(result.response, _APPROVED["identity"]["text"])
        self.assertEqual(result.rule_id, "identity.bot-reference")

    def test_exact_short_capabilities_request_through_the_engine(self):
        self.assert_amended_result(_CAPABILITY)

    def test_exact_short_help_request_through_the_engine(self):
        self.assert_amended_result(_HELP)

    def test_short_requests_have_one_candidate_and_the_expected_registered_winner(self):
        registry = RuleRegistry(_DEFAULT_RULES)
        for case in (_CAPABILITY, _HELP):
            text, rule_id = case["input"], case["rule_id"]
            with self.subTest(case_id=case["case_id"]):
                candidates = collect_candidates(text).candidates
                self.assertEqual(
                    [(candidate.rule_id, candidate.intent, candidate.spans) for candidate in candidates],
                    [(rule_id, case["expected_intent"], ((0, len(text)),))],
                )
                rule = registry.by_id[rule_id]
                self.assertEqual((rule.intent, rule.priority, rule.specificity),
                                 (case["expected_intent"], 0, 1))
                self.assertIn(text, rule.phrases)
                self.assertEqual(decide(text).winner, candidates[0])

    def test_two_direct_intents_keep_the_existing_ambiguity_policy(self):
        text = f'{_CAPABILITY["input"]} {_HELP["input"]}'
        self.assertEqual({candidate.rule_id for candidate in collect_candidates(text).candidates},
                         {_CAPABILITY["rule_id"], _HELP["rule_id"]})
        for rules in (_DEFAULT_RULES, _DEFAULT_RULES[::-1]):
            result = process_text(text, rules=rules)
            self.assertEqual((result.intent, result.response, result.rule_id),
                             ("UNKNOWN", _APPROVED["unknown_ambiguity"]["text"], None))

    def test_existing_reported_speech_guard_filters_each_new_literal(self):
        for case in (_CAPABILITY, _HELP):
            text = f'เขาพูดว่า “{case["input"]}”'
            with self.subTest(case_id=case["case_id"]):
                self.assertEqual([(match.rule.rule_id, match.scope) for match in _find_matches(text, _DEFAULT_RULES)],
                                 [(case["rule_id"], "reported")])
                self.assertEqual(collect_candidates(text).candidates, ())
                self.assertEqual(process_text(text).intent, "UNKNOWN")

    def test_negative_and_third_party_inputs_stay_unknown(self):
        for text in ("ไม่ต้องช่วยครับ", "ไม่ต้องช่วยหน่อยครับ", "เขาช่วยหน่อยครับ",
                     "เขาช่วยอะไรได้บ้าง", "ขอให้เขาช่วยหน่อยครับ", "ช่วย"):
            with self.subTest(text=text):
                self.assertEqual(collect_candidates(text).candidates, ())
                result = process_text(text)
                self.assertEqual((result.intent, result.response, result.rule_id),
                                 ("UNKNOWN", _APPROVED["unknown_no_match"]["text"], None))

    def test_short_help_opening_does_not_override_a_following_guarded_request(self):
        for suffix, scope in (("แต่ยังไม่ต้องช่วย", "negated"),
                              ("ช่วยบอกสูตรทำขนมครกหน่อย", "specific_request")):
            text = f'{_HELP["input"]} {suffix}'
            with self.subTest(scope=scope):
                raw_matches = _find_matches(text, _DEFAULT_RULES)
                self.assertIn((_HELP["rule_id"], "direct", "opening"),
                              [(match.rule.rule_id, match.scope, match.pair_side) for match in raw_matches])
                self.assertIn(("help.general", scope, "following"),
                              [(match.rule.rule_id, match.scope, match.pair_side) for match in raw_matches])
                self.assertEqual(collect_candidates(text).candidates, ())
                result = process_text(text)
                self.assertEqual((result.intent, result.response, result.rule_id),
                                 ("UNKNOWN", _APPROVED["unknown_no_match"]["text"], None))

    def test_repeated_and_reordered_rules_are_deterministic(self):
        for case in _CASES.values():
            with self.subTest(case_id=case["case_id"]):
                for rules in (_DEFAULT_RULES, _DEFAULT_RULES[::-1], _DEFAULT_RULES):
                    self.assert_amended_result(case, rules=rules)

    def test_preserved_conversational_intents(self):
        for text, expected in (
            ("สวัสดีครับ", "GREETING"), ("ดีครับ", "UNKNOWN"),
            ("คุณคือใคร", "BOT_IDENTITY"), ("ผมเป็นใคร", "UNKNOWN"),
            ("คุณทำอะไรได้บ้าง", "BOT_CAPABILITIES"), ("ขอบคุณครับ", "THANKS"),
            ("ลาก่อน", "FAREWELL"), ("ทักทายครับ", "GREETING"),
        ):
            with self.subTest(text=text):
                self.assertEqual(process_text(text).intent, expected)

    def test_live_template_registry_uses_only_the_amended_identity_wording(self):
        active = {(item["intent"], item["path"]): item["text"] for item in _APPROVED.values()}
        archived = {**active, ("BOT_IDENTITY", "matched"): _R6["identity"]["text"]}
        with self.assertRaisesRegex(RuntimeError, "^invalid_template_configuration: BOT_IDENTITY/matched"):
            _TemplateRegistry(archived)
        self.assertEqual(_TemplateRegistry(active).get("BOT_IDENTITY", "matched"),
                         _AMENDMENT["response_templates"]["identity"]["text"])

    def test_development_evaluator_uses_ordered_response_amendments(self):
        _, expectations = _mapped_inputs(_read_inputs(_ROOT))
        self.assertEqual(len(expectations), 32)
        for index in range(5, 9):
            with self.subTest(sample=index):
                self.assertEqual(expectations[f"DEV-V01-{index:03d}"]["template_text"],
                                 _AMENDMENT["response_templates"]["identity"]["text"])
        for index, template_id in ((9, "capabilities"), (21, "help"), (25, "unknown_no_match")):
            with self.subTest(template=template_id):
                self.assertEqual(expectations[f"DEV-V01-{index:03d}"]["template_text"],
                                 _APPROVED[template_id]["text"])
