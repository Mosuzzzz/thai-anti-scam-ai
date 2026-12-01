"""Run explicitly with the README virtual environment and pinned chat dependencies."""

import asyncio
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import prompt_toolkit
from prompt_toolkit.history import History
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

import run_chat
from tests.test_terminal_session_integration import (
    INTRO, PREFIX, RECALL, RECALL_REPLY, RESET_REPLY, ROOT, SET_REPLY, UNKNOWN_REPLY,
)


STREAM_END = object()


class InteractiveStream(StringIO):
    def isatty(self):
        return True


class LivePromptTests(unittest.TestCase):
    def drive_main(self, *actions):
        actions = iter(actions)
        loaded_history = []
        timeouts = []
        output = InteractiveStream()
        prompt_session = prompt_toolkit.PromptSession

        with create_pipe_input() as pipe:
            class DrivenPrompt(prompt_session):
                def __init__(self, *args, **kwargs):
                    super().__init__(*args, **dict(kwargs, input=pipe, output=DummyOutput()))

                def prompt(self, *args, **kwargs):
                    action = next(actions, b"\x04")
                    original_pre_run = kwargs.pop("pre_run", None)
                    handles = []
                    history = self.default_buffer.history

                    def pre_run():
                        if original_pre_run is not None:
                            original_pre_run()
                        handles.append(asyncio.get_running_loop().call_later(3, time_out))
                        if action is None:  # A real Up binding fed after the History loads.
                            return
                        if action is STREAM_END:
                            pipe.close()
                        elif isinstance(action, bytes):
                            pipe.send_bytes(action)
                        else:
                            pipe.send_text(action + "\r")

                    def time_out():
                        timeouts.append(action)
                        self.app.exit(exception=EOFError())

                    try:
                        if action is None:
                            self_history_load = history.load

                            async def observe():
                                items = []
                                async for text in self_history_load():
                                    items.append(text)
                                    yield text
                                loaded_history.append((history, items))
                                pipe.send_bytes(b"\x1b[A\r")

                            with patch.object(history, "load", observe):
                                return super().prompt(*args, pre_run=pre_run, **kwargs)
                        return super().prompt(*args, pre_run=pre_run, **kwargs)
                    finally:
                        for handle in handles:
                            handle.cancel()

            with (
                patch.object(prompt_toolkit, "PromptSession", DrivenPrompt),
                patch.object(prompt_toolkit.output, "create_output", new=DummyOutput),
                patch.object(sys, "stdin", InteractiveStream()),
                redirect_stdout(output),
            ):
                status = run_chat.main()
        self.assertEqual(timeouts, [], "PromptSession did not consume the scheduled input")
        return status, output.getvalue(), loaded_history

    def test_m05_real_history_and_up_binding_drop_pre_reset_input(self):
        status, output, histories = self.drive_main(INTRO, None, "/reset", None, RECALL, "/exit")
        self.assertEqual(status, 0)
        self.assertEqual(len(histories), 2)
        self.assertTrue(all(isinstance(history, History) for history, _ in histories))
        self.assertEqual(histories[0][1], [INTRO])
        self.assertEqual(histories[1][1], [], "Up after Reset loaded the previous generation")
        self.assertIn(RESET_REPLY, output)
        self.assertIn("ผมจำชื่อนี้อยู่แล้วครับ", output)
        self.assertIn("กรุณาพิมพ์ข้อความก่อนครับ", output)
        self.assertIn(UNKNOWN_REPLY, output)

    def test_m10_real_ctrl_c_and_ctrl_d_close_the_session(self):
        for scenario, key in (("Ctrl+C", b"\x03"), ("Ctrl+D", b"\x04"), ("EOF", STREAM_END)):
            with self.subTest(scenario=scenario):
                status, output, _ = self.drive_main(INTRO, key)
                self.assertEqual(status, 0)
                self.assertIn("ออกจาก thai-anti-scam-ai", output)
                self.assertIn(SET_REPLY, output)

    def test_m11_non_interactive_startup_rejects_without_entering_chat(self):
        error = StringIO()
        with patch.object(sys, "stdin", StringIO()), redirect_stderr(error):
            self.assertEqual(run_chat.main(), 1)
        self.assertIn("เทอร์มินัลแบบโต้ตอบ", error.getvalue())


