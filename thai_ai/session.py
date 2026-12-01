"""Immutable Session State and entry points for the name and conversation contract."""

from dataclasses import dataclass, field, replace
from enum import StrEnum
import re
from types import MappingProxyType
from unicodedata import is_normalized, normalize

from thai_ai.engine import process_text
from thai_ai.result import Result
from thai_ai.validation import validate_input


__all__ = (
    "SessionVersion", "NameProvenance", "NameFact", "SessionState",
    "DecisionEvidence", "SessionResult", "TransitionResult",
    "Status", "Interpretation", "Owner", "Reason", "Outcome",
    "InvalidSessionMetadataError", "InvalidSessionStateError", "SessionProcessingError",
    "new_session", "transition", "reset_session",
)

type Span = tuple[int, int]


class Status(StrEnum):
    SET = "SET"
    REPEATED = "REPEATED"
    CONFLICT = "CONFLICT"
    CORRECTED = "CORRECTED"
    UNKNOWN_NAME = "UNKNOWN_NAME"
    RECALLED = "RECALLED"
    CONFIRMED_MATCH = "CONFIRMED_MATCH"
    CONFIRMED_MISMATCH = "CONFIRMED_MISMATCH"
    INVALID_NAME = "INVALID_NAME"
    CLARIFY = "CLARIFY"
    WITHDRAWAL_UNSUPPORTED = "WITHDRAWAL_UNSUPPORTED"
    DELEGATED = "DELEGATED"
    AFFIRMATION_CLARIFICATION = "AFFIRMATION_CLARIFICATION"
    THIRD_PARTY_ACKNOWLEDGED = "THIRD_PARTY_ACKNOWLEDGED"


class Interpretation(StrEnum):
    INTRODUCE = "INTRODUCE"
    CORRECT = "CORRECT"
    RECALL = "RECALL"
    CONFIRM = "CONFIRM"
    BLOCKED = "BLOCKED"
    WITHDRAW = "WITHDRAW"
    DELEGATE = "DELEGATE"
    AFFIRMATION = "AFFIRMATION"
    THIRD_PARTY_INTRODUCTION = "THIRD_PARTY_INTRODUCTION"


class Owner(StrEnum):
    USER = "USER"
    UNRESOLVED = "UNRESOLVED"
    THIRD_PARTY = "THIRD_PARTY"


class Reason(StrEnum):
    FIRST_NAME = "FIRST_NAME"
    SAME_VALUE = "SAME_VALUE"
    EXPLICIT_CORRECTION_REQUIRED = "EXPLICIT_CORRECTION_REQUIRED"
    EXPLICIT_CORRECTION = "EXPLICIT_CORRECTION"
    NO_PRIOR_NAME = "NO_PRIOR_NAME"
    FOUND = "FOUND"
    VALUE_MATCH = "VALUE_MATCH"
    VALUE_MISMATCH = "VALUE_MISMATCH"
    EMPTY_NAME = "EMPTY_NAME"
    NAME_TOO_LONG = "NAME_TOO_LONG"
    INVALID_NAME_VALUE = "INVALID_NAME_VALUE"
    AMBIGUOUS = "AMBIGUOUS"
    DEFERRED_WITHDRAWAL = "DEFERRED_WITHDRAWAL"
    LEGACY_PATH = "LEGACY_PATH"
    MISSING_CONTEXT = "MISSING_CONTEXT"
    THIRD_PARTY_STATEMENT = "THIRD_PARTY_STATEMENT"


class Outcome(StrEnum):
    WRITE = "WRITE"
    KEEP = "KEEP"


class InvalidSessionMetadataError(ValueError):
    """A request identifier is invalid or does not match the validated state."""


class InvalidSessionStateError(ValueError):
    """The supplied snapshot does not satisfy the state contract."""


class SessionProcessingError(RuntimeError):
    """A turn failed to produce a complete, valid transition."""


