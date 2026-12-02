"""Find rule evidence in a validated, normalized matching view."""

from dataclasses import dataclass, replace
from itertools import product
from typing import Literal

from thai_ai._rule_metadata import is_rule_id, is_rule_intent
from thai_ai.guards import _Scope, _contextual_evidence
from thai_ai.normalization import normalize_text
from thai_ai.surface import canonicalize


@dataclass(frozen=True)
class Rule:
    """An authored rule with fixed literal alternatives and optional contextual signals."""

    rule_id: str
    intent: str
    priority: int
    specificity: int
    phrases: tuple[str, ...]
    contextual_signals: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        self._validate_metadata()
        if type(self.phrases) is not tuple or not self.phrases:
            raise RuntimeError("invalid_rule: at least one literal phrase is required")
        for phrases in (self.phrases, self.contextual_signals):
            if type(phrases) is not tuple:
                raise RuntimeError("invalid_rule: literal alternatives must be a tuple")
            for phrase in phrases:
                try:
                    view = normalize_text(phrase)
                except (TypeError, ValueError) as error:
                    raise RuntimeError("invalid_rule: invalid literal phrase") from error
                if view.kind != "content" or view.matching_text != phrase:
                    raise RuntimeError("invalid_rule: literal phrases must be normalized content")
            if len(set(phrases)) != len(phrases):
                raise RuntimeError("invalid_rule: duplicate literal phrase")

    def _validate_metadata(self) -> None:
        if not is_rule_id(self.rule_id):
            raise RuntimeError("invalid_rule: invalid rule_id")
        if not is_rule_intent(self.intent):
            raise RuntimeError("invalid_rule: expected a rule-eligible V0.1 intent")
        if type(self.priority) is not int:
            raise RuntimeError("invalid_rule: priority must be an integer")
        if type(self.specificity) is not int or self.specificity not in (0, 1, 2):
            raise RuntimeError("invalid_rule: specificity must be 0, 1, or 2")


@dataclass(frozen=True)
class _Match:
    rule: Rule
    span: tuple[int, int]
    scope: _Scope
    pair_side: Literal["opening", "following"] | None = None


def _match_clause(clause: str, offset: int, rules: tuple[Rule, ...]) -> tuple[_Match, ...]:
    span = (offset, offset + len(clause))
    contextual = _contextual_evidence(clause)
    if contextual is None:
        return tuple(_Match(rule, span, "direct") for rule in rules if clause in rule.phrases)

    start, end = contextual.span
    phrase = clause[start:end]
    scoped = tuple(
        _Match(rule, (offset + start, offset + end), contextual.scope)
        for rule in rules if phrase in rule.phrases or phrase in rule.contextual_signals
    )
    if contextual.scope != "specific_request":
        return scoped

    # A rule may explicitly identify the whole request as out of scope.
    return scoped + tuple(
        _Match(rule, span, "direct") for rule in rules
        if rule.intent == "UNKNOWN" and clause in rule.phrases
    )


def _find_matches(matching_text: str, rules: tuple[Rule, ...]) -> tuple[_Match, ...]:
    """Match the canonical surface view and report spans in Matching Text coordinates."""
    view = canonicalize(matching_text)
    matches = _find_canonical_matches(view.canonical_text, rules)
    if not view.edits:
        return matches
    return tuple(replace(match, span=view.to_matching_span(match.span)) for match in matches)


def _find_canonical_matches(matching_text: str, rules: tuple[Rule, ...]) -> tuple[_Match, ...]:
    """Find whole-clause matches or matches in a pair of evidenced clauses."""
    whole = _match_clause(matching_text, 0, rules)
    if any(match.scope != "direct" for match in whole):
        return whole

    first, separator, second = matching_text.partition(" ")
    if separator:
        left = _match_clause(first, 0, rules)
        if left:
            right = _match_clause(second, len(first) + 1, rules)
            if right:
                return (
                    *whole,
                    *(replace(match, pair_side="opening") for match in left),
                    *(replace(match, pair_side="following") for match in right),
                )
    return whole


