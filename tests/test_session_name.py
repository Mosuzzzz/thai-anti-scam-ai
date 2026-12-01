"""Independent name-behavior oracles for R2.1 and the R5.1 amendment."""

from dataclasses import replace
import traceback
from unittest.mock import patch

from tests.test_session_foundation import CallerHarness, SessionTestCase
from thai_ai.engine import process_text


# Exact reply text from the approved R2.1 catalog, independent of runtime templates.
SET = "ยินดีที่ได้รู้จักครับ คุณ{name}"
RECALL = "คุณบอกให้ผมเรียกคุณว่า {name} ครับ"
MATCH = "ใช่ครับ คุณบอกให้ผมเรียกคุณว่า {name}"
MISMATCH = "ชื่อนี้ไม่ตรงกับที่คุณบอกไว้ ก่อนหน้านี้คุณบอกให้ผมเรียกคุณว่า {name} ครับ"
UNKNOWN = "ผมยังไม่ทราบชื่อของคุณครับ ลองแนะนำตัวให้ผมรู้จักได้เลย"
REPEAT = "ผมจำชื่อนี้อยู่แล้วครับ"
CORRECT = "รับทราบครับ จากนี้ผมจะเรียกคุณว่า {name}"
CONFLICT = "ถ้าต้องการแก้ชื่อ กรุณาบอกให้ครบประโยคครับ เช่น เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า"
EMPTY = "ลองบอกชื่อที่อยากให้ผมเรียกด้วยนะครับ เช่น ผมชื่อเมฆ"
LONG = "ชื่อยาวเกิน 64 อักขระครับ ลองใช้ชื่อที่สั้นลง โดยระบบนับสระและวรรณยุกต์แยกด้วย"
INVALID = "ผมยังใช้ชื่อรูปแบบนี้ไม่ได้ครับ ลองบอกชื่อที่อยากให้เรียกอีกครั้ง เช่น ผมชื่อฟ้า"
CLARIFY = 'ผมยังแยกชื่อหรือคำถามได้ไม่ชัดครับ ลองระบุชื่อในเครื่องหมายคำพูด เช่น ผมชื่อ"ฟ้า" หรือถามว่า ผมชื่อฟ้าใช่ไหม'
WITHDRAW = "ตอนนี้ผมยังลืมเฉพาะชื่อไม่ได้ครับ คำขอนี้ไม่ได้เปลี่ยนข้อมูลในบทสนทนา"

B3 = "เมื่อกี้ผมบอกชื่อผิดครับ จริง ๆ ผมชื่อฟ้า"
SHORT_CORRECTION = "เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า"


