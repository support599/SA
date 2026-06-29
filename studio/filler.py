"""Filler-word and dead-air cut candidate detection.

Flags candidates only — never cuts automatically. The editing strategy
(skills/video-editing/SKILL.md) requires user confirmation before any cut
is executed.
"""

from __future__ import annotations

from dataclasses import dataclass

from studio.transcribe import Word

DEFAULT_FILLERS = {"um", "uh", "uhh", "umm", "er", "erm"}


@dataclass
class CutCandidate:
    start: float
    end: float
    reason: str
    text: str


def find_filler_words(words: list[Word], fillers: set[str] = DEFAULT_FILLERS) -> list[CutCandidate]:
    return [
        CutCandidate(start=w.start, end=w.end, reason="filler_word", text=w.text)
        for w in words
        if w.text.lower().strip(".,!?") in fillers
    ]


def find_dead_air(words: list[Word], min_gap: float = 0.5) -> list[CutCandidate]:
    candidates = []
    for prev, nxt in zip(words, words[1:]):
        gap = nxt.start - prev.end
        if gap >= min_gap:
            candidates.append(
                CutCandidate(start=prev.end, end=nxt.start, reason="dead_air", text="")
            )
    return candidates