@dataclass(frozen=True, slots=True)
class SessionVersion:
    session_id: str
    generation: int
    revision: int


@dataclass(frozen=True, slots=True)
class NameProvenance:
    turn_id: str
    span: Span
    rule_id: str


@dataclass(frozen=True, slots=True)
class NameFact:
    value: str = field(repr=False)
    provenance: NameProvenance


@dataclass(frozen=True, slots=True)
class SessionState:
    version: SessionVersion
    name_fact: NameFact | None


@dataclass(frozen=True, slots=True)
class DecisionEvidence:
    turn_id: str
    interpretation: Interpretation
    owner: Owner
    rule_id: str | None
    reason: Reason
    name_span: Span | None
    cue_span: Span | None
    prior_fact_turn_id: str | None
    outcome: Outcome


@dataclass(frozen=True, slots=True)
class SessionResult:
    status: Status
    response: str | Result = field(repr=False)
    evidence: DecisionEvidence


@dataclass(frozen=True, slots=True)
class TransitionResult:
    base: SessionVersion
    result: SessionResult
    next_state: SessionState


_METADATA_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
_LATIN_NAME_PART = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)*")
_NAME_LIMIT = 64
_WRITE_RULES = frozenset(("name.introduce", "name.correct"))


def _valid_id(value: object) -> bool:
    return type(value) is str and _METADATA_ID.fullmatch(value) is not None


def _require_id(value: object) -> None:
    if not _valid_id(value):
        raise InvalidSessionMetadataError("invalid_session_metadata")


def _nonnegative_int(value: object) -> bool:
    return type(value) is int and value >= 0


def _valid_thai_name_part(part: str) -> bool:
    # A leading vowel opens a new cluster. Following vowels and marks need a base.
    has_base = False
    for index, char in enumerate(part):
        code = ord(char)
        if 0x0E01 <= code <= 0x0E2E:
            has_base = True
        elif 0x0E40 <= code <= 0x0E44:
            if index and not has_base:
                return False
            has_base = False
        elif not has_base or not (
            0x0E30 <= code <= 0x0E39 or code == 0x0E45 or 0x0E47 <= code <= 0x0E4E
        ):
            return False
    return has_base


def _valid_name(value: object) -> bool:
    if type(value) is not str or not 1 <= len(value) <= _NAME_LIMIT or not is_normalized("NFC", value):
        return False
    return all(
        _LATIN_NAME_PART.fullmatch(part) is not None or _valid_thai_name_part(part)
        for part in value.split(" ")
    )


def _valid_name_fact(fact: object) -> bool:
    if type(fact) is not NameFact or not _valid_name(fact.value):
        return False
    provenance = fact.provenance
    if (
        type(provenance) is not NameProvenance
        or not _valid_id(provenance.turn_id)
        or type(provenance.rule_id) is not str
        or provenance.rule_id not in _WRITE_RULES
        or type(provenance.span) is not tuple
        or len(provenance.span) != 2
    ):
        return False
    start, end = provenance.span
    return _nonnegative_int(start) and _nonnegative_int(end) and end - start == len(fact.value)


def _valid_state_fields(state: SessionState) -> bool:
    version = state.version
    if not (
        type(version) is SessionVersion
        and _valid_id(version.session_id)
        and _nonnegative_int(version.generation)
        and _nonnegative_int(version.revision)
    ):
        return False
    if version.revision == 0:
        return state.name_fact is None
    return _valid_name_fact(state.name_fact)


def _validate_state(state: SessionState, session_id: str) -> None:
    try:
        valid = type(state) is SessionState and _valid_state_fields(state)
    except AttributeError:
        # An incompletely constructed record can have the right type with missing slots.
        valid = False
    if not valid:
        raise InvalidSessionStateError("invalid_session_state")
    if state.version.session_id != session_id:
        raise InvalidSessionMetadataError("invalid_session_metadata")


