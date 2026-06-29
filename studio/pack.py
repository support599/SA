"""Collapse word-level timestamps into phrase-level lines.

Breaks on a silence gap >= `silence_gap` seconds or a speaker change. This is
the primary artifact an editing strategy is reasoned over — see
skills/video-editing/SKILL.md.
"""

from __future__ import annotations

from pathlib import Path

from studio.transcribe import Word


def pack(words: list[Word], silence_gap: float = 0.5) -> list[tuple[float, float, str]]:
    if not words:
        return []

    phrases: list[tuple[float, float, str]] = []
    start = words[0].start
    buf = [words[0].text]
    prev = words[0]

    for w in words[1:]:
        gap = w.start - prev.end
        speaker_change = w.speaker is not None and w.speaker != prev.speaker
        if gap >= silence_gap or speaker_change:
            phrases.append((start, prev.end, " ".join(buf)))
            start = w.start
            buf = []
        buf.append(w.text)
        prev = w

    phrases.append((start, prev.end, " ".join(buf)))
    return phrases


def write_packed(phrases: list[tuple[float, float, str]], out_path: Path, source_label: str) -> None:
    lines = [f"# {source_label}", ""]
    for start, end, text in phrases:
        lines.append(f"[{start:.2f}-{end:.2f}] {text}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    existing = out_path.read_text() + "\n" if out_path.exists() else ""
    out_path.write_text(existing + "\n".join(lines) + "\n")
