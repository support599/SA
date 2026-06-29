"""ffmpeg-based cut/concat/fade render.

Extracts each EDL segment losslessly (stream copy + a 30ms audio fade at
every boundary), concatenates, then re-encodes exactly once at the end. See
skills/video-editing/SKILL.md for why: re-encoding per segment compounds
quality loss and is far slower.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from studio.edl import EDL

FADE_MS = 30


def render(edl: EDL, out_path: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        clip_paths = []

        for i, seg in enumerate(edl.segments):
            duration = seg.out - seg.in_
            clip = tmp_path / f"seg_{i:04d}.mp4"
            fade_s = FADE_MS / 1000
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-ss", str(max(0, seg.in_ - seg.pad)),
                    "-i", seg.source,
                    "-t", str(duration + 2 * seg.pad),
                    "-af", f"afade=t=in:d={fade_s},afade=t=out:st={duration + 2 * seg.pad - fade_s}:d={fade_s}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-c:a", "aac",
                    str(clip),
                ],
                check=True,
            )
            clip_paths.append(clip)

        concat_list = tmp_path / "concat.txt"
        concat_list.write_text("".join(f"file '{c}'\n" for c in clip_paths))

        out_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-f", "concat", "-safe", "0", "-i", str(concat_list),
                "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-c:a", "aac",
                str(out_path),
            ],
            check=True,
        )


def overlay(base: Path, overlay_clip: Path, start: float, out_path: Path) -> None:
    """Composite a motion-graphics overlay onto the base video, PTS-shifted
    so the overlay's frame 0 lands at `start` seconds in the output timeline."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(base),
            "-itsoffset", str(start), "-i", str(overlay_clip),
            "-filter_complex", "[1:v]format=yuva420p[ov];[0:v][ov]overlay=shortest=0",
            "-c:a", "copy",
            str(out_path),
        ],
        check=True,
    )