def new_session(*, session_id: str) -> SessionState:
    """Build an empty snapshot for a caller-provided identifier."""
    _require_id(session_id)
    return SessionState(SessionVersion(session_id, 0, 0), None)




# Incomplete frames only reach the name guards after an anchored user-name opener.
_SPEAKERS = r"(?P<speaker>ผม|ฉัน|ดิฉัน)"
_USER_NAME = rf"{_SPEAKERS} ?ชื่อ ?"
_DP = r"(?:ครับ|ค่ะ)"
_QP = r"(?:นะ|ครับ|คะ|ค่ะ)"
_QUESTION_END = rf"(?: ?{_QP})?\??"
_INTRO_OPENER = re.compile(_USER_NAME)
_FRIEND_OPENER = re.compile(rf"เพื่อน ?{_USER_NAME}")
_AFFIRMATION = re.compile(rf"ใช่(?: ?{_DP})?")
_RECALL = re.compile(rf"(?:แล้ว ?)?{_USER_NAME}อะไร{_QUESTION_END}")
_CONFIRM_TAIL = re.compile(rf" ?ใช่ไหม{_QUESTION_END}\Z")
_WITHDRAW = re.compile(rf"ลืมชื่อ{_SPEAKERS}ได้ไหม{_QUESTION_END}")
_CORRECTION = re.compile(
    r"เมื่อกี้(?:บอกชื่อผิด|(?:(?P<male>ผม)บอกชื่อผิดครับ|(?P<female>ฉัน|ดิฉัน)บอกชื่อผิดค่ะ)) จริง ๆ "
)
# Colloquial politeness only counts as a suffix outside an explicit name boundary.
_CASUAL_POLITE = r"(?:คับ+|คร?[้๊]า+บ+|ครับบ+|จ้ะ|จ๊ะ|จ้า+|ฮะ|ฮ่ะ)"
_DECLARATION_TAIL = re.compile(rf"(?: ?(?:{_DP}|{_CASUAL_POLITE}))?\Z")
_CASUAL_TAIL = re.compile(rf"(?:{_CASUAL_POLITE}|เนอะ|เนาะ)\Z")
_CLAUSE_CUES = re.compile(
    r"(?:วันนี้|เมื่อกี้)(?:จะ)?(?:ไป|มา|ทำ|กิน|อยู่|คุย)"
    r"|(?:แบบ|อย่าง|ตาม)ที่(?:บอก|พูด|เล่า|คุย)(?:ไว้|ไป|ก่อนหน้า|แล้ว)"
)
_POLITE_END = re.compile(rf" ?{_DP}\Z")
_AMBIGUOUS_CUES = re.compile(
    r"อะไร|ใช่ไหม|หรือ|แต่|ถ้า|ไม่ได้|ไม่ใช่|ไม่ต้อง|บอกว่า|เรียกว่า|ก็ได้|พรุ่งนี้|แล้วคุณล่ะ|\?"
)
_FINAL_CUES = ("เอง", "แหละ", "ไหม", "มั้ย", "นะ", "คะ", "เหรอ")


@dataclass(frozen=True, slots=True)
class _Reading:
    interpretation: Interpretation
    name_span: Span | None = None
    reason: Reason | None = None
    cue_span: Span | None = None


def _blocked(cue_span: Span | None = None) -> _Reading:
    return _Reading(Interpretation.BLOCKED, reason=Reason.AMBIGUOUS, cue_span=cue_span)


def _guard_span(value: str, offset: int) -> Span | None:
    spans = []
    for pattern in (_AMBIGUOUS_CUES, _CLAUSE_CUES):
        match = pattern.search(value)
        if match is not None:
            spans.append(match.span())
    casual_tail = _CASUAL_TAIL.search(value)
    if casual_tail is not None and value[:casual_tail.start()].strip():
        spans.append(casual_tail.span())
    for cue in _FINAL_CUES:
        if value.endswith(cue):
            start = len(value) - len(cue)
            if value[:start].strip():
                spans.append((start, len(value)))
    if not spans:
        return None
    start, end = min(spans, key=lambda span: (span[0], -span[1]))
    return offset + start, offset + end


