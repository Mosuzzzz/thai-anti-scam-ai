"""TASK-021 surface normalization: owner Expected Results and canonical-view contract."""

from pathlib import Path
import unittest

from scripts.evaluate_baseline import parse_dataset_json
from tests.runtime_fixtures import load_response_templates
from thai_ai.candidates import collect_candidates
from thai_ai.engine import process_text
from thai_ai.matching import _DEFAULT_RULES
from thai_ai.registry import RuleRegistry
from thai_ai.resolver import decide


_ROOT = Path(__file__).resolve().parents[1]
_AMENDMENT = parse_dataset_json(
    (_ROOT / "datasets/regression/v0.1-task-021-amendment.json").read_text(encoding="utf-8"))
_OWNER = _AMENDMENT["owner_expected_results"]
_TEMPLATES = load_response_templates()
_DEVELOPMENT = parse_dataset_json(
    (_ROOT / "datasets/development/v0.1.json").read_text(encoding="utf-8"))


def _expected_intents() -> dict[str, str]:
    """Owner labels; label_issues take precedence over unnatural for shared inputs."""
    expected = {}
    for item in _OWNER["adversarial"]:
        expected[item["input"]] = item["proposed_intent"]
    for text in _AMENDMENT["unnatural_guards"]:
        expected[text] = "UNKNOWN"
    for item in _AMENDMENT["existing_guards"]:
        expected[item["input"]] = item["expected_intent"]
    for item in _OWNER["label_issues"]:
        expected[item["input"]] = item["suggested_intent"]
    return expected


def _surface():
    # Imported lazily so the other tests in this module still report on a missing module.
    from thai_ai import surface
    return surface


class OwnerExpectedResultTests(unittest.TestCase):
    def test_owner_expected_intents(self):
        expected = _expected_intents()
        self.assertEqual(len(expected), 36)
        for text, intent in expected.items():
            with self.subTest(text=text):
                result = process_text(text)
                self.assertEqual(result.intent, intent)
                if intent == "UNKNOWN":
                    self.assertIsNone(result.rule_id)

    def test_unknown_cases_use_the_no_match_template(self):
        no_match = _AMENDMENT["no_match"]
        for text, intent in _expected_intents().items():
            if intent != "UNKNOWN":
                continue
            with self.subTest(text=text):
                result, decision = process_text(text), decide(text)
                self.assertEqual(
                    (result.intent, result.rule_id, decision.path, result.response),
                    (no_match["expected_intent"], no_match["rule_id"], no_match["path"],
                     _TEMPLATES[no_match["response_template"]]["text"]),
                )

    def test_greeting_cases_with_evidence_in_matching_text(self):
        for case in _AMENDMENT["greeting_cases"]:
            with self.subTest(case_id=case["case_id"]):
                raw = case["input"]
                result, decision, collection = process_text(raw), decide(raw), collect_candidates(raw)
                self.assertEqual(
                    (result.intent, result.rule_id, decision.path, result.response),
                    (case["expected_intent"], case["rule_id"], case["path"],
                     _TEMPLATES[case["response_template"]]["text"]),
                )
                self.assertEqual(collection.matching_text, raw)
                self.assertEqual(collection.candidates, decision.evidence.candidates)
                self.assertEqual(
                    [[c.rule_id, c.intent, list(span)] for c in collection.candidates for span in c.spans],
                    case["candidates"],
                )
                self.assertEqual(decision.selection_basis, case["selection_basis"])
                self.assertEqual(
                    [[e.category, e.rule_id, list(e.span), e.typed, e.canonical]
                     for e in decision.evidence.surface_edits],
                    case["surface_edits"],
                )

    def test_request_frame_phrases_belong_to_greeting_direct(self):
        registry = RuleRegistry(_DEFAULT_RULES)
        for phrase in _AMENDMENT["request_frame_phrases"]:
            with self.subTest(phrase=phrase):
                owners = [rule.rule_id for rule in registry.rules if phrase in rule.phrases]
                self.assertEqual(owners, ["greeting.direct"])
                self.assertEqual(process_text(phrase).rule_id, "greeting.direct")


class CanonicalViewContractTests(unittest.TestCase):
    def test_greeting_cases_canonical_text_and_edits(self):
        surface = _surface()
        for case in _AMENDMENT["greeting_cases"]:
            with self.subTest(case_id=case["case_id"]):
                view = surface.canonicalize(case["input"])
                self.assertEqual(view.matching_text, case["input"])
                self.assertEqual(view.canonical_text, case["canonical_text"])
                self.assertEqual(
                    [[e.category, e.rule_id, list(e.span), e.typed, e.canonical] for e in view.edits],
                    case["surface_edits"],
                )
                self.assertEqual(view.to_matching_span((0, len(view.canonical_text))),
                                 (0, len(case["input"])))

    def test_text_without_variants_is_unchanged(self):
        surface = _surface()
        texts = [sample["input"] for sample in _DEVELOPMENT["samples"] if sample["input"].strip()]
        texts += [text for text in _expected_intents() if text not in ("ทักคับ", "ทักคับบบ")]
        for text in texts:
            with self.subTest(text=text):
                view = surface.canonicalize(text.strip())
                self.assertEqual((view.canonical_text, view.edits), (text.strip(), ()))
                self.assertEqual(view.to_matching_span((0, len(text.strip()))), (0, len(text.strip())))

    def test_canonicalization_is_idempotent(self):
        surface = _surface()
        for text in ("ทักคับ", "ทักคับบบ", "ทักคับ ชื่ออะไร", "ไม่ต้องช่วยคับ", "สวัสดีคับ"):
            with self.subTest(text=text):
                once = surface.canonicalize(text).canonical_text
                again = surface.canonicalize(once)
                self.assertEqual((again.canonical_text, again.edits), (once, ()))

    def test_edits_are_bounded_to_the_approved_positions(self):
        surface = _surface()
        # Not a segment-final particle, part of a word, or ทัก inside a longer segment.
        for text in ("บังคับ", "คับแคบ", "ทักไปแล้วนะ", "ทัก", "ทักทาย", "ทักคับนะ", "สวัสดีคะครับ",
                     "ครับบบ", "ดีคร้าบบบ"):
            with self.subTest(text=text):
                view = surface.canonicalize(text)
                self.assertEqual((view.canonical_text, view.edits), (text, ()))

    def test_guards_still_apply_to_the_canonical_view(self):
        for text in ("ไม่ต้องช่วยคับ", "เขาบอกว่าสวัสดีคับ"):
            with self.subTest(text=text):
                result = process_text(text)
                self.assertEqual((result.intent, result.rule_id), ("UNKNOWN", None))

    def test_surface_edits_are_empty_for_existing_paths(self):
        for text in ("สวัสดีครับ", "", "​", "เขาบอกว่าสวัสดี"):
            with self.subTest(text=text):
                self.assertEqual(decide(text).evidence.surface_edits, ())


if __name__ == "__main__":
    unittest.main()
