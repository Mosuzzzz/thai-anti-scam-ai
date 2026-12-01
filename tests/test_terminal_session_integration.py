"""R1 contract checks at the Terminal Chat and Session API boundary."""

from collections import deque
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from dataclasses import replace
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import socket
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import run_chat
from thai_ai import engine, resolver, session as api


ROOT = Path(__file__).resolve().parents[1]
INTRO = "ผมชื่อเมฆครับ"
RECALL = "ผมชื่ออะไรนะ"
CORRECT = "เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า"
GREET = "สวัสดีครับ"
GREET_REPLY = "สวัสดีครับ ยินดีที่ได้คุยด้วยครับ"
SET_REPLY = "ยินดีที่ได้รู้จักครับ คุณเมฆ"
RECALL_REPLY = "คุณบอกให้ผมเรียกคุณว่า เมฆ ครับ"
UNKNOWN_REPLY = "ผมยังไม่ทราบชื่อของคุณครับ ลองแนะนำตัวให้ผมรู้จักได้เลย"
RESET_REPLY = "ล้างความจำและประวัติในรอบแชตแล้วครับ"
PROCESSING_ERROR = "ประมวลผลข้อความไม่สำเร็จครับ ลองส่งใหม่ได้เลย"
CLARIFY_REPLY = (
    'ผมยังแยกชื่อหรือคำถามได้ไม่ชัดครับ ลองระบุชื่อในเครื่องหมายคำพูด '
    'เช่น ผมชื่อ"ฟ้า" หรือถามว่า ผมชื่อฟ้าใช่ไหม'
)
PREFIX = "thai-anti-scam-ai: "
TRANSITION = api.transition
RESET = api.reset_session


def replies(output):
    return [line.removeprefix(PREFIX) for line in output.splitlines() if line.startswith(PREFIX)]


def core_fingerprint():
    core = ROOT / "thai_ai"
    digest = sha256()
    for file in sorted(core.rglob("*.py")):
        digest.update(file.relative_to(core).as_posix().encode() + b"\0")
        digest.update(sha256(file.read_bytes()).digest())
    return digest.hexdigest()


class TerminalSessionIntegrationTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(dir=ROOT)
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)
        self.reports = self.work / "feedback"

    def chat(self, *inputs, transition=TRANSITION, reset=RESET, output=None, recent=None):
        prompt = Mock()
        prompt.output.get_size.return_value.columns = 100
        pending = iter(inputs)
        if output is None:
            output = StringIO()

        def next_input(*args, **kwargs):
            value = next(pending, EOFError())
            if isinstance(value, BaseException):
                raise value
            return value(output.getvalue()) if callable(value) else value

        def display(text, style="", *, end="\n"):
            print(text, end=end)

        prompt.prompt.side_effect = next_input
        with ExitStack() as stack:
            def spy_api(name, original, implementation):
                previous = getattr(api, name)
                spy = stack.enter_context(patch.object(api, name, side_effect=implementation))
                # A caller may import the public function or qualify it with its module.
                if getattr(run_chat, name, None) in (original, previous):
                    stack.enter_context(patch.object(run_chat, name, spy))
                return spy

            turn_spy = spy_api("transition", TRANSITION, transition)
            reset_spy = spy_api("reset_session", RESET, reset)
            stack.enter_context(redirect_stdout(output))
            stack.enter_context(redirect_stderr(output))
            status = run_chat.chat(prompt, display, feedback_directory=self.reports, recent=recent)
        return status, output.getvalue(), turn_spy.call_args_list, reset_spy.call_args_list

    def check_requests(self, calls, inputs, versions):
        self.assertEqual([call.args[0] for call in calls], list(inputs))
        states = [call.args[1] for call in calls]
        ids = [call.kwargs["turn_id"] for call in calls]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertTrue(all(re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", value) for value in ids))
        self.assertEqual([(state.version.generation, state.version.revision) for state in states], versions)
        session_ids = {call.kwargs["session_id"] for call in calls}
        self.assertEqual(len(session_ids), 1)
        identifier = session_ids.pop()
        self.assertRegex(identifier, r"^[a-zA-Z0-9_-]{1,64}$")
        self.assertTrue(all(state.version.session_id == identifier for state in states))
        self.assertIsNone(states[0].name_fact)
        return identifier

    def test_m01_start_empty_routes_original_text_once_and_delegates_only_inside_api(self):
        raw = "  สวัสดีครับ\u00a0"
        inputs = (raw, "", "\u200b")
        with (
            patch.object(engine, "process_text", wraps=engine.process_text) as direct,
            patch.object(api, "process_text", wraps=api.process_text) as delegated,
        ):
            exit_code, output, calls, resets = self.chat(" /HELP ", "/report", *inputs, " /EXIT ")
        self.assertEqual(exit_code, 0)
        self.assertEqual(replies(output), [
            GREET_REPLY, "กรุณาพิมพ์ข้อความก่อนครับ",
            "ข้อความนี้ยังตีความไม่ได้ครับ กรุณาพิมพ์รายละเอียดเพิ่มเติมครับ",
        ])
        self.check_requests(calls, inputs, [(0, 0)] * 3)
        self.assertEqual([call.args for call in delegated.call_args_list], [(text,) for text in inputs])
        direct.assert_not_called()
        self.assertEqual(resets, [])
        self.assertEqual(run_chat.command_options("/REP", ""), ("/report",))

    def test_m02_m03_name_sequence_keeps_independent_exact_replies_and_version(self):
        inputs = (
            INTRO, RECALL, "ผมชื่อเมฆใช่ไหมครับ", "ผมชื่อฟ้าใช่ไหมครับ", "เพื่อนผมชื่อฟ้า",
            "ผมชื่อฟ้า", "ใช่", "ผมชื่อฟ้าค้าบ", CORRECT, "แล้วผมชื่ออะไรนะ",
        )
        exit_code, output, calls, _ = self.chat(*inputs, "/exit")
        self.assertEqual(exit_code, 0)
        self.assertEqual(replies(output), [
            SET_REPLY, RECALL_REPLY, "ใช่ครับ คุณบอกให้ผมเรียกคุณว่า เมฆ",
            "ชื่อนี้ไม่ตรงกับที่คุณบอกไว้ ก่อนหน้านี้คุณบอกให้ผมเรียกคุณว่า เมฆ ครับ",
            "อ๋อ คุณมีเพื่อนชื่อฟ้านี่เองครับ",
            "ถ้าต้องการแก้ชื่อ กรุณาบอกให้ครบประโยคครับ เช่น เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า",
            "ขอรายละเอียดอีกนิดครับ คุณหมายถึงเรื่องไหน",
            CLARIFY_REPLY,
            "รับทราบครับ จากนี้ผมจะเรียกคุณว่า ฟ้า",
            "คุณบอกให้ผมเรียกคุณว่า ฟ้า ครับ",
        ])
        self.check_requests(calls, inputs, [(0, 0)] + [(0, 1)] * 8 + [(0, 2)])
        facts = [call.args[1].name_fact for call in calls[1:]]
        self.assertEqual([fact.value for fact in facts], ["เมฆ"] * 8 + ["ฟ้า"])
        self.assertEqual(facts[0].provenance.turn_id, calls[0].kwargs["turn_id"])
        self.assertEqual(facts[-1].provenance.turn_id, calls[8].kwargs["turn_id"])

    def test_m04_m10_another_terminal_and_reopen_have_distinct_empty_sessions(self):
        def open_other(_output):
            status, output, calls, _ = self.chat(RECALL, "ผมชื่อฟ้า", RECALL, "/exit")
            self.assertEqual(status, 0)
            self.assertEqual(replies(output), [
                UNKNOWN_REPLY, "ยินดีที่ได้รู้จักครับ คุณฟ้า", "คุณบอกให้ผมเรียกคุณว่า ฟ้า ครับ",
            ])
            other_ids.append(self.check_requests(calls, (RECALL, "ผมชื่อฟ้า", RECALL), [(0, 0), (0, 0), (0, 1)]))
            return RECALL

        other_ids = []
        status, output, calls, _ = self.chat(INTRO, open_other, "/exit")
        self.assertEqual(status, 0)
        self.assertEqual(replies(output), [SET_REPLY, RECALL_REPLY])
        original = self.check_requests(calls, (INTRO, RECALL), [(0, 0), (0, 1)])
        status, output, calls, _ = self.chat(RECALL, "/exit")
        self.assertEqual((status, replies(output)), (0, [UNKNOWN_REPLY]))
        reopened = self.check_requests(calls, (RECALL,), [(0, 0)])
        self.assertEqual(len({original, *other_ids, reopened}), 3)
        self.assertEqual(list(self.work.iterdir()), [])

    def test_m05_reset_clears_reports_advances_even_when_empty_and_keeps_flags(self):
        self.reports.mkdir()
        saved = self.reports / "previous-consented.json"
        saved.write_text('{"synthetic": true}\n', encoding="utf-8")
        ordered = (INTRO, "/debug", "/trace", "/reset", "/report", RECALL, "/reset", RECALL)
        status, output, calls, resets = self.chat(*ordered, "/exit")
        self.assertEqual((status, replies(output)), (0, [SET_REPLY, UNKNOWN_REPLY, UNKNOWN_REPLY]))
        identifier = self.check_requests(calls, (INTRO, RECALL, RECALL), [(0, 0), (1, 0), (2, 0)])
        self.assertEqual([call.kwargs["session_id"] for call in resets], [identifier, identifier])
        self.assertEqual([call.args[0].version.revision for call in resets], [1, 0])
        self.assertTrue(all(call.args[1].name_fact is None for call in calls[1:]))
        self.assertEqual(output.count(RESET_REPLY), 2)
        self.assertEqual(output.count("ยังไม่มีข้อความสำหรับรายงาน"), 1)
        self.assertEqual(output.count("NO_PRIOR_NAME"), 2)
        self.assertEqual(output.count("[TRACE] Raw Input:"), 2)
        self.assertEqual(saved.read_text(encoding="utf-8"), '{"synthetic": true}\n')
        self.assertEqual(list(self.reports.iterdir()), [saved])

    def test_m05_failed_reset_does_not_acknowledge_or_publish(self):
        def fail(*args, **kwargs):
            raise api.InvalidSessionStateError("internal-fixture-secret")

        status, output, calls, resets = self.chat(INTRO, "/reset", RECALL, "/exit", reset=fail)
        self.assertEqual(status, 1)
        self.assertEqual(replies(output), [SET_REPLY])
        self.assertNotIn(RESET_REPLY, output)
        self.assertNotIn("internal-fixture-secret", output)
        self.assertEqual(len(resets), 1)
        self.assertEqual(len(calls), 1)
        self.assertFalse(self.reports.exists())

    def test_m06_stale_read_and_write_each_reject_mismatched_base_and_turn(self):
        for kind, raw in (("read", RECALL), ("write", CORRECT)):
            for field in ("session_id", "generation", "revision", "turn_id"):
                with self.subTest(kind=kind, field=field):
                    def transition(text, state, **metadata):
                        proposal = TRANSITION(text, state, **metadata)
                        if text != raw:
                            return proposal
                        if field == "turn_id":
                            evidence = replace(proposal.result.evidence, turn_id="old-turn")
                            return replace(proposal, result=replace(proposal.result, evidence=evidence))
                        value = {"session_id": "old-session", "revision": 0, "generation": 1}[field]
                        return replace(proposal, base=replace(proposal.base, **{field: value}))

                    status, output, calls, _ = self.chat(
                        INTRO, "/debug", raw, "ผมชื่อเมฆใช่ไหมครับ",
                        "/report", "2", "/cancel", "/exit", transition=transition,
                    )
                    self.assertEqual(status, 0)
                    self.assertEqual(replies(output), [SET_REPLY, "ใช่ครับ คุณบอกให้ผมเรียกคุณว่า เมฆ"])
                    self.assertNotIn("EXPLICIT_CORRECTION", output)
                    self.assertNotIn("name.recall", output)
                    self.check_requests(calls, (INTRO, raw, "ผมชื่อเมฆใช่ไหมครับ"), [(0, 0), (0, 1), (0, 1)])
                    self.assertEqual(calls[-1].args[1].name_fact.value, "เมฆ")
                    self.assertNotIn(f'"{raw}"', output)

    def test_m06_pre_reset_proposal_is_stale_at_same_revision(self):
        for raw in (RECALL, INTRO):
            with self.subTest(raw=raw):
                def transition(text, state, **metadata):
                    if text == raw:
                        old = replace(state, version=replace(state.version, generation=0))
                        return TRANSITION(text, old, **metadata)
                    return TRANSITION(text, state, **metadata)

                status, output, calls, _ = self.chat(
                    "/reset", raw, "/report", "ผมชื่ออะไรครับ", "/exit", transition=transition,
                )
                self.assertEqual((status, replies(output)), (0, [UNKNOWN_REPLY]))
                self.assertIn("ยังไม่มีข้อความสำหรับรายงาน", output)
                self.check_requests(calls, (raw, "ผมชื่ออะไรครับ"), [(1, 0), (1, 0)])

    def test_m06_replayed_read_at_same_version_is_not_published_twice(self):
        issued = []

        def transition(text, state, **metadata):
            if text == RECALL:
                if not issued:
                    issued.append(TRANSITION(text, state, **metadata))
                return issued[0]
            return TRANSITION(text, state, **metadata)

        status, output, calls, _ = self.chat(INTRO, RECALL, RECALL, "/exit", transition=transition)
        self.assertEqual((status, replies(output)), (0, [SET_REPLY, RECALL_REPLY]))
        self.check_requests(calls, (INTRO, RECALL, RECALL), [(0, 0), (0, 1), (0, 1)])

    def test_m06_result_from_closed_session_cannot_publish_on_reopen(self):
        issued = []

        def record(*args, **kwargs):
            result = TRANSITION(*args, **kwargs)
            issued.append(result)
            return result

        status, output, first, _ = self.chat(INTRO, "/exit", transition=record)
        self.assertEqual((status, replies(output)), (0, [SET_REPLY]))
        self.assertEqual(len(issued), 1)

        def replay(text, state, **metadata):
            if text != INTRO:
                return TRANSITION(text, state, **metadata)
            original = issued[0]
            evidence = replace(original.result.evidence, turn_id=metadata["turn_id"])
            return replace(original, result=replace(original.result, evidence=evidence))

        status, output, second, _ = self.chat(INTRO, "/report", RECALL, "/exit", transition=replay)
        self.assertEqual((status, replies(output)), (0, [UNKNOWN_REPLY]))
        self.assertIn("ยังไม่มีข้อความสำหรับรายงาน", output)
        old_id = self.check_requests(first, (INTRO,), [(0, 0)])
        new_id = self.check_requests(second, (INTRO, RECALL), [(0, 0), (0, 0)])
        self.assertNotEqual(old_id, new_id)

    def test_m07_processing_failure_and_invalid_input_keep_name_and_exclude_failed_pairs(self):
        invalid = "ก\x1b"
        failed = []

        def transition(text, state, **metadata):
            if text == CORRECT:
                failed.append(TRANSITION(text, state, **metadata))
                raise api.SessionProcessingError("synthetic-secret")
            return TRANSITION(text, state, **metadata)

        status, output, calls, _ = self.chat(
            INTRO, invalid, CORRECT, RECALL, "/report", "3", "/cancel", "/exit", transition=transition,
        )
        self.assertEqual((status, replies(output)), (0, [SET_REPLY, RECALL_REPLY]))
        self.assertIn("disallowed_control at code-point offset 1 (U+001B)", output)
        self.assertIn(PROCESSING_ERROR, output)
        self.assertNotIn("synthetic-secret", output)
        self.assertNotIn(f'"{CORRECT}"', output)
        self.assertIn("เลือกหมายเลขที่แสดง", output)
        self.check_requests(calls, (INTRO, invalid, CORRECT, RECALL), [(0, 0), (0, 1), (0, 1), (0, 1)])
        self.assertEqual([proposal.next_state.name_fact.value for proposal in failed], ["ฟ้า"])

    def test_m07_metadata_and_state_errors_close_without_printing_private_detail(self):
        for error_type in (api.InvalidSessionMetadataError, api.InvalidSessionStateError):
            with self.subTest(error=error_type.__name__):
                def broken(*args, **kwargs):
                    raise error_type("internal-fixture-secret")

                status, output, calls, _ = self.chat(INTRO, RECALL, "/exit", transition=broken)
                self.assertEqual((status, replies(output)), (1, []))
                self.assertNotIn("internal-fixture-secret", output)
                self.assertEqual(len(calls), 1)

    def test_m07_output_failure_after_acceptance_closes_without_recording_or_retry(self):
        recent = deque(maxlen=10)
        proposals = []

        def transition(*args, **kwargs):
            result = TRANSITION(*args, **kwargs)
            proposals.append(result)
            return result

        class BrokenOutput(StringIO):
            def write(self, text):
                if text == PREFIX or SET_REPLY in text:
                    raise OSError("synthetic terminal write failure")
                return super().write(text)

        try:
            status, output, calls, _ = self.chat(
                INTRO, RECALL, "/exit", transition=transition, output=BrokenOutput(), recent=recent,
            )
        except OSError as error:
            self.fail(f"Terminal should close after output failure: {error}")
        self.assertNotEqual(status, 0)
        self.assertNotIn(SET_REPLY, output)
        self.assertEqual([call.args[0] for call in calls], [INTRO])
        self.assertEqual([proposal.next_state.name_fact.value for proposal in proposals], ["เมฆ"])
        self.assertEqual(list(recent), [])
        self.assertFalse(self.reports.exists())

    def test_m08_debug_trace_preserve_turns_and_do_not_reprocess_or_print_name_fact(self):
        raw = " \tสวัสดีครับ\u00a0"
        invalid = "ก\x1b"
        inputs = (raw, INTRO, RECALL, invalid, "ผมชื่อฟ้าค้าบ")
        _, normal, normal_calls, _ = self.chat(*inputs, "/exit")
        with patch.object(resolver, "decide", wraps=resolver.decide) as extra_resolve:
            _, output, calls, _ = self.chat("/debug", "/trace", *inputs, "/trace", "/exit")

        self.assertEqual(replies(output), replies(normal))
        self.assertIn(ascii(raw), output)
        self.assertIn("U+0009", output)
        self.assertIn("U+00A0", output)
        self.assertNotIn("\x1b", output)
        self.assertNotIn("[TRACE]", normal)
        for case, markers in (
            ("legacy", ("Intent: GREETING", "greeting.direct", "LEGACY_PATH", "KEEP")),
            ("set", ("SET", "name.introduce", "FIRST_NAME", "WRITE")),
            ("recall", ("RECALLED", "name.recall", "FOUND", "KEEP")),
            ("clarify", ("CLARIFY", "name.clarify", "AMBIGUOUS", "KEEP")),
        ):
            with self.subTest(case=case):
                matching = [line for line in output.splitlines() if markers[2] in line]
                self.assertEqual(len(matching), 1)
                debug = matching[0]
                for marker in markers:
                    self.assertIn(marker, debug)
                self.assertRegex(debug, r"(?i)generation\W*0\b")
                self.assertRegex(debug, r"(?i)revision\W*" + ("0" if case == "legacy" else "1") + r"\b")
                if case != "legacy":
                    self.assertNotIn("Intent:", debug)
                    self.assertNotIn("เมฆ", debug)
                if case in {"set", "clarify"}:
                    self.assertRegex(debug, r"6\D+9" if case == "set" else r"9\D+13")
        self.check_requests(calls, inputs, [(0, 0), (0, 0), (0, 1), (0, 1), (0, 1)])
        self.check_requests(normal_calls, inputs, [(0, 0), (0, 0), (0, 1), (0, 1), (0, 1)])
        for request in (calls[2], normal_calls[2]):
            self.assertEqual(request.args[1].name_fact.value, "เมฆ")
        recall_debug = next(line for line in output.splitlines() if "FOUND" in line)
        self.assertIn(calls[1].kwargs["turn_id"], recall_debug)
        extra_resolve.assert_not_called()

    def assert_report(self, version, expected_turns, *inputs):
        preview = []

        def approve(output):
            self.assertFalse(self.reports.exists())
            marker = '{\n  "schema_version"'
            self.assertIn(marker, output)
            start = output.index(marker)
            data, end = json.JSONDecoder().raw_decode(output[start:])
            preview.append((data, output[start:start + end] + "\n"))
            return "Y"

        with (
            patch.object(socket.socket, "connect", side_effect=AssertionError("unexpected Feedback connection")),
            patch.object(socket.socket, "sendto", side_effect=AssertionError("unexpected Feedback upload")),
        ):
            status, output, calls, _ = self.chat(*inputs, approve, "/exit")
        self.assertEqual(status, 0)
        saved = list(self.reports.glob("report-*.json"))
        self.assertEqual(len(saved), 1, output)
        raw = saved[0].read_bytes()
        expected = {
            "schema_version": version,
            "engine": {"version": "0.1", "source_sha256": core_fingerprint(), "commit": None},
            "turns": expected_turns,
            "consent": True,
        }
        self.assertEqual(json.loads(raw), expected)
        self.assertEqual(preview, [(expected, raw.decode("utf-8"))])
        self.assertEqual(list(self.work.iterdir()), [self.reports])
        if version == 2:
            chat_inputs = inputs[:inputs.index("/report")]
            self.assertEqual([call.args[0] for call in calls], [text for text in chat_inputs if text != "/reset"])
        return output

    def test_m09_legacy_only_keeps_v1_shape_and_consent(self):
        self.assert_report(1, [legacy_turn()], GREET, "/report", "", "1", "", "")

    def test_m09_session_only_v2_records_evidence_for_write_and_read(self):
        self.assert_report(
            2,
            [session_turn(INTRO, SET_REPLY, "name.introduce", "SET", "FIRST_NAME", "WRITE", 0, 1, [6, 9]),
             session_turn(RECALL, RECALL_REPLY, "name.recall", "RECALLED", "FOUND", "KEEP", 0, 1, None),
             session_turn("ผมชื่อฟ้าค้าบ", CLARIFY_REPLY, "name.clarify", "CLARIFY", "AMBIGUOUS",
                          "KEEP", 0, 1, None, cue_span=[9, 13])],
            INTRO, RECALL, "ผมชื่อฟ้าค้าบ", "/report", "3,2,1", "1", "", "", "1", "", "", "1", "", "",
        )

    def test_m09_mixed_v2_is_generation_scoped_and_uses_selected_order(self):
        output = self.assert_report(
            2,
            [dict(legacy_turn(), kind="legacy"),
             session_turn(INTRO, SET_REPLY, "name.introduce", "SET", "FIRST_NAME", "WRITE", 1, 1, [6, 9])],
            "ผมชื่อฟ้า", "/reset", INTRO, GREET, "/report", "3", "1,2", "1", "", "", "1", "", "",
        )
        self.assertIn("เลือกหมายเลขที่แสดง", output)
        self.assertNotIn('"ผมชื่อฟ้า"', output)

    def test_m09_v2_cancellation_invalid_consent_and_shut_input_do_not_write(self):
        for decision in ("n", "N", "/cancel", EOFError(), KeyboardInterrupt()):
            with self.subTest(decision=type(decision).__name__ if isinstance(decision, BaseException) else decision):
                status, output, _, _ = self.chat(
                    INTRO, "/report", "", "1", "", "", "", "yes", decision, RECALL, "/exit",
                )
                self.assertEqual((status, replies(output)), (0, [SET_REPLY, RECALL_REPLY]))
                self.assertIn('"schema_version": 2', output)
                self.assertEqual(output.count("กรุณาเลือก y/n"), 2)
                self.assertIn("ยกเลิกการส่งออก", output)
                self.assertFalse(self.reports.exists())

    def test_m09_session_selection_keeps_limit_and_oldest_eligible_turn(self):
        inputs = (INTRO, *(RECALL for _ in range(10)), "ก" * 2049)
        status, output, _, _ = self.chat(*inputs, "/report", "11", "10", "1", "", "", "y", "/exit")
        self.assertEqual(status, 0)
        self.assertIn("เลือกหมายเลขที่แสดง", output)
        saved = list(self.reports.glob("report-*.json"))
        self.assertEqual(len(saved), 1)
        report = json.loads(saved[0].read_bytes())
        self.assertEqual(report["turns"], [
            session_turn(RECALL, RECALL_REPLY, "name.recall", "RECALLED", "FOUND", "KEEP", 0, 1, None),
        ])

    def test_m09_v2_write_failure_keeps_consented_files_and_removes_partial_output(self):
        self.reports.mkdir()
        saved = self.reports / "previous-consented.json"
        saved.write_text('{"synthetic": true}\n', encoding="utf-8")

        def fail_after_open(**options):
            file = NamedTemporaryFile(**options)
            original_write = file.write

            def short_write(payload):
                original_write(payload[:10])
                raise OSError("synthetic write failure")

            file.write = short_write
            return file

        with patch("terminal_feedback.NamedTemporaryFile", side_effect=fail_after_open):
            status, output, _, _ = self.chat(
                INTRO, "/report", "", "1", "", "", "y", RECALL, "/exit",
            )
        self.assertEqual((status, replies(output)), (0, [SET_REPLY, RECALL_REPLY]))
        self.assertIn('"schema_version": 2', output)
        self.assertIn("บันทึกรายงานไม่สำเร็จ", output)
        self.assertEqual(list(self.reports.iterdir()), [saved])
        self.assertEqual(saved.read_text(encoding="utf-8"), '{"synthetic": true}\n')

    def test_m10_keyboard_interrupt_eof_and_explicit_exit_do_not_save_history(self):
        for end in ("/exit", KeyboardInterrupt(), EOFError()):
            with self.subTest(end=type(end).__name__):
                status, output, calls, _ = self.chat(INTRO, end)
                self.assertEqual((status, replies(output)), (0, [SET_REPLY]))
                self.check_requests(calls, (INTRO,), [(0, 0)])
                self.assertEqual(list(self.work.iterdir()), [])

    def test_m10_interrupt_during_processing_stops_without_publishing_proposed_reply(self):
        def interrupted(*args, **kwargs):
            TRANSITION(*args, **kwargs)
            raise KeyboardInterrupt()

        try:
            status, output, calls, _ = self.chat(INTRO, "/exit", transition=interrupted)
        except KeyboardInterrupt:
            self.fail("Interrupted in-flight work should be closed with the conversation")
        self.assertEqual((status, replies(output)), (0, []))
        self.assertEqual(len(calls), 1)
        self.assertFalse(self.reports.exists())

    def test_m11_missing_either_optional_dependency_uses_install_instructions(self):
        for module in ("prompt_toolkit", "wcwidth"):
            with self.subTest(module=module):
                # Force the import failure even if the real modules were imported earlier.
                from builtins import __import__ as original_import

                def import_module(name, *args, **kwargs):
                    if name == "prompt_toolkit":
                        raise ModuleNotFoundError(name=module)
                    return original_import(name, *args, **kwargs)

                errors = StringIO()
                with patch("builtins.__import__", side_effect=import_module), redirect_stderr(errors):
                    self.assertEqual(run_chat.main(), 1)
                self.assertIn(module, errors.getvalue())
                self.assertIn("requirements-chat.txt", errors.getvalue())
                self.assertIn("README.md", errors.getvalue())


def legacy_turn():
    return {
        "raw_input": GREET, "actual_intent": "GREETING", "actual_response": GREET_REPLY,
        "rule_id": "greeting.direct", "feedback_category": "correct",
        "user_intended_meaning": None, "user_comment": None,
    }


def session_turn(raw, reply, rule, status, reason, outcome, generation, revision, span, *, cue_span=None):
    return {
        "kind": "session", "raw_input": raw, "actual_response": reply, "rule_id": rule,
        "session_status": status, "decision_reason": reason, "state_outcome": outcome,
        "generation": generation, "revision": revision, "name_span": span, "cue_span": cue_span,
        "feedback_category": "correct", "user_intended_meaning": None, "user_comment": None,
    }


if __name__ == "__main__":
    unittest.main()