def _read_value(value: str, offset: int, kind: Interpretation, *, quoted: bool) -> _Reading:
    if not value:
        return _Reading(kind, reason=Reason.EMPTY_NAME)
    if not quoted:
        cue = _guard_span(value, offset)
        if cue is not None or _POLITE_END.search(value):
            return _blocked(cue)
        if (
            kind != Interpretation.CONFIRM
            and " " in value
            and not value.startswith(" ")
            and not value.endswith(" ")
            and "  " not in value
        ):
            separator = offset + value.index(" ")
            return _blocked((separator, separator + 1))
    if len(value) > _NAME_LIMIT:
        return _Reading(kind, reason=Reason.NAME_TOO_LONG)
    if not _valid_name(value):
        return _Reading(kind, reason=Reason.INVALID_NAME_VALUE)
    return _Reading(kind, name_span=(offset, offset + len(value)))


def _read_payload(payload: str, offset: int, kind: Interpretation) -> _Reading:
    allow_confirmation = kind == Interpretation.INTRODUCE
    if payload.startswith('"'):
        end_quote = payload.find('"', 1)
        if end_quote == -1:
            return _blocked()
        tail = payload[end_quote + 1:]
        if allow_confirmation and _CONFIRM_TAIL.fullmatch(tail):
            kind = Interpretation.CONFIRM
        elif not _DECLARATION_TAIL.fullmatch(tail):
            return _blocked()
        return _read_value(payload[1:end_quote], offset + 1, kind, quoted=True)
    if '"' in payload:
        return _blocked()

    confirmation = _CONFIRM_TAIL.search(payload) if allow_confirmation else None
    if confirmation is not None:
        return _read_value(payload[:confirmation.start()], offset, Interpretation.CONFIRM, quoted=False)
    polite = _POLITE_END.search(payload)
    value = payload if polite is None else payload[:polite.start()]
    return _read_value(value, offset, kind, quoted=False)


def _interpret(text: str) -> _Reading:
    if _AFFIRMATION.fullmatch(text):
        return _Reading(Interpretation.AFFIRMATION)
    friend = _FRIEND_OPENER.match(text)
    if friend is not None:
        reading = _read_payload(text[friend.end():], friend.end(), Interpretation.THIRD_PARTY_INTRODUCTION)
        if reading.name_span is not None:
            return reading
        return _Reading(Interpretation.DELEGATE)
    if _WITHDRAW.fullmatch(text):
        return _Reading(Interpretation.WITHDRAW)
    if _RECALL.fullmatch(text):
        return _Reading(Interpretation.RECALL)

    correction = _CORRECTION.match(text)
    start = correction.end() if correction else 0
    opener = _INTRO_OPENER.match(text, start)
    if opener is None:
        return _Reading(Interpretation.DELEGATE)
    if correction:
        speaker = correction["male"] or correction["female"]
        if speaker is not None and speaker != opener["speaker"]:
            return _Reading(Interpretation.DELEGATE)
    kind = Interpretation.CORRECT if correction else Interpretation.INTRODUCE
    return _read_payload(text[opener.end():], opener.end(), kind)