_EXPLICIT_ADDRESSEES = ("คุณ", "คุณ ")
_QUESTION_ADDRESSEES = ("", *_EXPLICIT_ADDRESSEES)
_NAME_QUESTION_CORE = "ชื่ออะไร"
_INDIRECT_NAME_QUESTIONS = tuple(
    f"{frame}คุณ{_NAME_QUESTION_CORE}{ending}"
    for frame, ending in (("ไม่ทราบว่า", "ครับ"), ("อยากรู้ว่า", ""))
)
_ACTION_CAPABILITY_CORES = tuple(
    f"ทำ{question}ได้{range_suffix}"
    for question, range_suffix in product(("อะไร", "ไร"), ("", "บ้าง"))
)
_HELP_CAPABILITY_CORES = ("ช่วยอะไรได้บ้าง",)


def _question_phrases(addressees: tuple[str, ...], cores: tuple[str, ...]) -> tuple[str, ...]:
    """Expand bounded question patterns for the existing full-clause literal matcher."""
    return tuple(
        f"{addressee}{core}{particle}{punctuation}"
        for addressee, core, particle, punctuation in product(
            addressees, cores, ("", "ครับ", "คะ"), ("", "?")
        )
    )


# Keep the approved literals and expand the bounded phrase groups.
# All phrases use the same clause boundaries and contextual guards.
_DEFAULT_RULES = (
    Rule("greeting.direct", "GREETING", 0, 1,
         ("สวัสดีครับ", "สวัสดีตอนเช้าค่ะ", "หวัดดี", "ทักทายครับ",
          *(f"ขอทักทายหน่อย{particle}" for particle in ("", "ครับ", "ค่ะ"))),
         ("สวัสดี", "ทักทาย")),
    Rule("identity.direct", "BOT_IDENTITY", 0, 1,
         ("คุณคือใคร", "คุณเป็นใครครับ",
          *_question_phrases(_QUESTION_ADDRESSEES, (_NAME_QUESTION_CORE,)),
          *_INDIRECT_NAME_QUESTIONS)),
    Rule("identity.bot-reference", "BOT_IDENTITY", 0, 2,
         ("นี่คือบอตอะไร", "คุณเป็นบอตใช่ไหม", "ขอทราบชื่อบอตหน่อยค่ะ")),
    Rule("capabilities.direct", "BOT_CAPABILITIES", 0, 1,
         ("ขอบเขตความสามารถของคุณคืออะไร", "คุณช่วยเรื่องอะไรได้บ้าง",
          "คุณทำอะไรไม่ได้บ้าง",
          *_question_phrases(_QUESTION_ADDRESSEES, _ACTION_CAPABILITY_CORES),
          *_question_phrases(_EXPLICIT_ADDRESSEES, _HELP_CAPABILITY_CORES))),
    Rule("capabilities.bot-reference", "BOT_CAPABILITIES", 0, 2,
         ("ระบบนี้รองรับการสนทนาเรื่องอะไร", "บอตนี้ทำอะไรได้บ้าง")),
    Rule("capabilities.short-question", "BOT_CAPABILITIES", 0, 1,
         _question_phrases(("",), _HELP_CAPABILITY_CORES)),
    Rule("thanks.direct", "THANKS", 0, 1,
         ("ขอบคุณครับ", "ขอบใจนะ", "ขอบคุณมากค่ะ", "ขอบคุณสำหรับความช่วยเหลือ", "ขอบคุณ")),
    Rule("farewell.direct", "FAREWELL", 0, 1,
         ("ลาก่อน", "แล้วพบกันใหม่ครับ", "ขอตัวก่อนนะ", "ไปก่อนนะคะ")),
    Rule("help.general", "HELP", 0, 1,
         ("ช่วยด้วยครับ", "ขอความช่วยเหลือหน่อยค่ะ", "ช่วยฉันหน่อย",
          "ช่วยแนะนำวิธีเริ่มต้นหน่อย", "ช่วยเริ่มให้หน่อย"), ("ช่วย",)),
    Rule("help.short-request", "HELP", 0, 1,
         tuple(f"ช่วยหน่อย{particle}" for particle in ("", "ครับ", "ค่ะ"))),
)
