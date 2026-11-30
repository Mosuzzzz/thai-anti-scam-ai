"""Interactive terminal client for the Thai conversation prototype."""

from collections import deque
from pathlib import Path
import sys

from terminal_feedback import (
    ENGINE_VERSION, MAX_INPUT_POINTS, MAX_RESPONSE_POINTS, MAX_TURNS, collect_feedback,
)
from thai_ai import engine


COMMANDS = ("/reset", "/debug", "/trace", "/report", "/help", "/exit")
FEEDBACK_DIRECTORY = Path(__file__).resolve().parent / "feedback"

# Generated from FIGlet's slant.flf by Glenn Chappell (1993), with font
# layout metadata updated by Paul Burton (1996). See DESIGN.md, H-062.
_SLANT_BANNER = r"""
  ________  _____    ____     ___    _   ____________    _____ _________    __  ___      ___    ____
 /_  __/ / / /   |  /  _/    /   |  / | / /_  __/  _/   / ___// ____/   |  /  |/  /     /   |  /  _/
  / / / /_/ / /| |  / /_____/ /| | /  |/ / / /  / /_____\__ \/ /   / /| | / /|_/ /_____/ /| |  / /
 / / / __  / ___ |_/ /_____/ ___ |/ /|  / / / _/ /_____/__/ / /___/ ___ |/ /  / /_____/ ___ |_/ /
/_/ /_/ /_/_/  |_/___/    /_/  |_/_/ |_/ /_/ /___/    /____/\____/_/  |_/_/  /_/     /_/  |_/___/
"""
_SLANT_BANNER_WIDTH = max(map(len, _SLANT_BANNER.splitlines()))


def command_options(before_cursor, after_cursor):
    if after_cursor or not before_cursor.startswith("/"):
        return ()
    prefix = before_cursor.lower()
    return tuple(command for command in COMMANDS if command.startswith(prefix) and command != prefix)


def banner(display, columns):
    if columns >= _SLANT_BANNER_WIDTH:
        display(_SLANT_BANNER, "ansiwhite")
    display(f"  THAI-ANTI-SCAM-AI  |  V{ENGINE_VERSION}", "bold ansiwhite")
    print()
    print("  พิมพ์ข้อความแล้วกด Enter เพื่อสนทนา")
    print("  /reset  วาดหน้าจอสนทนาใหม่")
    print("  /debug  เปิด/ปิดข้อมูลการตัดสินใจ")
    print("  /trace  เปิด/ปิดข้อมูลข้อความดิบ")
    print("  /report เลือกบทสนทนาเพื่อส่งออก Feedback โดยสมัครใจ")
    print("  /exit   ออกจากโปรแกรม")
    print("\n\n")


def chat(session, display, *, chat_prompt="คุณ: ", feedback_directory=FEEDBACK_DIRECTORY, recent=None):
    if recent is None:
        recent = deque(maxlen=MAX_TURNS)
    debug = False
    trace = False

    banner(display, session.output.get_size().columns)

    while True:
        try:
            message = session.prompt(chat_prompt)
        except (EOFError, KeyboardInterrupt):
            print("\n\nออกจาก thai-anti-scam-ai")
            return 0

        command = message.strip().lower()

        if command == "/exit":
            print("\nขอบคุณที่ทดลองใช้งานครับ")
            return 0

        if command == "/reset":
            session.output.erase_screen()
            session.output.cursor_goto(0, 0)
            session.output.flush()
            banner(display, session.output.get_size().columns)
            continue

        if command == "/debug":
            debug = not debug
            status = "ON" if debug else "OFF"
            print(f"\n[DEBUG: {status}]\n")
            continue

        if command == "/trace":
            trace = not trace
            print(f"\n[TRACE: {'ON' if trace else 'OFF'}]")
            if trace:
                print(f"[TRACE] Python: {sys.version.split()[0]} ({ascii(sys.executable)})")
                print(f"[TRACE] thai_ai.engine: {ascii(engine.__file__)}")
            print()
            continue

        if command == "/help":
            print(f"\nคำสั่ง: {' '.join(COMMANDS)}\n")
            continue

        if command == "/report":
            collect_feedback(session.prompt, recent, feedback_directory)
            continue

        if trace:
            points = " ".join(f"U+{ord(char):04X}" for char in message)
            print(f"[TRACE] Raw Input: {ascii(message)}")
            print(f"[TRACE] Code points: {points or '(empty)'}")
            print(f"[TRACE] Code point count: {len(message)}")

        try:
            result = engine.process_text(message)
        except (TypeError, ValueError) as error:
            display(f"Input Error: {ascii(str(error))}\n", "ansired")
            continue

        display("thai-anti-scam-ai: ", "bold ansicyan", end="")
        print(result.response)

        if len(message) <= MAX_INPUT_POINTS and len(result.response) <= MAX_RESPONSE_POINTS:
            recent.append((message, result))
        else:
            print("ข้อความหรือคำตอบเกินขอบเขตสำหรับ /report")

        if debug:
            display(f"[Intent: {result.intent} | Rule ID: {result.rule_id}]", "ansibrightblack")

        print()


def main():
    try:
        from prompt_toolkit import PromptSession, print_formatted_text
        from prompt_toolkit.completion import Completer, Completion, ConditionalCompleter
        from prompt_toolkit.filters import Condition
        from prompt_toolkit.formatted_text import FormattedText
        from prompt_toolkit.history import DummyHistory
        from prompt_toolkit.output import create_output
    except ModuleNotFoundError as error:
        if error.name not in {"prompt_toolkit", "wcwidth"}:
            raise
        print(f"ไม่พบ {error.name} สำหรับ Terminal Chat", file=sys.stderr)
        print("เปิด Virtual Environment ของโครงการก่อนติดตั้งหรือเปิดแชต", file=sys.stderr)
        print("  macOS/Linux: source .venv/bin/activate", file=sys.stderr)
        print("  python3 -B -m pip install -r requirements-chat.txt", file=sys.stderr)
        print(r"  PowerShell: .\.venv\Scripts\python.exe -B -m pip install -r requirements-chat.txt", file=sys.stderr)
        print("ดูขั้นตอนสร้าง Virtual Environment ใน README.md", file=sys.stderr)
        return 1

    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("กรุณาเปิด Terminal Chat ในเทอร์มินัลแบบโต้ตอบ", file=sys.stderr)
        return 1

    chat_prompt = FormattedText([("bold ansigreen", "คุณ: ")])
    recent = deque(maxlen=MAX_TURNS)

    class CommandCompleter(Completer):
        def get_completions(self, document, complete_event):
            prefix = document.text_before_cursor
            for command in command_options(prefix, document.text_after_cursor):
                yield Completion(command, start_position=-len(prefix))

    class RecentChatHistory(DummyHistory):
        async def load(self):
            if session.message is chat_prompt:
                for raw, _ in reversed(recent):
                    yield raw

    output = create_output()
    session = PromptSession(
        chat_prompt,
        history=RecentChatHistory(),
        output=output,
        reserve_space_for_menu=len(COMMANDS) + 1,
    )

    @Condition
    def completing_command():
        document = session.default_buffer.document
        return session.message is chat_prompt and bool(
            command_options(document.text_before_cursor, document.text_after_cursor)
        )

    session.completer = ConditionalCompleter(CommandCompleter(), filter=completing_command)
    session.complete_while_typing = completing_command

    def display(text, style, *, end="\n"):
        print_formatted_text(FormattedText([(style, text)]), end=end, output=output)

    return chat(session, display, chat_prompt=chat_prompt, recent=recent)


if __name__ == "__main__":
    raise SystemExit(main())