_RULE_IDS = MappingProxyType({
    Interpretation.INTRODUCE: "name.introduce",
    Interpretation.CORRECT: "name.correct",
    Interpretation.RECALL: "name.recall",
    Interpretation.CONFIRM: "name.confirm",
    Interpretation.BLOCKED: "name.clarify",
    Interpretation.WITHDRAW: "name.withdraw",
    Interpretation.DELEGATE: None,
    Interpretation.AFFIRMATION: "conversation.affirmation",
    Interpretation.THIRD_PARTY_INTRODUCTION: "conversation.friend_name",
})
_EVIDENCE_OWNERS = MappingProxyType({
    Interpretation.DELEGATE: Owner.UNRESOLVED,
    Interpretation.AFFIRMATION: Owner.UNRESOLVED,
    Interpretation.THIRD_PARTY_INTRODUCTION: Owner.THIRD_PARTY,
})
_REPLIES = MappingProxyType({
    Status.SET: "ยินดีที่ได้รู้จักครับ คุณ{name}",
    Status.RECALLED: "คุณบอกให้ผมเรียกคุณว่า {name} ครับ",
    Status.CONFIRMED_MATCH: "ใช่ครับ คุณบอกให้ผมเรียกคุณว่า {name}",
    Status.CONFIRMED_MISMATCH: "ชื่อนี้ไม่ตรงกับที่คุณบอกไว้ ก่อนหน้านี้คุณบอกให้ผมเรียกคุณว่า {name} ครับ",
    Status.UNKNOWN_NAME: "ผมยังไม่ทราบชื่อของคุณครับ ลองแนะนำตัวให้ผมรู้จักได้เลย",
    Status.REPEATED: "ผมจำชื่อนี้อยู่แล้วครับ",
    Status.CORRECTED: "รับทราบครับ จากนี้ผมจะเรียกคุณว่า {name}",
    Status.CONFLICT: "ถ้าต้องการแก้ชื่อ กรุณาบอกให้ครบประโยคครับ เช่น เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า",
    Status.CLARIFY: 'ผมยังแยกชื่อหรือคำถามได้ไม่ชัดครับ ลองระบุชื่อในเครื่องหมายคำพูด เช่น ผมชื่อ"ฟ้า" หรือถามว่า ผมชื่อฟ้าใช่ไหม',
    Status.WITHDRAWAL_UNSUPPORTED: "ตอนนี้ผมยังลืมเฉพาะชื่อไม่ได้ครับ คำขอนี้ไม่ได้เปลี่ยนข้อมูลในบทสนทนา",
    Status.AFFIRMATION_CLARIFICATION: "ขอรายละเอียดอีกนิดครับ คุณหมายถึงเรื่องไหน",
    Status.THIRD_PARTY_ACKNOWLEDGED: "อ๋อ คุณมีเพื่อนชื่อ{name}นี่เองครับ",
})
_INVALID_NAME_REPLIES = MappingProxyType({
    Reason.EMPTY_NAME: "ลองบอกชื่อที่อยากให้ผมเรียกด้วยนะครับ เช่น ผมชื่อเมฆ",
    Reason.NAME_TOO_LONG: "ชื่อยาวเกิน 64 อักขระครับ ลองใช้ชื่อที่สั้นลง โดยระบบนับสระและวรรณยุกต์แยกด้วย",
    Reason.INVALID_NAME_VALUE: "ผมยังใช้ชื่อรูปแบบนี้ไม่ได้ครับ ลองบอกชื่อที่อยากให้เรียกอีกครั้ง เช่น ผมชื่อฟ้า",
})
_WRITE_STATUSES = frozenset((Status.SET, Status.CORRECTED))
_READ_PRIOR_STATUSES = frozenset((
    Status.RECALLED, Status.CONFIRMED_MATCH, Status.CONFIRMED_MISMATCH,
    Status.REPEATED, Status.CONFLICT, Status.CORRECTED,
))


