"""Interactive terminal client for the Thai conversation prototype."""

from collections import deque
from pathlib import Path
import sys
from uuid import uuid4

from terminal_feedback import (
    ENGINE_VERSION, MAX_INPUT_POINTS, MAX_RESPONSE_POINTS, MAX_TURNS, FeedbackTurn, collect_feedback,
)
from thai_ai import engine, session as session_api
from thai_ai.result import Result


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
        display(_SLANT_BANNER, "")
    display(f"  THAI-ANTI-SCAM-AI  |  V{ENGINE_VERSION}", "bold")
    print()
    print("  พิมพ์ข้อความแล้วกด Enter เพื่อสนทนา")
    print("  /reset  ล้างความจำและประวัติในรอบแชต แล้ววาดหน้าจอสนทนาใหม่")
    print("  /debug  เปิด/ปิดข้อมูลการตัดสินใจ")
    print("  /trace  เปิด/ปิดข้อมูลข้อความดิบ")
    print("  /report เลือกบทสนทนาเพื่อส่งออก Feedback โดยสมัครใจ")
    print("  /exit   ออกจากโปรแกรม")
    print("\n\n")


def _version_matches(version, expected):
    return (
        type(version) is session_api.SessionVersion
        and type(version.session_id) is str
        and type(version.generation) is int
        and type(version.revision) is int
        and version == expected
    )


def _checked_next_state(proposal, state, turn_id):
    if type(proposal) is not session_api.TransitionResult:
        raise session_api.SessionProcessingError("invalid_transition_record")
    result = proposal.result
    if type(result) is not session_api.SessionResult or type(result.evidence) is not session_api.DecisionEvidence:
        raise session_api.SessionProcessingError("invalid_decision_record")

    base = state.version
    evidence = result.evidence
    if not _version_matches(proposal.base, base) or type(evidence.turn_id) is not str or evidence.turn_id != turn_id:
        return None

    next_state = proposal.next_state
    if type(next_state) is not session_api.SessionState or type(result.status) is not session_api.Status:
        raise session_api.SessionProcessingError("invalid_transition_record")
    if type(evidence.reason) is not session_api.Reason or type(evidence.outcome) is not session_api.Outcome:
        raise session_api.SessionProcessingError("invalid_decision_evidence")
    if result.status is session_api.Status.DELEGATED:
        valid_response = type(result.response) is Result
    else:
        valid_response = type(result.response) is str and bool(result.response.strip())
    if not valid_response:
        raise session_api.SessionProcessingError("invalid_response")

    # The Session API checks language, spans and fact provenance. The Caller
    # checks the version and whether this proposal can replace its snapshot.
    writes = result.status in (session_api.Status.SET, session_api.Status.CORRECTED)
    expected_outcome = session_api.Outcome.WRITE if writes else session_api.Outcome.KEEP
    expected_version = session_api.SessionVersion(base.session_id, base.generation, base.revision + int(writes))
    if evidence.outcome is not expected_outcome or not _version_matches(next_state.version, expected_version):
        raise session_api.SessionProcessingError("invalid_transition_version")
    if writes:
        fact = next_state.name_fact
        if (
            type(fact) is not session_api.NameFact or type(fact.value) is not str or not fact.value
            or evidence.name_span is None or type(fact.provenance) is not session_api.NameProvenance
            or fact.provenance != session_api.NameProvenance(turn_id, evidence.name_span, evidence.rule_id)
        ):
            raise session_api.SessionProcessingError("invalid_write_provenance")
    elif next_state != state:
        raise session_api.SessionProcessingError("unexpected_state_change")
    return next_state


def _show_debug(display, turn):
    legacy = turn.legacy
    evidence = turn.result.evidence
    if legacy is not None:
        heading = f"[Intent: {legacy.intent} | Rule ID: {legacy.rule_id}]"
    else:
        heading = f"[Session Status: {turn.result.status} | Rule ID: {evidence.rule_id}]"
    details = [
        f"Reason: {evidence.reason}", f"State outcome: {evidence.outcome}",
        f"generation: {turn.generation}", f"revision: {turn.revision}",
    ]
    for label, value in (
        ("name_span", evidence.name_span), ("cue_span", evidence.cue_span),
        ("prior_fact_turn_id", evidence.prior_fact_turn_id),
    ):
        if value is not None:
            details.append(f"{label}: {value}")
    display(f"{heading} {' | '.join(details)}", "ansibrightblack")


