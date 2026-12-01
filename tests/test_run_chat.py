"""Terminal chat behavior, runnable without the optional chat dependencies."""

from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
import unittest
from unittest.mock import Mock, call, patch

import run_chat
from thai_ai import engine, session as session_api


ROOT = Path(__file__).resolve().parents[1]


class TerminalChatTests(unittest.TestCase):
    def run_session(self, *inputs, **chat_options):
        session = Mock()
        session.output.get_size.return_value.columns = 100
        answers = iter(inputs)
        output = io.StringIO()

        def prompt(*args, **kwargs):
            answer = next(answers)
            if isinstance(answer, BaseException):
                raise answer
            return answer(output.getvalue()) if callable(answer) else answer

        session.prompt.side_effect = prompt

        def display(text, style="", *, end="\n"):
            print(text, end=end)

        with redirect_stdout(output), patch.object(session_api, "transition", wraps=session_api.transition) as transition:
            status = run_chat.chat(session, display, **chat_options)
        raw_calls = [call(request.args[0]) for request in transition.call_args_list]
        return status, output.getvalue(), session, raw_calls

    def test_raw_thai_unicode_and_empty_input_reach_engine_in_normal_mode(self):
        raw = "  สวัสดีครับ\u00a0"
        unusual = "Cafe\u0301\u200b"
        status, output, _, calls = self.run_session(raw, unusual, "", "/exit")
        self.assertEqual(status, 0)
        self.assertEqual(calls, [call(raw), call(unusual), call("")])
        self.assertIn("thai-anti-scam-ai: สวัสดีครับ ยินดีที่ได้คุยด้วยครับ", output)
        self.assertIn("thai-anti-scam-ai: กรุณาพิมพ์ข้อความก่อนครับ", output)
        self.assertNotIn("[Intent:", output)
        self.assertNotIn("[TRACE]", output)
        self.assertNotIn(unusual, output)

    def test_help_debug_reset_and_exit_are_cli_commands(self):
        message = "สวัสดีครับ"
        status, output, session, calls = self.run_session(
            " /HELP ", "/debug", message, "/reset", message, "/debug", message, "/exit",
        )
        self.assertEqual(status, 0)
        self.assertEqual(calls, [call(message)] * 3)
        self.assertIn("/reset /debug /trace /report /help /exit", output)
        self.assertIn("[DEBUG: ON]", output)
        self.assertIn("[DEBUG: OFF]", output)
        self.assertEqual(output.count("[Intent: GREETING | Rule ID: greeting.direct]"), 2)
        self.assertEqual(output.count("THAI-ANTI-SCAM-AI  |  V0.1"), 2)
        self.assertIn("วาดหน้าจอสนทนาใหม่", output)
        self.assertIn("ขอบคุณที่ทดลองใช้งานครับ", output)
        session.output.erase_screen.assert_called_once_with()
        self.assertEqual(session.prompt.call_count, 8)

    def test_full_banner_uses_default_foreground_and_preserves_slant_art(self):
        display = Mock()
        with redirect_stdout(io.StringIO()):
            run_chat.banner(display, 100)
        art, style = display.call_args_list[0].args
        self.assertEqual(sha256(art.encode("ascii")).hexdigest(),
                         "b0e9f119eed1617c68ce4929a2267b75415b4ec114c9baec2ad5ad2e12ca3e54")
        self.assertEqual(max(map(len, art.splitlines())), 100)
        self.assertEqual(style, "")
        self.assertEqual(display.call_args_list[1:], [call("  THAI-ANTI-SCAM-AI  |  V0.1", "bold")])

    def test_narrow_terminal_shows_title_and_commands_without_wrapping_art(self):
        for columns in (99, 80):
            with self.subTest(columns=columns):
                display = Mock()
                output = io.StringIO()
                with redirect_stdout(output):
                    run_chat.banner(display, columns)
                display.assert_called_once_with("  THAI-ANTI-SCAM-AI  |  V0.1", "bold")
                self.assertIn("/report", output.getvalue())

    def test_trace_is_opt_in_and_escapes_rejected_control_characters(self):
        raw = "ก\x1b[2J\x9b\u202e"
        status, output, _, calls = self.run_session("/trace", raw, "/trace", raw, "/exit")
        self.assertEqual(status, 0)
        self.assertEqual(calls, [call(raw), call(raw)])
        self.assertIn("[TRACE: ON]", output)
        self.assertIn("[TRACE: OFF]", output)
        self.assertEqual(output.count(r"'\u0e01\x1b[2J\x9b\u202e'"), 1)
        self.assertIn("U+0E01 U+001B U+005B U+0032 U+004A U+009B U+202E", output)
        self.assertIn("Code point count: 7", output)
        self.assertIn("Python:", output)
        self.assertIn("thai_ai.engine:", output)
        self.assertEqual(output.count("disallowed_control at code-point offset 1 (U+001B)"), 2)
        self.assertFalse(any(char in output for char in "\x1b\x9b\u202e"))

    def test_eof_and_keyboard_interrupt_exit_cleanly(self):
        for exception in (EOFError, KeyboardInterrupt):
            with self.subTest(exception=exception):
                status, output, _, calls = self.run_session(exception())
                self.assertEqual(status, 0)
                self.assertIn("ออกจาก thai-anti-scam-ai", output)
                self.assertEqual(calls, [])

    def test_missing_optional_dependency_prints_install_command(self):
        error = io.StringIO()
        with patch.dict(sys.modules, {"prompt_toolkit": None}), redirect_stderr(error):
            self.assertEqual(run_chat.main(), 1)
        self.assertIn("prompt_toolkit", error.getvalue())
        self.assertIn("source .venv/bin/activate", error.getvalue())
        self.assertIn(r".\.venv\Scripts\python.exe", error.getvalue())
        self.assertIn("python3 -B -m pip install -r requirements-chat.txt", error.getvalue())

    def test_completion_is_limited_to_a_slash_command_at_the_cursor(self):
        self.assertEqual(set(run_chat.command_options("/", "")),
                         {"/reset", "/debug", "/trace", "/report", "/help", "/exit"})
        self.assertEqual(run_chat.command_options("/REP", ""), ("/report",))
        for before, after in (("", ""), ("สวัสดี", ""), ("พูดถึง /re", ""),
                              ("/report", ""), ("/re", "port"), ("/ช่วย", "")):
            with self.subTest(before=before, after=after):
                self.assertEqual(run_chat.command_options(before, after), ())

    def test_report_selected_turns_with_real_engine_results_after_consent(self):
        oldest = "  สวัสดีครับ\u00a0"
        excluded = "ช่วยหน่อยครับ"
        latest = "อธิบายเรื่องสมมติ\u200b"
        comment = "ตัวอย่างภาษาไทย\x1b\u202e"
        with TemporaryDirectory(dir=ROOT) as tmp:
            directory = Path(tmp) / "feedback"

            def approve(preview):
                self.assertFalse(directory.exists())
                self.assertIn('"schema_version": 1', preview)
                self.assertIn("ตัวอย่างภาษาไทย", preview)
                self.assertFalse(any(char in preview for char in "\x1b\u202e\u200b"))
                return "y"

            status, output, _, calls = self.run_session(
                oldest, excluded, latest, "/report", "1,3",
                "2", "ขอคำอธิบาย", comment, "1", "", "", approve, "/exit",
                feedback_directory=directory,
            )
            [saved] = directory.glob("*.json")
            content = saved.read_text(encoding="utf-8")
            self.assertIn(content.strip(), output)
            self.assertIn(str(saved), output)
            self.assertEqual(status, 0)
            self.assertEqual(calls, [call(oldest), call(excluded), call(latest)])
            report = json.loads(content)
            digest = sha256()
            source = ROOT / "thai_ai"
            for file in sorted(source.rglob("*.py")):
                digest.update(file.relative_to(source).as_posix().encode("utf-8") + b"\0")
                digest.update(sha256(file.read_bytes()).digest())
            self.assertEqual(set(report), {"schema_version", "engine", "turns", "consent"})
            self.assertEqual(report["schema_version"], 1)
            self.assertIs(report["consent"], True)
            self.assertEqual(report["engine"], {
                "version": "0.1", "source_sha256": digest.hexdigest(), "commit": None,
            })
            expected = []
            for raw, category, meaning, note in (
                (latest, "incorrect", "ขอคำอธิบาย", comment),
                (oldest, "correct", None, None),
            ):
                result = engine.process_text(raw)
                expected.append({
                    "raw_input": raw, "actual_intent": result.intent, "actual_response": result.response,
                    "rule_id": result.rule_id, "feedback_category": category,
                    "user_intended_meaning": meaning, "user_comment": note,
                })
            self.assertEqual(report["turns"], expected)

    def test_cancel_invalid_selection_and_empty_report_create_no_files(self):
        with TemporaryDirectory(dir=ROOT) as tmp:
            directory = Path(tmp) / "feedback"
            status, output, _, _ = self.run_session(
                "/report", "สวัสดีครับ", "/report", "1,1", "/cancel",
                "/report", "", "1", "", "", "n", "/report", "", KeyboardInterrupt(),
                "/exit", feedback_directory=directory,
            )
            self.assertEqual(status, 0)
            self.assertIn("ยังไม่มีข้อความสำหรับรายงาน", output)
            self.assertIn("เลือกหมายเลขที่แสดง", output)
            self.assertEqual(output.count("ยกเลิกการส่งออก"), 3)
            self.assertFalse(directory.exists())

    def test_consent_retries_empty_and_invalid_values_before_saving(self):
        with TemporaryDirectory(dir=ROOT) as tmp:
            directory = Path(tmp) / "feedback"

            def approve(output):
                self.assertFalse(directory.exists())
                self.assertEqual(output.count("กรุณาเลือก y/n"), 2)
                self.assertEqual(output.count("ตรวจข้อมูลส่วนตัวในทุกช่องก่อนยืนยัน"), 1)
                return "Y"

            status, output, session, calls = self.run_session(
                "สวัสดีครับ", "/report", "", "1", "", "", "", "yes", approve,
                "ขอบคุณครับ", "/exit", feedback_directory=directory,
            )
            self.assertIn("ยินยอมบันทึกไฟล์ Feedback ลงในเครื่องหรือไม่?", output)
            self.assertIn("พิมพ์ y เพื่อยืนยัน", output)
            self.assertIn("พิมพ์ n เพื่อยกเลิก", output)
            self.assertEqual(session.prompt.call_args_list.count(call("ยืนยัน (y/n): ")), 3)
            self.assertEqual(status, 0)
            self.assertEqual(calls, [call("สวัสดีครับ"), call("ขอบคุณครับ")])
            self.assertEqual(len(list(directory.glob("*.json"))), 1)

    def test_consent_decline_or_cancel_returns_to_chat_without_creating_a_report(self):
        with TemporaryDirectory(dir=ROOT) as tmp:
            directory = Path(tmp) / "feedback"
            for consent in ("n", "N", "/cancel", KeyboardInterrupt(), EOFError()):
                with self.subTest(consent=consent):
                    status, output, _, calls = self.run_session(
                        "สวัสดีครับ", "/report", "", "1", "", "", consent,
                        "ขอบคุณครับ", "/exit", feedback_directory=directory,
                    )
                    self.assertEqual(status, 0)
                    self.assertIn("ยกเลิกการส่งออก", output)
                    self.assertEqual(calls, [call("สวัสดีครับ"), call("ขอบคุณครับ")])
                    self.assertFalse(directory.exists())

    def test_latest_reports_use_new_filenames_and_keep_existing_files(self):
        with TemporaryDirectory(dir=ROOT) as tmp:
            directory = Path(tmp) / "feedback"
            directory.mkdir()
            existing = directory / "report-existing.json"
            existing.write_text("เดิม", encoding="utf-8")
            report = ("/report", "", "1", "", "", "y")
            status, _, _, _ = self.run_session(
                "สวัสดีครับ", "ขอบคุณครับ", *report, *report, "/exit", feedback_directory=directory,
            )
            self.assertEqual(status, 0)
            self.assertEqual(existing.read_text(encoding="utf-8"), "เดิม")
            created = set(directory.glob("*.json")) - {existing}
            self.assertEqual(len(created), 2)
            for saved in created:
                [turn] = json.loads(saved.read_text(encoding="utf-8"))["turns"]
                self.assertEqual(turn["raw_input"], "ขอบคุณครับ")

    def test_file_io_error_returns_to_chat_and_preserves_existing_path(self):
        with TemporaryDirectory(dir=ROOT) as tmp:
            directory = Path(tmp) / "feedback"
            directory.write_text("ข้อมูลทดสอบ", encoding="utf-8")
            status, output, _, calls = self.run_session(
                "สวัสดีครับ", "/report", "", "1", "", "", "y", "ขอบคุณครับ", "/exit",
                feedback_directory=directory,
            )
            self.assertEqual(status, 0)
            self.assertIn("บันทึกรายงานไม่สำเร็จ", output)
            self.assertEqual(directory.read_text(encoding="utf-8"), "ข้อมูลทดสอบ")
            self.assertEqual(calls, [call("สวัสดีครับ"), call("ขอบคุณครับ")])

    def test_write_error_removes_partial_report(self):
        def fail_after_open(**options):
            file = NamedTemporaryFile(**options)
            write = file.write

            def fail_after_write(payload):
                write(payload[:10])
                raise OSError("simulated short write")

            file.write = fail_after_write
            return file

        with TemporaryDirectory(dir=ROOT) as tmp:
            directory = Path(tmp) / "feedback"
            with patch("terminal_feedback.NamedTemporaryFile", side_effect=fail_after_open):
                status, output, _, _ = self.run_session(
                    "สวัสดีครับ", "/report", "", "1", "", "", "y", "/exit", feedback_directory=directory,
                )
            self.assertEqual(status, 0)
            self.assertIn("บันทึกรายงานไม่สำเร็จ", output)
            self.assertEqual(list(directory.iterdir()), [])

    def test_normal_exit_discards_turns_without_creating_a_report(self):
        with TemporaryDirectory(dir=ROOT) as tmp:
            directory = Path(tmp) / "feedback"
            status, _, _, _ = self.run_session("สวัสดีครับ", "ขอบคุณครับ", "/exit", feedback_directory=directory)
            self.assertEqual(status, 0)
            self.assertFalse(directory.exists())

    def test_recent_turns_remain_bounded_without_truncating_exportable_input(self):
        messages = [f"ตัวอย่าง {index}" for index in range(11)]
        long_message = "ก" * 2049
        with TemporaryDirectory(dir=ROOT) as tmp:
            directory = Path(tmp) / "feedback"
            _, output, _, calls = self.run_session(
                *messages, long_message, "/report", "11", "10", "1", "", "", "y", "/exit",
                feedback_directory=directory,
            )
            [saved] = directory.glob("*.json")
            [turn] = json.loads(saved.read_text(encoding="utf-8"))["turns"]
            self.assertEqual(turn["raw_input"], messages[1])
            self.assertEqual(calls[-1], call(long_message))
            self.assertIn("เกินขอบเขตสำหรับ /report", output)
