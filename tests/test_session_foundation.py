"""Session state and caller lifecycle cases from the R2.1 contract."""

from dataclasses import FrozenInstanceError, replace
from importlib import import_module
import unittest


class SessionTestCase(unittest.TestCase):
    def setUp(self):
        try:
            self.session = import_module("thai_ai.session")
        except ModuleNotFoundError as error:
            if error.name != "thai_ai.session":
                raise
            self.fail("R2.1 public module thai_ai.session is not implemented")

    def seeded_state(self, session_id="A"):
        api = self.session
        return api.SessionState(
            api.SessionVersion(session_id, 0, 1),
            api.NameFact("เมฆ", api.NameProvenance("A1", (6, 9), "name.introduce")),
        )


class CallerHarness:
    """One ordered, authorized caller for test fixtures only."""

    def __init__(self, state):
        self.state = state
        self.published = []

    def _accept(self, base, next_state):
        if self.state is None or self.state.version != base:
            return "STALE_TRANSITION"
        self.state = next_state
        return "ACCEPTED"

    def complete(self, transition):
        disposition = self._accept(transition.base, transition.next_state)
        if disposition == "ACCEPTED":
            self.published.append(transition.result.response)
        return disposition

    def complete_reset(self, base, next_state):
        return self._accept(base, next_state)

    def close(self):
        self.state = None