def _chat_loop(console, display, chat_prompt, feedback_directory, recent):
    session_id = uuid4().hex
    state = session_api.new_session(session_id=session_id)
    turn_number = 0
    debug = False
    trace = False

    banner(display, console.output.get_size().columns)

    while True:
        message = console.prompt(chat_prompt)
        command = message.strip().lower() if type(message) is str else None

        if command == "/exit":
            print("\nขอบคุณที่ทดลองใช้งานครับ")
            return 0

        if command == "/reset":
            base = state.version
            candidate = session_api.reset_session(state, session_id=session_id)
            expected = session_api.SessionVersion(session_id, base.generation + 1, 0)
            if (
                state.version != base or type(candidate) is not session_api.SessionState
                or not _version_matches(candidate.version, expected) or candidate.name_fact is not None
            ):
                display("ล้างความจำไม่สำเร็จครับ", "ansired")
                continue
            state = candidate
            recent.clear()
            console.default_buffer.reset()
            console.output.erase_screen()
            console.output.cursor_goto(0, 0)
            console.output.flush()
            banner(display, console.output.get_size().columns)
            print("ล้างความจำและประวัติในรอบแชตแล้วครับ")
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
            print("/reset ล้างความจำและประวัติในรอบแชต /report ส่งออกเมื่อยืนยันเท่านั้น\n")
            continue

        if command == "/report":
            collect_feedback(console.prompt, recent, feedback_directory)
            continue

        if trace and type(message) is str:
            points = " ".join(f"U+{ord(char):04X}" for char in message)
            print(f"[TRACE] Raw Input: {ascii(message)}")
            print(f"[TRACE] Code points: {points or '(empty)'}")
            print(f"[TRACE] Code point count: {len(message)}")

        turn_number += 1
        turn_id = f"t{turn_number}"
        try:
            proposal = session_api.transition(message, state, session_id=session_id, turn_id=turn_id)
            next_state = _checked_next_state(proposal, state, turn_id)
        except (session_api.InvalidSessionMetadataError, session_api.InvalidSessionStateError):
            raise
        except session_api.SessionProcessingError:
            display("ประมวลผลข้อความไม่สำเร็จครับ ลองส่งใหม่ได้เลย", "ansired")
            continue
        except (TypeError, ValueError) as error:
            display(f"Input Error: {ascii(str(error))}\n", "ansired")
            continue

        if next_state is None:
            display("STALE_TRANSITION", "ansired")
            continue

        # One in-flight Turn in this loop. No terminal I/O between the version
        # check and the commit, and no retry if publication later fails.
        state = next_state
        turn = FeedbackTurn(message, proposal.result, state.version.generation, state.version.revision)
        display("thai-anti-scam-ai: ", "bold ansicyan", end="")
        print(turn.response)

        if len(message) <= MAX_INPUT_POINTS and len(turn.response) <= MAX_RESPONSE_POINTS:
            recent.append(turn)
        else:
            print("ข้อความหรือคำตอบเกินขอบเขตสำหรับ /report")

        if debug:
            _show_debug(display, turn)

        print()


def chat(session, display, *, chat_prompt="คุณ: ", feedback_directory=FEEDBACK_DIRECTORY, recent=None):
    if recent is None:
        recent = deque(maxlen=MAX_TURNS)
    recent.clear()
    try:
        return _chat_loop(session, display, chat_prompt, feedback_directory, recent)
    except (EOFError, KeyboardInterrupt):
        print("\n\nออกจาก thai-anti-scam-ai")
        return 0
    except (session_api.InvalidSessionMetadataError, session_api.InvalidSessionStateError):
        print("ไม่สามารถใช้สถานะการสนทนาได้ กรุณาเปิด Terminal Chat ใหม่", file=sys.stderr)
        return 1
    except OSError:
        print("เทอร์มินัลทำงานไม่สำเร็จ โปรแกรมจะปิดการสนทนา", file=sys.stderr)
        return 1
    finally:
        recent.clear()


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
                for turn in reversed(recent):
                    yield turn.raw_input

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