def _decide(reading: _Reading, name: str | None, fact: NameFact | None) -> tuple[Status, Reason]:
    kind = reading.interpretation
    if kind == Interpretation.DELEGATE:
        return Status.DELEGATED, Reason.LEGACY_PATH
    if kind == Interpretation.AFFIRMATION:
        return Status.AFFIRMATION_CLARIFICATION, Reason.MISSING_CONTEXT
    if kind == Interpretation.THIRD_PARTY_INTRODUCTION:
        return Status.THIRD_PARTY_ACKNOWLEDGED, Reason.THIRD_PARTY_STATEMENT
    if kind == Interpretation.WITHDRAW:
        return Status.WITHDRAWAL_UNSUPPORTED, Reason.DEFERRED_WITHDRAWAL
    if kind == Interpretation.BLOCKED:
        return Status.CLARIFY, Reason.AMBIGUOUS
    if reading.reason is not None:
        return Status.INVALID_NAME, reading.reason
    if fact is None:
        if kind == Interpretation.INTRODUCE:
            return Status.SET, Reason.FIRST_NAME
        return Status.UNKNOWN_NAME, Reason.NO_PRIOR_NAME
    if kind == Interpretation.RECALL:
        return Status.RECALLED, Reason.FOUND
    if kind == Interpretation.CONFIRM:
        if name == fact.value:
            return Status.CONFIRMED_MATCH, Reason.VALUE_MATCH
        return Status.CONFIRMED_MISMATCH, Reason.VALUE_MISMATCH
    if name == fact.value:
        return Status.REPEATED, Reason.SAME_VALUE
    if kind == Interpretation.CORRECT:
        return Status.CORRECTED, Reason.EXPLICIT_CORRECTION
    return Status.CONFLICT, Reason.EXPLICIT_CORRECTION_REQUIRED


def _reply(
    status: Status, reason: Reason, raw_text: str, next_state: SessionState, name: str | None,
) -> str | Result:
    if status == Status.DELEGATED:
        return process_text(raw_text)
    if status == Status.INVALID_NAME:
        return _INVALID_NAME_REPLIES[reason]
    template = _REPLIES[status]
    if status == Status.THIRD_PARTY_ACKNOWLEDGED:
        if name is None:
            raise ValueError("missing_friend_name")
        return template.format(name=name)
    if "{name}" in template:
        fact = next_state.name_fact
        if fact is None:
            raise ValueError("missing_response_name")
        return template.format(name=fact.value)
    return template


def _prepare_transition(raw_text: str, text: str, state: SessionState, turn_id: str) -> TransitionResult:
    reading = _interpret(text)
    span = reading.name_span
    name = None if span is None else text[slice(*span)]
    fact = state.name_fact
    status, reason = _decide(reading, name, fact)
    rule_id = _RULE_IDS[reading.interpretation]
    writes = status in _WRITE_STATUSES
    next_state = state
    if writes:
        if name is None or span is None or rule_id is None:
            raise ValueError("missing_write_evidence")
        next_state = SessionState(
            replace(state.version, revision=state.version.revision + 1),
            NameFact(name, NameProvenance(turn_id, span, rule_id)),
        )
    prior = None
    if status in _READ_PRIOR_STATUSES:
        if fact is None:
            raise ValueError("missing_prior_name_fact")
        prior = fact.provenance.turn_id
    evidence = DecisionEvidence(
        turn_id, reading.interpretation,
        _EVIDENCE_OWNERS.get(reading.interpretation, Owner.USER),
        rule_id, reason, span, reading.cue_span,
        prior,
        Outcome.WRITE if writes else Outcome.KEEP,
    )
    return TransitionResult(
        state.version, SessionResult(status, _reply(status, reason, raw_text, next_state, name), evidence), next_state,
    )