class StateFoundationTests(SessionTestCase):
    def test_new_session_has_exact_initial_state_and_isolated_identity(self):
        api = self.session
        self.assertEqual(api.new_session(session_id="A"), api.SessionState(api.SessionVersion("A", 0, 0), None))
        self.assertNotEqual(api.new_session(session_id="A"), api.new_session(session_id="B"))

    def test_reset_is_pure_and_always_advances_generation(self):
        api = self.session
        seeded = self.seeded_state()
        empty = api.reset_session(seeded, session_id="A")
        self.assertEqual(empty, api.SessionState(api.SessionVersion("A", 1, 0), None))
        self.assertEqual(seeded, self.seeded_state())
        self.assertEqual(api.reset_session(empty, session_id="A"),
                         api.SessionState(api.SessionVersion("A", 2, 0), None))

    def test_records_and_nested_fields_are_frozen(self):
        api = self.session
        seeded = self.seeded_state()
        evidence = api.DecisionEvidence("A2", api.Interpretation.RECALL, api.Owner.USER,
                                        "name.recall", api.Reason.FOUND, None, None, "A1", api.Outcome.KEEP)
        reply = api.SessionResult(api.Status.RECALLED, "คุณบอกให้ผมเรียกคุณว่า เมฆ ครับ", evidence)
        transition = api.TransitionResult(seeded.version, reply, seeded)
        for record, attribute in (
            (seeded.version, "revision"), (seeded.name_fact.provenance, "span"),
            (seeded.name_fact, "value"), (seeded, "name_fact"),
            (evidence, "reason"), (reply, "response"), (transition, "next_state"),
        ):
            with self.subTest(attribute=attribute), self.assertRaises(FrozenInstanceError):
                setattr(record, attribute, None)
        self.assertEqual(type(seeded.name_fact.provenance.span), tuple)
        self.assertNotIn("เมฆ", repr(transition))

    def test_metadata_uses_exact_builtin_strings_and_ascii_repertoire(self):
        api = self.session
        text_subclass = type("TextSubclass", (str,), {})
        for value in (None, 7, text_subclass("A"), "", "A B", "ก", "A\n", "A"*65):
            with self.subTest(value=value), self.assertRaisesRegex(
                api.InvalidSessionMetadataError, "^invalid_session_metadata$"
            ):
                api.new_session(session_id=value)
        for value in ("a", "_-Az09", "A"*64):
            with self.subTest(value=value):
                self.assertEqual(api.new_session(session_id=value).version.session_id, value)

    def test_request_session_and_turn_metadata_are_checked(self):
        api = self.session
        state = self.seeded_state("B")
        for session_id, turn_id in (("A", "t"), ("B", ""), ("B", "t\n"), ("B", "0"*65)):
            with self.subTest(session_id=session_id, turn_id=turn_id), self.assertRaisesRegex(
                api.InvalidSessionMetadataError, "^invalid_session_metadata$"
            ):
                api.transition("ผมชื่ออะไร", state, session_id=session_id, turn_id=turn_id)
        with self.assertRaisesRegex(api.InvalidSessionMetadataError, "^invalid_session_metadata$"):
            api.reset_session(state, session_id="A")

    def test_invalid_state_structure_and_version(self):
        api = self.session
        seeded = self.seeded_state()
        int_subclass = type("IntSubclass", (int,), {})
        cases = (
            {}, api.SessionState({}, None),
            api.SessionState(api.SessionVersion("A", True, 1), seeded.name_fact),
            api.SessionState(api.SessionVersion("A", -1, 1), seeded.name_fact),
            api.SessionState(api.SessionVersion("A", 0, True), seeded.name_fact),
            api.SessionState(api.SessionVersion("A", 0, int_subclass(1)), seeded.name_fact),
            api.SessionState(api.SessionVersion("A", 0, -1), seeded.name_fact),
            api.SessionState(api.SessionVersion("A", 0, 1), None),
            api.SessionState(api.SessionVersion("A", 0, 0), seeded.name_fact),
            api.SessionState(api.SessionVersion("invalid ID", 0, 0), None),
        )
        for case in cases:
            with self.subTest(case=case), self.assertRaisesRegex(api.InvalidSessionStateError, "^invalid_session_state$"):
                api.reset_session(case, session_id="A")

    def test_incomplete_snapshot_records_are_invalid_state(self):
        api = self.session
        seeded = self.seeded_state()
        fact = seeded.name_fact
        cases = {
            "state": object.__new__(api.SessionState),
            "version": replace(seeded, version=object.__new__(api.SessionVersion)),
            "fact": replace(seeded, name_fact=object.__new__(api.NameFact)),
            "provenance": replace(
                seeded, name_fact=replace(fact, provenance=object.__new__(api.NameProvenance))
            ),
        }
        for record, state in cases.items():
            with self.subTest(record=record, operation="reset"), self.assertRaisesRegex(
                api.InvalidSessionStateError, "^invalid_session_state$"
            ):
                api.reset_session(state, session_id="A")
            with self.subTest(record=record, operation="transition"), self.assertRaisesRegex(
                api.InvalidSessionStateError, "^invalid_session_state$"
            ):
                # State validation precedes the legacy TypeError for None.
                api.transition(None, state, session_id="B", turn_id="t1")

    def test_invalid_name_fact_canonical_value_and_provenance(self):
        api = self.session
        seeded = self.seeded_state()
        fact = seeded.name_fact
        provenance = fact.provenance
        rejected_facts = [None, {}, replace(fact, provenance=None)]
        for value in (
            "", "\u200b", "Kim", "เมฆKim", "น้ำ  ฟ้า", "ก"*64+"้", "ฟ้า\tดาว",
            "K2", "O’Neil", "-Kim", "A--B", "\u0e49เมฆ", "ฟ้าแ\u0e49ว",
            type("TextSubclass", (str,), {})("เมฆ"),
        ):
            rejected_facts.append(api.NameFact(value, replace(provenance, span=(6, 6+len(value)))))
        for changed in (
            replace(provenance, span=(9, 6)), replace(provenance, span=(6, 10)),
            replace(provenance, span=(True, 4)), replace(provenance, span=(-1, 2)),
            replace(provenance, span=[6, 9]), replace(provenance, span=(6, 9, 10)),
            replace(provenance, turn_id=""), replace(provenance, rule_id="name.recall"),
        ):
            rejected_facts.append(replace(fact, provenance=changed))
        for case in rejected_facts:
            with self.subTest(fact=case), self.assertRaisesRegex(api.InvalidSessionStateError, "^invalid_session_state$"):
                api.reset_session(replace(seeded, name_fact=case), session_id="A")

    def test_valid_canonical_facts_include_composed_and_multispan_names(self):
        api = self.session
        for value in ("เมฆ", "แก้ว", "น้ำ ฟ้า", "เมฆ Kim", "Anne-Marie", "O'Neil", "ก"*63+"้"):
            provenance = api.NameProvenance("original", (100, 100+len(value)), "name.correct")
            state = api.SessionState(api.SessionVersion("A", 3, 2), api.NameFact(value, provenance))
            with self.subTest(value=value):
                self.assertEqual(api.reset_session(state, session_id="A"),
                                 api.SessionState(api.SessionVersion("A", 4, 0), None))

    def test_error_precedence(self):
        api = self.session
        state = self.seeded_state()
        for bad_state, session_id, turn_id, expected in (
            ({}, "A", "", api.InvalidSessionMetadataError),
            ({}, "B", "valid", api.InvalidSessionStateError),
            (state, "B", "valid", api.InvalidSessionMetadataError),
            (state, "A", "valid", TypeError),
        ):
            with self.subTest(session_id=session_id, turn_id=turn_id), self.assertRaises(expected) as raised:
                api.transition(None, bad_state, session_id=session_id, turn_id=turn_id)
            self.assertIs(type(raised.exception), expected)
        self.assertEqual(state, self.seeded_state())

    def test_invalid_raw_input_preserves_legacy_exception_types_and_messages(self):
        api = self.session
        state = self.seeded_state()
        text_subclass = type("TextSubclass", (str,), {})
        for text, expected, message in (
            (None, TypeError, "invalid_type: expected built-in str"),
            (text_subclass("ผมชื่อเมฆ"), TypeError, "invalid_type: expected built-in str"),
            ("ผมชื่อฟ้า\x00", ValueError, "disallowed_control at code-point offset 9 (U+0000)"),
            ("ผมชื่อฟ้า\u202e", ValueError, "bidi_control at code-point offset 9 (U+202E)"),
            ("ผมชื่อฟ้า\ud800", ValueError, "surrogate at code-point offset 9 (U+D800)"),
        ):
            with self.subTest(text=repr(text)), self.assertRaises(expected) as raised:
                api.transition(text, state, session_id="A", turn_id="K1")
            self.assertIs(type(raised.exception), expected)
            self.assertEqual(str(raised.exception), message)
        self.assertEqual(state, self.seeded_state())

    def test_public_error_inheritance(self):
        api = self.session
        self.assertTrue(issubclass(api.InvalidSessionMetadataError, ValueError))
        self.assertTrue(issubclass(api.InvalidSessionStateError, ValueError))
        self.assertTrue(issubclass(api.SessionProcessingError, RuntimeError))