# This child drives the real entry point from a minimal relocated checkout. The audit
# hook fails closed on external processes and network access during the smoke test.
_RELOCATED_STARTUP = r"""
import asyncio
from io import StringIO
import os
from pathlib import Path
import runpy
import sys

import prompt_toolkit
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

def protect(event, args):
    if event in ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn",
                 "socket.connect", "socket.getaddrinfo", "socket.sendto"):
        raise AssertionError(f"unexpected runtime operation: {event}")
    if event in ("open", "os.listdir", "os.scandir") and args and isinstance(args[0], (str, bytes)):
        if ".git" in Path(os.fsdecode(args[0])).parts:
            raise AssertionError("runtime consulted Git metadata")

class InteractiveInput(StringIO):
    def isatty(self):
        return True

class InteractiveOutput:
    def __getattr__(self, name):
        return getattr(sys.__stdout__, name)

    def isatty(self):
        return True

mode, *messages = sys.argv[1:]
inputs = iter(messages)
sys.stdin = InteractiveInput()
sys.stdout = InteractiveOutput()
original_prompt = prompt_toolkit.PromptSession
sys.addaudithook(protect)

with create_pipe_input() as pipe:
    class ScriptedPrompt(original_prompt):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **dict(kwargs, input=pipe, output=DummyOutput()))

        def prompt(self, *args, **kwargs):
            message = next(inputs, "/exit")
            original_pre_run = kwargs.pop("pre_run", None)
            handles = []

            def pre_run():
                if original_pre_run:
                    original_pre_run()
                # Give the real prompt event loop a bounded exit on fixture failure.
                handles.append(asyncio.get_running_loop().call_later(3, pipe.send_bytes, b"\x03"))
                pipe.send_text(message + "\r")

            try:
                return super().prompt(*args, pre_run=pre_run, **kwargs)
            finally:
                for handle in handles:
                    handle.cancel()

    prompt_toolkit.PromptSession = ScriptedPrompt
    prompt_toolkit.output.create_output = DummyOutput
    if mode == "script":
        runpy.run_path("run_chat.py", run_name="__main__")
    else:
        runpy.run_module("run_chat", run_name="__main__", alter_sys=True)
"""


class RelocatedStartupTests(unittest.TestCase):
    def test_m12_both_entry_points_from_checkout_with_no_local_settings_or_vcs(self):
        with TemporaryDirectory(dir=ROOT, prefix="terminal relocation ") as directory:
            checkout = Path(directory)
            (checkout / "thai_ai").mkdir()
            for name in ("run_chat.py", "terminal_feedback.py"):
                shutil.copyfile(ROOT / name, checkout / name)
            for source in (ROOT / "thai_ai").glob("*.py"):
                shutil.copyfile(source, checkout / "thai_ai" / source.name)
            before = {file.relative_to(checkout) for file in checkout.rglob("*")}

            for mode in ("script", "module"):
                with self.subTest(mode=mode):
                    launch = subprocess.run(
                        [sys.executable, "-B", "-E", "-X", "utf8", "-c", _RELOCATED_STARTUP,
                         mode, INTRO, RECALL, "/reset", RECALL, "/exit"],
                        cwd=checkout,
                        env={**os.environ, "PATH": ""},
                        capture_output=True,
                        timeout=15,
                    )
                    output = launch.stdout.decode("utf-8")
                    self.assertEqual(launch.returncode, 0, launch.stderr.decode("utf-8"))
                    self.assertIn("ขอบคุณที่ทดลองใช้งานครับ", output)
                    self.assertEqual({file.relative_to(checkout) for file in checkout.rglob("*")}, before)
                    expected = [SET_REPLY, RECALL_REPLY, RESET_REPLY, UNKNOWN_REPLY]
                    lines = [line.removeprefix(PREFIX) for line in output.splitlines()]
                    self.assertEqual([line for line in lines if line in expected], expected)


if __name__ == "__main__":
    unittest.main()
