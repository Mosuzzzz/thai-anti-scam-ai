"""Bounded Thai surface normalization: a canonical view derived from Matching Text.

Matching Text (strip + NFC) stays the public evidence coordinate system. This module
derives a separate canonical view for rule matching, records every rewrite as an
explainable edit, and maps canonical spans back to Matching Text code points.

Rewrites come only from the authored tables below and apply only to a whole
whitespace-delimited segment, so a form inside a longer word or clause is never touched.
"""

from dataclasses import dataclass, field
import re
from typing import Literal


SurfaceCategory = Literal["particle", "elongation", "spacing", "abbreviation", "typo"]
Span = tuple[int, int]


@dataclass(frozen=True)
class SurfaceEdit:
    """One table-driven rewrite and the half-open Matching Text span it covers."""

    category: SurfaceCategory
    rule_id: str
    span: Span
    typed: str
    canonical: str


# Segment-final polite particles: informal form -> canonical form (TASK-021 approves คับ only).
_PARTICLES: dict[str, str] = {"คับ": "ครับ"}
# Heads after which a final คับ is part of a word, not a particle ("บังคับ").
_NON_PARTICLE_HEADS = ("บัง",)
# Whole-segment abbreviations, allowed only when followed by a canonical particle.
_ABBREVIATIONS: dict[str, str] = {"ทัก": "ทักทาย"}
_ABBREVIATION_PARTICLES = frozenset(_PARTICLES.values())
# Typo table: empty until a positive outcome is approved.
_TYPOS: dict[str, str] = {}

_RULE_IDS = {
    "particle": "norm.particle.khap",
    "elongation": "norm.elongation.final-particle",
    "abbreviation": "norm.abbreviation.thak",
}
_SEGMENTS = re.compile(r"\s+|\S+")


@dataclass(frozen=True)
class _Piece:
    span: Span
    text: str
    edited: bool


@dataclass(frozen=True)
class SurfaceView:
    """The canonical view, its edits, and a map back to Matching Text."""

    matching_text: str = field(repr=False)
    canonical_text: str = field(repr=False)
    edits: tuple[SurfaceEdit, ...]
    _starts: tuple[int, ...] = field(repr=False, compare=False)
    _ends: tuple[int, ...] = field(repr=False, compare=False)

    def to_matching_span(self, span: Span) -> Span:
        """Map a non-empty canonical span to the Matching Text span that produced it."""
        start, end = span
        if not 0 <= start < end <= len(self.canonical_text):
            raise RuntimeError("invalid_surface_span: expected a non-empty canonical span")
        return self._starts[start], self._ends[end - 1]


def _particle_split(segment: str) -> tuple[str, str, str] | None:
    """Return (head, typed particle, collapsed particle) for a segment-final particle."""
    for particle in _PARTICLES:
        stem, last = particle[:-1], particle[-1]
        found = re.fullmatch(f"(.*?)({re.escape(stem)}{re.escape(last)}+)", segment, re.DOTALL)
        if found and not found.group(1).endswith(_NON_PARTICLE_HEADS):
            return found.group(1), found.group(2), particle
    return None


def _segment_pieces(segment: str, offset: int) -> tuple[list[_Piece], list[SurfaceEdit]]:
    split = _particle_split(segment)
    if split is None:
        return [_Piece((offset, offset + len(segment)), segment, False)], []

    head, typed, particle = split
    head_span = (offset, offset + len(head))
    particle_span = (head_span[1], head_span[1] + len(typed))
    canonical_particle = _PARTICLES[particle]
    edits = []
    pieces = []
    if head in _ABBREVIATIONS and canonical_particle in _ABBREVIATION_PARTICLES:
        expanded = _ABBREVIATIONS[head]
        edits.append(SurfaceEdit("abbreviation", _RULE_IDS["abbreviation"], head_span, head, expanded))
        pieces.append(_Piece(head_span, expanded, True))
    elif head:
        pieces.append(_Piece(head_span, head, False))
    if typed != particle:
        edits.append(SurfaceEdit("elongation", _RULE_IDS["elongation"], particle_span, typed, particle))
    edits.append(SurfaceEdit("particle", _RULE_IDS["particle"], particle_span, particle, canonical_particle))
    pieces.append(_Piece(particle_span, canonical_particle, True))
    return pieces, edits


def canonicalize(matching_text: str) -> SurfaceView:
    """Derive the canonical view of an already normalized Matching Text."""
    if type(matching_text) is not str:
        raise RuntimeError("invalid_surface_input: expected built-in str")
    pieces: list[_Piece] = []
    edits: list[SurfaceEdit] = []
    for found in _SEGMENTS.finditer(matching_text):
        segment = found.group()
        if segment.isspace():
            pieces.append(_Piece(found.span(), segment, False))
            continue
        segment_pieces, segment_edits = _segment_pieces(segment, found.start())
        pieces.extend(segment_pieces)
        edits.extend(segment_edits)

    starts: list[int] = []
    ends: list[int] = []
    for piece in pieces:
        start, end = piece.span
        if piece.edited:
            starts.extend([start] * len(piece.text))
            ends.extend([end] * len(piece.text))
        else:
            starts.extend(range(start, end))
            ends.extend(range(start + 1, end + 1))
    canonical = "".join(piece.text for piece in pieces)
    return SurfaceView(matching_text, canonical, tuple(edits), tuple(starts), tuple(ends))