class CallerLifecycleTests(SessionTestCase):
    def prepared_write(self, base, name, turn_id):
        api = self.session
        span = (6, 6+len(name))
        next_state = api.SessionState(
            replace(base.version, revision=1),
            api.NameFact(name, api.NameProvenance(turn_id, span, "name.introduce")),
        )
        evidence = api.DecisionEvidence(turn_id, api.Interpretation.INTRODUCE, api.Owner.USER,
                                        "name.introduce", api.Reason.FIRST_NAME, span, None, None, api.Outcome.WRITE)
        return api.TransitionResult(base.version,
                                    api.SessionResult(api.Status.SET, f"ยินดีที่ได้รู้จักครับ คุณ{name}", evidence),
                                    next_state)

    def prepared_read(self, base):
        api = self.session
        evidence = api.DecisionEvidence("A0", api.Interpretation.RECALL, api.Owner.USER,
                                        "name.recall", api.Reason.NO_PRIOR_NAME, None, None, None, api.Outcome.KEEP)
        return api.TransitionResult(
            base.version,
            api.SessionResult(api.Status.UNKNOWN_NAME,
                              "ผมยังไม่ทราบชื่อของคุณครับ ลองแนะนำตัวให้ผมรู้จักได้เลย", evidence),
            base,
        )

    def test_only_first_writer_and_no_late_reset_from_same_base(self):
        api = self.session
        base = api.new_session(session_id="A")
        caller = CallerHarness(base)
        first = self.prepared_write(base, "เมฆ", "A1")
        second = self.prepared_write(base, "ฟ้า", "A2")
        pending_reset = api.reset_session(base, session_id="A")
        self.assertEqual(caller.complete(first), "ACCEPTED")
        self.assertEqual(caller.complete(second), "STALE_TRANSITION")
        self.assertEqual(caller.complete_reset(base.version, pending_reset), "STALE_TRANSITION")
        self.assertEqual(caller.state, first.next_state)
        self.assertEqual(caller.published, [first.result.response])

    def test_reset_invalidates_pending_read_and_write_with_equal_revision(self):
        api = self.session
        before = api.new_session(session_id="A")
        caller = CallerHarness(before)
        pending = (self.prepared_read(before), self.prepared_write(before, "เมฆ", "A1"))
        reset = api.reset_session(before, session_id="A")
        self.assertEqual(caller.complete_reset(before.version, reset), "ACCEPTED")
        self.assertEqual(reset.version.revision, before.version.revision)
        for result in pending:
            self.assertEqual(caller.complete(result), "STALE_TRANSITION")
        self.assertEqual(caller.state, reset)
        self.assertEqual(caller.published, [])

    def test_cross_session_and_closed_session_results_are_never_published(self):
        api = self.session
        a = api.new_session(session_id="A")
        b = api.new_session(session_id="B")
        pending = self.prepared_write(a, "เมฆ", "A1")
        caller = CallerHarness(a)
        other = CallerHarness(b)
        self.assertEqual(other.complete(pending), "STALE_TRANSITION")
        self.assertEqual(other.state, b)
        self.assertEqual(other.published, [])
        caller.close()
        self.assertEqual(caller.complete(pending), "STALE_TRANSITION")
        self.assertIsNone(caller.state)
        caller.state = api.new_session(session_id="C")
        self.assertEqual(caller.complete(pending), "STALE_TRANSITION")
        self.assertEqual(caller.state, api.SessionState(api.SessionVersion("C", 0, 0), None))
        self.assertEqual(caller.published, [])

    def test_caller_keeps_state_when_transition_raises_and_has_no_result(self):
        api = self.session
        caller = CallerHarness(self.seeded_state())
        with self.assertRaises(TypeError):
            caller.complete(api.transition(None, caller.state, session_id="A", turn_id="K1"))
        self.assertEqual(caller.state, self.seeded_state())
        self.assertEqual(caller.published, [])
