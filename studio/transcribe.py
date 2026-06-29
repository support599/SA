"""Word-level transcription, cached per source file.

Uses faster-whisper locally (no external API key required). Output matches
the shape video-use builds from ElevenLabs Scribe: a flat list of words with
start/end timestamps and an optional speaker label.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Word:
    text: str
    start: float
    end: float
    speaker: str | None = None


def cache_path(source: Path) -> Path:
    return source.with_suffix(source.suffix + ".words.json")


def transcribe(source: Path, model_size: str = "small", force: bool = False) -> list[Word]:
    """Transcribe `source` to word-level timestamps, caching the result
    next to the source file as `<name>.words.json`."""
    cached = cache_path(source)
    if cached.exists() and not force:
        return load(cached)

    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, compute_type="int8")
    segments, _ = model.transcribe(str(source), word_timestamps=True)

    words: list[Word] = []
    for segment in segments:
        for w in segment.words or []:
            words.append(Word(text=w.word.strip(), start=w.start, end=w.end))

    save(words, cached)
    return words


def save(words: list[Word], path: Path) -> None:
    path.write_text(json.dumps([asdict(w) for w in words], indent=2))


def load(path: Path) -> list[Word]:
    data = json.loads(path.read_text())
    return [Word(**w) for w in data]