def _validate_transition(result: TransitionResult, state: SessionState, text: str, turn_id: str) -> None:
    """Check the proposed result as a unit before handing it to the caller."""
    if type(result) is not TransitionResult or type(result.result) is not SessionResult:
        raise ValueError("invalid_transition_record")
    status = result.result.status
    evidence = result.result.evidence
    if type(status) is not Status or type(evidence) is not DecisionEvidence:
        raise ValueError("invalid_decision_record")
    if (
        type(evidence.interpretation) is not Interpretation
        or type(evidence.reason) is not Reason
        or type(evidence.outcome) is not Outcome
    ):
        raise ValueError("invalid_decision_evidence")
    owner = _EVIDENCE_OWNERS.get(evidence.interpretation, Owner.USER)
    if evidence.owner is not owner or evidence.rule_id != _RULE_IDS[evidence.interpretation]:
        raise ValueError("invalid_decision_source")

    next_state = result.next_state
    base = state.version
    _validate_state(next_state, base.session_id)
    if type(result.base) is not SessionVersion or result.base != base or evidence.turn_id != turn_id:
        raise ValueError("invalid_transition_basis")
    for span in (evidence.name_span, evidence.cue_span):
        if span is not None and not (
            type(span) is tuple and len(span) == 2
            and _nonnegative_int(span[0]) and _nonnegative_int(span[1])
            and span[0] < span[1] <= len(text)
        ):
            raise ValueError("invalid_transition_span")
    if evidence.name_span is not None and not _valid_name(text[slice(*evidence.name_span)]):
        raise ValueError("invalid_name_evidence")
    if evidence.cue_span is not None and status != Status.CLARIFY:
        raise ValueError("invalid_clarification_evidence")

    prior = state.name_fact
    if status in _READ_PRIOR_STATUSES:
        if prior is None or evidence.prior_fact_turn_id != prior.provenance.turn_id:
            raise ValueError("invalid_prior_name_evidence")
    elif evidence.prior_fact_turn_id is not None:
        raise ValueError("unexpected_prior_name_evidence")

    response = result.result.response
    if status == Status.DELEGATED:
        if type(response) is not Result:
            raise ValueError("invalid_delegated_response")
    elif type(response) is not str or not response.strip():
        raise ValueError("invalid_session_response")

    if status == Status.AFFIRMATION_CLARIFICATION and (
        evidence.interpretation != Interpretation.AFFIRMATION
        or evidence.reason != Reason.MISSING_CONTEXT or evidence.name_span is not None
    ):
        raise ValueError("invalid_affirmation_evidence")
    if status == Status.THIRD_PARTY_ACKNOWLEDGED and (
        evidence.interpretation != Interpretation.THIRD_PARTY_INTRODUCTION
        or evidence.reason != Reason.THIRD_PARTY_STATEMENT or evidence.name_span is None
    ):
        raise ValueError("invalid_friend_name_evidence")

    if status not in _WRITE_STATUSES:
        if evidence.outcome != Outcome.KEEP or next_state != state:
            raise ValueError("invalid_read_only_transition")
        return
    if (
        evidence.outcome != Outcome.WRITE
        or next_state.version != replace(base, revision=base.revision + 1)
        or next_state.name_fact is None
        or evidence.name_span is None
        or next_state.name_fact.value != text[slice(*evidence.name_span)]
        or next_state.name_fact.provenance != NameProvenance(turn_id, evidence.name_span, evidence.rule_id)
        or (status == Status.SET) != (prior is None)
        or (prior is not None and next_state.name_fact.value == prior.value)
    ):
        raise ValueError("invalid_name_transition")


def transition(
    text: str,
    state: SessionState,
    *,
    session_id: str,
    turn_id: str,
) -> TransitionResult:
    """Return a validated name transition without changing the caller’s snapshot."""
    _require_id(session_id)
    _require_id(turn_id)
    _validate_state(state, session_id)
    validate_input(text)
    try:
        matching_text = normalize("NFC", text.strip())
        result = _prepare_transition(text, matching_text, state, turn_id)
        _validate_transition(result, state, matching_text, turn_id)
    except Exception:
        raise SessionProcessingError("session_processing_failed") from None
    return result


def reset_session(state: SessionState, *, session_id: str) -> SessionState:
    """Build the next empty generation for the caller to commit."""
    _require_id(session_id)
    _validate_state(state, session_id)
    return SessionState(SessionVersion(session_id, state.version.generation + 1, 0), None)
