"""Edit decision list: the confirmed, ordered list of segments to keep.

Built from a user-confirmed strategy (never auto-generated and executed
without confirmation — see skills/video-editing/SKILL.md).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Segment:
    source: str
    in_: float
    out: float
    pad: float = 0.1  # seconds, absorbs ASR boundary drift


@dataclass
class EDL:
    segments: list[Segment]

    def to_json(self) -> str:
        return json.dumps({"segments": [asdict(s) for s in self.segments]}, indent=2)

    @classmethod
    def from_json(cls, data: str) -> "EDL":
        raw = json.loads(data)
        return cls(segments=[Segment(**s) for s in raw["segments"]])

    def save(self, path: Path) -> None:
        path.write_text(self.to_json())

    @classmethod
    def load(cls, path: Path) -> "EDL":
        return cls.from_json(path.read_text())
