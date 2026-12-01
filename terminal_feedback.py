"""Collect and export selected terminal turns after explicit consent."""

from dataclasses import dataclass, field
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from thai_ai import engine
from thai_ai.result import Result
from thai_ai.session import SessionResult, Status


ENGINE_VERSION = "0.1"
LEGACY_SCHEMA_VERSION = 1
SESSION_SCHEMA_VERSION = 2
MAX_TURNS = 10
MAX_INPUT_POINTS = 2048
MAX_RESPONSE_POINTS = 4096
MAX_NOTE_POINTS = 1000
CATEGORIES = {"1": "correct", "2": "incorrect"}


@dataclass(frozen=True, slots=True)
class FeedbackTurn:
    """A published reply and the version at which it was accepted."""

    raw_input: str = field(repr=False)
    result: SessionResult
    generation: int
    revision: int

    @property
    def legacy(self) -> Result | None:
        if self.result.status is Status.DELEGATED:
            return self.result.response
        return None

    @property
    def response(self) -> str:
        legacy = self.legacy
        return legacy.response if legacy is not None else self.result.response


class _Cancelled(Exception):
    pass


def _answer(prompt, question):
    text = prompt(question)
    if text.strip().lower() == "/cancel":
        raise _Cancelled
    return text


def _escape_nonprinting(text, *, allow_newlines=False):
    return "".join(
        char if char.isprintable() or (allow_newlines and char == "\n") else json.dumps(char)[1:-1]
        for char in text
    )


def _json(value, *, indent=None):
    text = json.dumps(value, ensure_ascii=False, indent=indent)
    # Preserve printable Thai and the JSON layout while escaping hidden characters.
    return _escape_nonprinting(text, allow_newlines=True)


def _select_turns(prompt, recent):
    choices = {str(number): turn for number, turn in enumerate(reversed(recent), 1)}
    for number, turn in choices.items():
        raw = turn.raw_input
        legacy = turn.legacy
        label = legacy.intent if legacy is not None else turn.result.status
        snippet = _json(raw[:60]) + ("..." if len(raw) > 60 else "")
        print(f"  {number}. {snippet} [{label}]")

    while True:
        text = _answer(prompt, "เลือกข้อความ (Enter = ล่าสุด หรือพิมพ์ 1,3): ").strip()
        keys = [key.strip() for key in text.split(",")] if text else ["1"]
        if len(keys) == len(set(keys)) and all(key in choices for key in keys):
            return [choices[key] for key in keys]
        print("เลือกหมายเลขที่แสดงโดยไม่ซ้ำกัน หรือพิมพ์ /cancel")


def _note(prompt, question):
    while True:
        text = _answer(prompt, question)
        if len(text) <= MAX_NOTE_POINTS:
            return text if text.strip() else None
        print(f"กรอกได้สูงสุด {MAX_NOTE_POINTS} code points")


def _describe_turn(prompt, turn, version):
    print(f"\nข้อความ {_json(turn.raw_input)}")
    print(f"คำตอบ {_json(turn.response)}")
    while True:
        category = _answer(prompt, "ผลคำตอบ (1 = ตรงเจตนา, 2 = ไม่ตรงเจตนา): ").strip()
        if category in CATEGORIES:
            break
        print("เลือก 1 หรือ 2 หรือพิมพ์ /cancel")
    record = {"raw_input": turn.raw_input}
    legacy = turn.legacy
    if legacy is not None:
        record.update(actual_intent=legacy.intent, actual_response=legacy.response, rule_id=legacy.rule_id)
        if version == SESSION_SCHEMA_VERSION:
            record["kind"] = "legacy"
    else:
        evidence = turn.result.evidence
        record.update(
            kind="session",
            actual_response=turn.response,
            rule_id=evidence.rule_id,
            session_status=turn.result.status,
            decision_reason=evidence.reason,
            state_outcome=evidence.outcome,
            generation=turn.generation,
            revision=turn.revision,
            name_span=evidence.name_span,
            cue_span=evidence.cue_span,
        )
    record.update(
        feedback_category=CATEGORIES[category],
        user_intended_meaning=_note(prompt, "เจตนาที่ต้องการสื่อ (Enter เพื่อข้าม): "),
        user_comment=_note(prompt, "ความคิดเห็น (Enter เพื่อข้าม): "),
    )
    return record


def _source_fingerprint():
    source = Path(engine.__file__).resolve().parent
    digest = sha256()
    for path in sorted(source.rglob("*.py"), key=lambda path: path.relative_to(source).as_posix()):
        digest.update(path.relative_to(source).as_posix().encode("utf-8") + b"\0")
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def _write_report(directory, payload):
    if directory.is_symlink():
        raise OSError("feedback/ must be a local directory, not a symbolic link")
    directory.mkdir(mode=0o700, exist_ok=True)
    file = NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="\n", dir=directory,
        prefix="report-", suffix=".json", delete=False,
    )
    path = Path(file.name)
    try:
        with file:
            file.write(payload)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path


def collect_feedback(prompt, recent, directory):
    if not recent:
        print("\nยังไม่มีข้อความสำหรับรายงาน\n")
        return

    print(f"\nเลือกจากคู่ข้อความและคำตอบล่าสุดที่เก็บได้ สูงสุด {MAX_TURNS} คู่")
    print("ข้ามข้อความที่มีชื่อ เบอร์โทร IP พาธ หรือข้อมูลระบุตัวตน ยกเลิกด้วย /cancel, Ctrl+C หรือ Ctrl+D")

    try:
        chosen = _select_turns(prompt, recent)
        has_session_reply = any(turn.legacy is None for turn in chosen)
        version = SESSION_SCHEMA_VERSION if has_session_reply else LEGACY_SCHEMA_VERSION
        turns = [_describe_turn(prompt, turn, version) for turn in chosen]
        report = {
            "schema_version": version,
            "engine": {"version": ENGINE_VERSION, "source_sha256": _source_fingerprint(), "commit": None},
            "turns": turns,
            "consent": True,
        }
        payload = _json(report, indent=2) + "\n"
        print("\nตัวอย่าง JSON ที่จะบันทึกหากยืนยัน ตรวจข้อมูลส่วนตัวในทุกช่องก่อนยืนยัน")
        print(payload, end="")
        print("\nยินยอมบันทึกไฟล์ Feedback ลงในเครื่องหรือไม่?\n"
              "พิมพ์ y เพื่อยืนยัน\n"
              "พิมพ์ n เพื่อยกเลิก")
        while True:
            consent = _answer(prompt, "ยืนยัน (y/n): ").strip().lower()
            if consent == "y":
                break
            if consent == "n":
                raise _Cancelled
            print("กรุณาเลือก y/n")
        path = _write_report(directory, payload)
    except (_Cancelled, EOFError, KeyboardInterrupt):
        print("\nยกเลิกการส่งออก\n")
    except OSError as error:
        print(f"\nบันทึกรายงานไม่สำเร็จ ({ascii(str(error))})\n")
    else:
        print(f"\nบันทึกรายงานที่ {_escape_nonprinting(str(path))}\n")