class NameBehaviorTests(SessionTestCase):
    def run_turn(self, text, state, turn_id):
        try:
            return self.session.transition(text, state, session_id=state.version.session_id, turn_id=turn_id)
        except NotImplementedError:
            raise self.failureException("R2.1 name transition is not implemented") from None

    def assert_turn(self, text, state, turn_id, *,
                    status, interpretation, rule_id, reason, response,
                    span=None, cue=None, prior=None, write=None, owner="USER"):
        api = self.session
        expected_state = state
        if write is not None:
            expected_state = api.SessionState(
                replace(state.version, revision=state.version.revision+1),
                api.NameFact(write, api.NameProvenance(turn_id, span, rule_id)),
            )
        evidence = api.DecisionEvidence(
            turn_id, api.Interpretation[interpretation], api.Owner[owner], rule_id, api.Reason[reason],
            span, cue, prior, api.Outcome.WRITE if write is not None else api.Outcome.KEEP,
        )
        expected = api.TransitionResult(
            state.version, api.SessionResult(api.Status[status], response, evidence), expected_state,
        )
        actual = self.run_turn(text, state, turn_id)
        self.assertEqual(actual, expected)
        return actual

    def test_set_recall_confirmation_and_unknown(self):
        empty = self.session.new_session(session_id="A")
        seeded = self.seeded_state()
        cases = (
            ("A0", "ผมชื่ออะไรนะ", empty, "UNKNOWN_NAME", "RECALL", "NO_PRIOR_NAME", UNKNOWN, None, None, None),
            ("A0b", "ผมชื่อเมฆใช่ไหมครับ", empty, "UNKNOWN_NAME", "CONFIRM", "NO_PRIOR_NAME", UNKNOWN, (6, 9), None, None),
            ("X01-empty", "ผมชื่ออะไร", empty, "UNKNOWN_NAME", "RECALL", "NO_PRIOR_NAME", UNKNOWN, None, None, None),
            ("A1", "ผมชื่อเมฆครับ", empty, "SET", "INTRODUCE", "FIRST_NAME", SET.format(name="เมฆ"), (6, 9), None, "เมฆ"),
            ("A2", "ผมชื่อเมฆใช่ไหมครับ", seeded, "CONFIRMED_MATCH", "CONFIRM", "VALUE_MATCH", MATCH.format(name="เมฆ"), (6, 9), "A1", None),
            ("A3", "ผมชื่อฟ้าใช่ไหมครับ", seeded, "CONFIRMED_MISMATCH", "CONFIRM", "VALUE_MISMATCH", MISMATCH.format(name="เมฆ"), (6, 9), "A1", None),
            ("A4", "ผมชื่ออะไรนะ", seeded, "RECALLED", "RECALL", "FOUND", RECALL.format(name="เมฆ"), None, "A1", None),
            ("X01-seeded", "ผมชื่ออะไร", seeded, "RECALLED", "RECALL", "FOUND", RECALL.format(name="เมฆ"), None, "A1", None),
            ("C2", "แล้วผมชื่ออะไรครับ", seeded, "RECALLED", "RECALL", "FOUND", RECALL.format(name="เมฆ"), None, "A1", None),
            ("J2", "ผมชื่ออะไรครับ", seeded, "RECALLED", "RECALL", "FOUND", RECALL.format(name="เมฆ"), None, "A1", None),
        )
        for case, text, state, status, interpretation, reason, response, span, prior, write in cases:
            with self.subTest(case=case):
                self.assert_turn(text, state, case, status=status, interpretation=interpretation,
                                 rule_id=f"name.{interpretation.lower()}", reason=reason, response=response,
                                 span=span, prior=prior, write=write)

    def test_conflict_repeat_and_explicit_correction(self):
        api = self.session
        empty = api.new_session(session_id="A")
        seeded = self.seeded_state()
        corrected = api.SessionState(
            api.SessionVersion("A", 0, 2),
            api.NameFact("ฟ้า", api.NameProvenance("B3", (38, 41), "name.correct")),
        )
        cases = (
            ("B1", "ผม ชื่อ เมฆ ครับ", seeded, "REPEATED", "INTRODUCE", "SAME_VALUE", REPEAT, (8, 11), "A1", None),
            ("B2", "ผมชื่อฟ้าครับ", seeded, "CONFLICT", "INTRODUCE", "EXPLICIT_CORRECTION_REQUIRED", CONFLICT, (6, 9), "A1", None),
            ("B3", B3, seeded, "CORRECTED", "CORRECT", "EXPLICIT_CORRECTION", CORRECT.format(name="ฟ้า"), (38, 41), "A1", "ฟ้า"),
            ("B4", "ผมชื่ออะไรนะ", corrected, "RECALLED", "RECALL", "FOUND", RECALL.format(name="ฟ้า"), None, "B3", None),
            ("B5", B3, corrected, "REPEATED", "CORRECT", "SAME_VALUE", REPEAT, (38, 41), "B3", None),
            ("X13", B3, empty, "UNKNOWN_NAME", "CORRECT", "NO_PRIOR_NAME", UNKNOWN, (38, 41), None, None),
            ("N13", SHORT_CORRECTION, seeded, "CORRECTED", "CORRECT", "EXPLICIT_CORRECTION", CORRECT.format(name="ฟ้า"), (32, 35), "A1", "ฟ้า"),
            ("N13-empty", SHORT_CORRECTION, empty, "UNKNOWN_NAME", "CORRECT", "NO_PRIOR_NAME", UNKNOWN, (32, 35), None, None),
            ("T03b", 'เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อ"เมฆ Kim"', seeded, "CORRECTED", "CORRECT",
             "EXPLICIT_CORRECTION", CORRECT.format(name="เมฆ Kim"), (33, 40), "A1", "เมฆ Kim"),
            ("T03b-empty", 'เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อ"เมฆ Kim"', empty, "UNKNOWN_NAME", "CORRECT",
             "NO_PRIOR_NAME", UNKNOWN, (33, 40), None, None),
        )
        for case, text, state, status, interpretation, reason, response, span, prior, write in cases:
            with self.subTest(case=case):
                self.assert_turn(text, state, case, status=status, interpretation=interpretation,
                                 rule_id=f"name.{interpretation.lower()}", reason=reason, response=response,
                                 span=span, prior=prior, write=write)

    def test_approved_ambiguous_forms_never_write(self):
        cases = (
            ("X06a", "ผมชื่อเมฆหรือฟ้าดี", (9, 13)), ("X06b", "ผมชื่อฟ้าหรือเปล่า", (9, 13)),
            ("X09a1", "ผมชื่อฟ้าแต่เรียกเมฆก็ได้", (9, 12)), ("X09a2", "ผมชื่อฟ้า พรุ่งนี้ค่อยเปลี่ยน", (10, 18)),
            ("X09b1", "ผมชื่อฟ้า แต่เพื่อนชื่อดาว", (10, 13)), ("X09b2", "ผมชื่อฟ้าแล้วคุณล่ะ", (9, 19)),
            ("X10a", "ผมชื่อฟ้า?", (9, 10)), ("X11", "ผม ชื่อ น้ำ ฟ้า ครับ", (11, 12)),
            ("N01", "ผมชื่อฟ้าเอง", (9, 12)), ("N03b", "ผมชื่อเมฆ Kim", (9, 10)),
            ("N07a", "ผมชื่อฟ้าครับค่ะ", None), ("N07b", 'ผมชื่อ"ฟ้า', None),
            ("T01a", "ผมชื่อฟ้าแหละ", (9, 13)), ("T01b", "ผมชื่อฟ้าไหม", (9, 12)),
            ("T01c", "ผมชื่อฟ้ามั้ย", (9, 13)), ("T01d", "ผมชื่อฟ้านะ", (9, 11)),
            ("T01e", "ผมชื่อฟ้าคะ", (9, 11)), ("T01f", "ผมชื่อฟ้าเหรอ", (9, 13)),
            ("T01g", "ผมชื่อฟ้าเองครับ", (9, 12)), ("T01h", "ผมชื่อฟ้า วันนี้อากาศดี", (9, 10)),
            ("T02e", 'ผมชื่อ"ฟ้า" วันนี้อากาศดี', None),
            ("T03a", "เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อเมฆ Kim", (35, 36)),
        )
        for case, text, cue in cases:
            for state in (self.session.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(case=case, revision=state.version.revision):
                    self.assert_turn(text, state, case, status="CLARIFY", interpretation="BLOCKED",
                                     rule_id="name.clarify", reason="AMBIGUOUS", response=CLARIFY, cue=cue)

    def test_valid_name_boundaries_and_exact_conflict(self):
        cases = (
            ("X11q", 'ผมชื่อ"น้ำ ฟ้า"', "น้ำ ฟ้า", (7, 14)),
            ("X12", "ฉันชื่อฝนค่ะ", "ฝน", (7, 9)),
            ("N02a", "ดิฉันชื่อฟ้าค่ะ", "ฟ้า", (9, 12)),
            ("N02b", 'ผมชื่อ"ฟ้าครับ"', "ฟ้าครับ", (7, 14)),
            ("N03a", "ฉันชื่อ Anne-Marie", "Anne-Marie", (8, 18)),
            ("N03q", 'ผมชื่อ"เมฆ Kim"', "เมฆ Kim", (7, 14)),
            ("N04-63", "ผมชื่อ"+"ก"*62+"้", "ก"*62+"้", (6, 69)),
            ("N04-64", "ผมชื่อ"+"ก"*63+"้", "ก"*63+"้", (6, 70)),
            ("N06a", "ผมชื่อKim", "Kim", (6, 9)),
            ("N06b", "  ผมชื่อKim  ", "Kim", (6, 9)),
            ("T02a", 'ผมชื่อ"ฟ้าใช่ไหม"', "ฟ้าใช่ไหม", (7, 16)),
            ("T02c", 'ผมชื่อ"อะไร"', "อะไร", (7, 11)),
            ("T04", "ผมชื่อเมฆ", "เมฆ", (6, 9)),
        )
        for case, text, name, span in cases:
            for state in (self.session.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(case=case, revision=state.version.revision):
                    if state.name_fact is None:
                        self.assert_turn(text, state, case, status="SET", interpretation="INTRODUCE",
                                         rule_id="name.introduce", reason="FIRST_NAME", response=SET.format(name=name),
                                         span=span, write=name)
                    elif case == "T04":
                        self.assert_turn(text, state, case, status="REPEATED", interpretation="INTRODUCE",
                                         rule_id="name.introduce", reason="SAME_VALUE", response=REPEAT,
                                         span=span, prior="A1")
                    else:
                        self.assert_turn(text, state, case, status="CONFLICT", interpretation="INTRODUCE",
                                         rule_id="name.introduce", reason="EXPLICIT_CORRECTION_REQUIRED",
                                         response=CONFLICT, span=span, prior="A1")

    def test_question_explicit_boundary_is_read_only(self):
        api = self.session
        for case, text, span in (
            ("T02b", 'ผมชื่อ"ฟ้าใช่ไหม"ใช่ไหมครับ', (7, 16)),
            ("T02f", "ผมชื่อเมฆ Kimใช่ไหม", (6, 13)),
        ):
            for state in (api.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(case=case, revision=state.version.revision):
                    self.assert_turn(
                        text, state, case, interpretation="CONFIRM", rule_id="name.confirm", span=span,
                        **(dict(status="UNKNOWN_NAME", reason="NO_PRIOR_NAME", response=UNKNOWN)
                           if state.name_fact is None else
                           dict(status="CONFIRMED_MISMATCH", reason="VALUE_MISMATCH",
                                response=MISMATCH.format(name="เมฆ"), prior="A1")),
                    )

    def test_invalid_name_value_and_length_do_not_change_state(self):
        too_long = "ผมชื่อ"+"ก"*64+"้"
        cases = [
            ("X07a", "ผมชื่อ", "INTRODUCE", "EMPTY_NAME", EMPTY),
            ("X07b", "ผมชื่อ ครับ", "INTRODUCE", "EMPTY_NAME", EMPTY),
            ("X07c", 'ผมชื่อ""', "INTRODUCE", "EMPTY_NAME", EMPTY),
            ("X08", too_long, "INTRODUCE", "NAME_TOO_LONG", LONG),
            ("N11", too_long+"ใช่ไหมครับ", "CONFIRM", "NAME_TOO_LONG", LONG),
            ("X10b", "ผมชื่อ ฟ้า  เมฆ", "INTRODUCE", "INVALID_NAME_VALUE", INVALID),
            ("T02d1", 'ผมชื่อ"ฟ้า?"', "INTRODUCE", "INVALID_NAME_VALUE", INVALID),
            ("T02d2", 'ผมชื่อ"ฟ้า  เมฆ"', "INTRODUCE", "INVALID_NAME_VALUE", INVALID),
        ]
        for index, value in enumerate(("เมฆKim", "K2", "ก๒", "-Kim", "O’Neil", "José", "้", "\u200b", "ฟ้า\tดาว")):
            cases.append((f"N05-{index}", "ผมชื่อ"+value, "INTRODUCE", "INVALID_NAME_VALUE", INVALID))
        for case, text, interpretation, reason, response in cases:
            for state in (self.session.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(case=case, revision=state.version.revision):
                    self.assert_turn(text, state, case, status="INVALID_NAME", interpretation=interpretation,
                                     rule_id=f"name.{interpretation.lower()}", reason=reason, response=response)

    def test_withdrawal_is_explicitly_unsupported(self):
        for state in (self.session.new_session(session_id="A"), self.seeded_state()):
            with self.subTest(revision=state.version.revision):
                self.assert_turn("ลืมชื่อผมได้ไหม", state, "N08", status="WITHDRAWAL_UNSUPPORTED",
                                 interpretation="WITHDRAW", rule_id="name.withdraw",
                                 reason="DEFERRED_WITHDRAWAL", response=WITHDRAW)

    def test_delegation_parity_does_not_enrol_a_fact_or_replace_legacy_oracles(self):
        cases = (
            ("B2a2", "ครับ"), ("C3", "คุณชื่ออะไรครับ"),
            ("J1a", "สวัสดีครับ"), ("J1b", "ขอบคุณครับ"), ("X02", "ผมไม่ได้ชื่อฟ้า"),
            ("X03a", "เพื่อนบอกว่าผมชื่อฟ้า"), ("X03b", "เพื่อนบอกว่า “ผมชื่อฟ้า”"),
            ("X04a", "ถ้าผมชื่อฟ้า"), ("X04b", "ถ้าผมชื่อฟ้า คุณจะเรียกผมว่าอะไร"),
            ("N07b1", "ชื่อเมฆครับ"), ("N07b2", "เรียกผมว่าเมฆได้เลย"),
            ("N07b3", "จริง ๆ ผมชื่อฟ้า"), ("N07b4", "เมื่อกี้บอกชื่อผิด ผมชื่อฟ้า"),
            ("N09a", ""), ("N09b", " \t"), ("N09c", "\u200b"),
            ("N12a", "แล้วผมชื่อฟ้า"), ("N12b", "เมื่อกี้ผมบอกชื่อผิดครับ จริง ๆ ฉันชื่อฟ้า"),
        )
        for case, text in cases:
            for state in (self.session.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(case=case, revision=state.version.revision):
                    self.assert_turn(text, state, case, status="DELEGATED", interpretation="DELEGATE",
                                     rule_id=None, reason="LEGACY_PATH", response=process_text(text), owner="UNRESOLVED")

    def test_amendment_blocks_six_previously_wrong_writes(self):
        cases = (
            ("E02", "ผมชื่อเมฆค้าบ", (9, 13)),
            ("E07", "ผมชื่อฟ้าจ้ะ", (9, 12)),
            ("E22", "ผมชื่อฟ้าวันนี้ไปไหนดี", (9, 17)),
            ("E26", "ผมชื่อปั้นฮะ", (10, 12)),
            ("E27", "ผมชื่อขิมเนอะ", (9, 13)),
            ("E32", "ผมชื่อฟ้าแบบที่บอกไป", (9, 20)),
        )
        for case, text, span in cases:
            for state in (self.session.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(case=case, revision=state.version.revision):
                    self.assert_turn(text, state, case, status="CLARIFY", interpretation="BLOCKED",
                                     rule_id="name.clarify", reason="AMBIGUOUS", response=CLARIFY, cue=span)

    def test_amendment_uses_short_cue_patterns_instead_of_full_example_matches(self):
        cases = (
            ("variant-1", "ดิฉันชื่อพริมคร้าบบบ", (13, 20)),
            ("variant-2", "ผมชื่อฟ้าเมื่อกี้จะกินหรือยัง", (9, 22)),
            ("variant-3", "ผมชื่อฟ้าอย่างที่พูดไว้", (9, 23)),
            ("variant-4", "เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้าจ๊ะ", (35, 38)),
            ("variant-5", "ผมชื่อฟ้าฮะใช่ไหม", (9, 11)),
        )
        for case, text, span in cases:
            for state in (self.session.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(case=case, revision=state.version.revision):
                    self.assert_turn(text, state, case, status="CLARIFY", interpretation="BLOCKED",
                                     rule_id="name.clarify", reason="AMBIGUOUS", response=CLARIFY, cue=span)

    def test_amendment_respects_explicit_name_boundaries(self):
        cases = (
            ("quoted-suffix-out", 'ผมชื่อ"เมฆ"ค้าบ', "เมฆ", (7, 10)),
            ("quoted-suffix-in", 'ผมชื่อ"เมฆค้าบ"', "เมฆค้าบ", (7, 14)),
            ("quoted-long-cue", 'ผมชื่อ"ฟ้าแบบที่บอกไป"', "ฟ้าแบบที่บอกไป", (7, 21)),
            ("short-name", "ผมชื่อฮะ", "ฮะ", (6, 8)),
        )
        for case, text, name, span in cases:
            for state in (self.session.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(case=case, revision=state.version.revision):
                    if state.name_fact is None:
                        self.assert_turn(text, state, case, status="SET", interpretation="INTRODUCE",
                                         rule_id="name.introduce", reason="FIRST_NAME",
                                         response=SET.format(name=name), span=span, write=name)
                    elif case == "quoted-suffix-out":
                        self.assert_turn(text, state, case, status="REPEATED", interpretation="INTRODUCE",
                                         rule_id="name.introduce", reason="SAME_VALUE",
                                         response=REPEAT, span=span, prior="A1")
                    else:
                        self.assert_turn(text, state, case, status="CONFLICT", interpretation="INTRODUCE",
                                         rule_id="name.introduce", reason="EXPLICIT_CORRECTION_REQUIRED",
                                         response=CONFLICT, span=span, prior="A1")

    def assert_conversational_reply(self, text, state, *, status, interpretation, owner, rule, reason, reply, span=None):
        turn_id = "amendment"
        transition = self.run_turn(text, state, turn_id)
        result = transition.result
        self.assertEqual(result.status.value, status)
        self.assertEqual(result.response, reply)
        evidence = result.evidence
        self.assertEqual(evidence.interpretation.value, interpretation)
        self.assertEqual(evidence.owner.value, owner)
        self.assertEqual(evidence.reason.value, reason)
        self.assertEqual(evidence.outcome.value, "KEEP")
        self.assertEqual((evidence.rule_id, evidence.turn_id, evidence.name_span), (rule, turn_id, span))
        self.assertIsNone(evidence.cue_span)
        self.assertIsNone(evidence.prior_fact_turn_id)
        self.assertEqual((transition.base, transition.next_state), (state.version, state))

    def test_amendment_affirmation_without_context_asks_what_the_user_means(self):
        for text in ("ใช่", "ใช่ครับ", "ใช่ ค่ะ"):
            for state in (self.session.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(text=text, revision=state.version.revision):
                    self.assert_conversational_reply(
                        text, state, status="AFFIRMATION_CLARIFICATION", interpretation="AFFIRMATION",
                        owner="UNRESOLVED", rule="conversation.affirmation", reason="MISSING_CONTEXT",
                        reply="ขอรายละเอียดอีกนิดครับ คุณหมายถึงเรื่องไหน",
                    )

    def test_amendment_affirmation_cannot_commit_a_prior_conflict(self):
        caller = CallerHarness(self.seeded_state())
        conflict = self.run_turn("ผมชื่อฟ้าครับ", caller.state, "conflict")
        self.assertEqual(conflict.result.status.value, "CONFLICT")
        self.assertEqual(caller.complete(conflict), "ACCEPTED")
        affirmation = self.run_turn("ใช่", caller.state, "affirm")
        self.assertEqual(affirmation.result.status.value, "AFFIRMATION_CLARIFICATION")
        self.assertEqual(caller.complete(affirmation), "ACCEPTED")
        self.assertEqual(caller.state, self.seeded_state())

    def test_amendment_acknowledges_friend_without_reading_or_writing_a_name_fact(self):
        cases = (
            ("เพื่อนผมชื่อดาว", "ดาว", (12, 15)),
            ("เพื่อนผมชื่อนที", "นที", (12, 15)),
            ("เพื่อนผมชื่อฟ้า", "ฟ้า", (12, 15)),
            ('เพื่อน ฉัน ชื่อ "ฟ้า May" ค่ะ', "ฟ้า May", (17, 24)),
        )
        api = self.session
        other = api.SessionState(
            api.SessionVersion("B", 0, 1),
            api.NameFact("หลิว", api.NameProvenance("B1", (6, 10), "name.introduce")),
        )
        for text, name, span in cases:
            for state in (api.new_session(session_id="A"), self.seeded_state(), other):
                with self.subTest(text=text, session=state.version.session_id, revision=state.version.revision):
                    self.assert_conversational_reply(
                        text, state, status="THIRD_PARTY_ACKNOWLEDGED", interpretation="THIRD_PARTY_INTRODUCTION",
                        owner="THIRD_PARTY", rule="conversation.friend_name", reason="THIRD_PARTY_STATEMENT",
                        reply=f"อ๋อ คุณมีเพื่อนชื่อ{name}นี่เองครับ", span=span,
                    )

    def test_amendment_negative_conversational_forms_keep_legacy_delegation(self):
        for text in ("ไม่ใช่", "ใช่ไหม", "ใช่ แต่ผมชื่อฟ้า", "เพื่อนผมชื่อดาวใช่ไหม", "เพื่อนผมชื่อดาวเนอะ",
                     "เพื่อนผมไม่ได้ชื่อดาว", "เขาบอกว่าเพื่อนผมชื่อดาว", "เพื่อนผมชื่อ"):
            for state in (self.session.new_session(session_id="A"), self.seeded_state()):
                with self.subTest(text=text, revision=state.version.revision):
                    self.assert_turn(text, state, "outside", status="DELEGATED", interpretation="DELEGATE",
                                     rule_id=None, reason="LEGACY_PATH", response=process_text(text), owner="UNRESOLVED")

    def test_actual_transitions_are_deterministic_without_mutating_input(self):
        for text, state, turn_id in (
            ("ผมชื่อเมฆครับ", self.session.new_session(session_id="A"), "A1"),
            ("ผมชื่อฟ้าใช่ไหมครับ", self.seeded_state(), "A3"),
        ):
            with self.subTest(turn_id=turn_id):
                before = replace(state)
                self.assertEqual(self.run_turn(text, state, turn_id), self.run_turn(text, state, turn_id))
                self.assertEqual(state, before)

    def test_session_isolation_and_reset_with_real_name_results(self):
        api = self.session
        a = CallerHarness(api.new_session(session_id="A"))
        b = CallerHarness(api.new_session(session_id="B"))
        a.complete(self.run_turn("ผมชื่อเมฆครับ", a.state, "A1"))
        self.assert_turn("ผมชื่ออะไรครับ", b.state, "I2a", status="UNKNOWN_NAME", interpretation="RECALL",
                         rule_id="name.recall", reason="NO_PRIOR_NAME", response=UNKNOWN)
        b.complete(self.run_turn("ผมชื่อฟ้า", b.state, "I2b"))
        a.complete_reset(a.state.version, api.reset_session(a.state, session_id="A"))
        self.assertEqual(a.state, api.SessionState(api.SessionVersion("A", 1, 0), None))
        self.assert_turn("ผมชื่ออะไรครับ", a.state, "I3b", status="UNKNOWN_NAME", interpretation="RECALL",
                         rule_id="name.recall", reason="NO_PRIOR_NAME", response=UNKNOWN)
        self.assert_turn("ผมชื่ออะไรครับ", b.state, "I3c", status="RECALLED", interpretation="RECALL",
                         rule_id="name.recall", reason="FOUND", response=RECALL.format(name="ฟ้า"), prior="I2b")

    def test_failure_during_result_assembly_discards_proposed_delta(self):
        api = self.session
        for case, text, span in (("K2a", B3, (38, 41)), ("K2b", SHORT_CORRECTION, (32, 35))):
            with self.subTest(case=case):
                caller = CallerHarness(self.seeded_state())
                recorded_proposals = []
                next_state = api.SessionState(
                    api.SessionVersion("A", 0, 2),
                    api.NameFact("ฟ้า", api.NameProvenance(case, span, "name.correct")),
                )

                def fail_result(base, result, next_state):
                    recorded_proposals.append(next_state)
                    raise ValueError(f"fixture raw input must stay private: {text}")

                with patch.object(api, "TransitionResult", side_effect=fail_result), self.assertRaisesRegex(
                    api.SessionProcessingError, "^session_processing_failed$",
                ) as raised:
                    caller.complete(self.run_turn(text, caller.state, case))
                self.assertEqual(recorded_proposals, [next_state])
                self.assertNotIn(text, "".join(traceback.format_exception(raised.exception)))
                self.assertEqual(caller.state, self.seeded_state())
                self.assertEqual(caller.published, [])
                self.assert_turn("ผมชื่ออะไรครับ", caller.state, "K3", status="RECALLED", interpretation="RECALL",
                                 rule_id="name.recall", reason="FOUND", response=RECALL.format(name="เมฆ"), prior="A1")


class ActualCallerLifecycleTests(SessionTestCase):
    """Check the caller’s commit boundary using results from the real API."""

    def prepare(self, text, state, turn_id):
        return self.session.transition(text, state, session_id=state.version.session_id, turn_id=turn_id)

    def test_two_writes_and_late_reset_share_only_one_successful_commit(self):
        api = self.session
        base = api.new_session(session_id="A")
        caller = CallerHarness(base)
        first = self.prepare("ผมชื่อเมฆครับ", base, "A1")
        second = self.prepare("ผมชื่อฟ้า", base, "A2")
        reset = api.reset_session(base, session_id="A")

        self.assertEqual(caller.state, base)
        self.assertEqual(caller.published, [])
        self.assertEqual(caller.complete(first), "ACCEPTED")
        self.assertEqual(caller.complete(second), "STALE_TRANSITION")
        self.assertEqual(caller.complete_reset(base.version, reset), "STALE_TRANSITION")
        self.assertEqual(caller.state, self.seeded_state())
        self.assertEqual(caller.published, [SET.format(name="เมฆ")])

    def test_reset_rejects_real_pending_read_and_write_at_same_revision(self):
        api = self.session
        base = api.new_session(session_id="A")
        caller = CallerHarness(base)
        read = self.prepare("ผมชื่ออะไรนะ", base, "A0")
        write = self.prepare("ผมชื่อเมฆครับ", base, "A1")
        reset = api.reset_session(base, session_id="A")

        self.assertEqual(reset.version.revision, base.version.revision)
        self.assertEqual(caller.complete_reset(base.version, reset), "ACCEPTED")
        self.assertEqual(caller.complete(read), "STALE_TRANSITION")
        self.assertEqual(caller.complete(write), "STALE_TRANSITION")
        self.assertEqual(caller.state, api.SessionState(api.SessionVersion("A", 1, 0), None))
        self.assertEqual(caller.published, [])

    def test_cross_session_and_close_discard_actual_results(self):
        api = self.session
        a = CallerHarness(self.seeded_state())
        b = CallerHarness(self.seeded_state("B"))
        pending_read = self.prepare("ผมชื่ออะไรครับ", a.state, "A4")
        pending_write = self.prepare(B3, a.state, "B3")

        for result in (pending_read, pending_write):
            self.assertEqual(b.complete(result), "STALE_TRANSITION")
        self.assertEqual(b.state, self.seeded_state("B"))
        self.assertEqual(b.published, [])
        a.close()
        self.assertEqual(a.complete(pending_read), "STALE_TRANSITION")
        self.assertEqual(a.complete(pending_write), "STALE_TRANSITION")
        self.assertIsNone(a.state)
        a.state = api.new_session(session_id="C")
        self.assertEqual(a.complete(pending_read), "STALE_TRANSITION")
        self.assertEqual(a.complete(pending_write), "STALE_TRANSITION")
        self.assertEqual(a.state, api.SessionState(api.SessionVersion("C", 0, 0), None))
        self.assertEqual(a.published, [])

    def test_invalid_proposed_provenance_fails_before_return(self):
        api = self.session
        caller = CallerHarness(self.seeded_state())
        expected = self.prepare(B3, caller.state, "B3")
        # The shifted span is in bounds and the right length, but points to a different value.
        bad_span = (37, 40)
        bad_fact = replace(expected.next_state.name_fact, provenance=api.NameProvenance("B3", bad_span, "name.correct"))
        proposal = replace(expected, next_state=replace(expected.next_state, name_fact=bad_fact))
        with patch.object(api, "_prepare_transition", return_value=proposal), self.assertRaisesRegex(
            api.SessionProcessingError, "^session_processing_failed$",
        ):
            caller.complete(self.prepare(B3, caller.state, "B3"))
        self.assertEqual(caller.state, self.seeded_state())
        self.assertEqual(caller.published, [])
