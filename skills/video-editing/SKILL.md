# Video Editing (transcript-first)

Editing approach for turning raw footage (cut, trimmed, or untouched) into a
polished video, driven from text rather than from scrubbing pixels. Adapted
from browser-use/video-use's methodology; transcription backend is local
(faster-whisper) instead of a paid API.

## Why text-first

Frame-by-frame video review burns enormous context for little benefit. A
word-level transcript with timestamps lets an LLM reason about cuts, filler
words, and pacing the same way it reasons about a script. Visuals (filmstrip
+ waveform PNGs) are only pulled in on demand, at actual decision points
(a proposed cut boundary, an overlay window) — never as a blanket dump.

## Pipeline

1. **Inventory** — list source files in the project's `media/` directory:
   duration, resolution, fps, audio channels.
2. **Transcribe** — run word-level ASR (`studio/transcribe.py`, faster-whisper)
   per source. Cache the transcript next to the source (`<name>.words.json`).
   Diarize if multiple speakers.
3. **Pack** — collapse word-level timestamps into phrase-level lines, breaking
   on silence >= 0.5s or a speaker change. Write one line per phrase as
   `[start-end] text` to `edit/takes_packed.md`. This is the primary artifact
   you reason over — not the raw video.
4. **Propose a strategy** — read `takes_packed.md`, mark candidate cuts
   (filler words, false starts, dead air, redundant takes), and describe the
   plan in plain language: what's kept, what's cut, ordering, any overlays.
   **Stop and confirm with the user before executing.** Never silently
   re-edit a previous cut without saying so.
5. **Build the EDL** — convert the confirmed plan into a list of
   `(source, in, out)` segments (`studio/edl.py`). Snap every boundary to a
   word edge from the transcript; never cut mid-word.
6. **Render** — `studio/render.py` extracts each segment losslessly, applies
   a 30ms fade in/out at every cut boundary, concatenates, then re-encodes
   once at the end. Overlays/animations (from the motion-graphics skill) are
   composited next, PTS-shifted to their window's start. Subtitles are
   burned in **last**, after overlays, so they're never occluded.
7. **Self-evaluate** — re-extract short clips around each cut boundary and
   the midpoints of long segments; check for visual discontinuity, audio
   pops, subtitle occlusion, and overlay misalignment. Fix and re-render.
   Cap at 3 correction passes — if issues remain, report them to the user
   instead of looping.
8. **Hand off** — final output is `edit/final.mp4`. Session state (sources,
   transcript paths, confirmed strategy, EDL) lives in `edit/project.md` so
   work can resume across sessions. Never write working files into the
   project root — everything lives under `<videos_dir>/edit/`.

## Filler word and dead-air removal

- Default filler list: "um", "uh", "uhh", "like" (only as a verbal tic, not
  the word used meaningfully), false starts ("I think— actually, ").
- A filler word is a cut candidate only if it doesn't change the sentence's
  meaning when removed. Don't strip "like" when it's a comparison.
- Treat any silence gap >= 0.5s between takes as a candidate cut, but check
  it isn't an intentional dramatic pause before removing it.
- Pad every cut edge by 30-200ms beyond the transcript boundary to absorb
  ASR timestamp drift — cutting exactly on the reported boundary clips
  consonants.

## Hard production rules (non-negotiable)

- Snap every cut to a word boundary from the transcript. Never cut mid-word.
- Extract segments losslessly (stream copy) and concatenate; only do a single
  final re-encode pass. Don't re-encode per segment.
- Apply a 30ms audio fade in/out at every cut boundary, always.
- Composite overlays before subtitles; subtitles are the last layer.
- Overlays are PTS-shifted to align with their window's start in the *output*
  timeline, not the source timeline.
- Caption sync uses output-timeline offsets, computed after cuts are applied,
  not source-timeline offsets.
- Always confirm the editing strategy with the user before executing it.
- Self-evaluate at cut boundaries before presenting a render as done.

## Subtitles

- Default style: 2-3 word uppercase chunks, centered lower-third, one active
  chunk on screen at a time. Customize per the user's brief.
- Burn in after all other compositing is final.

## Directory layout this skill expects

```
media/              raw source footage (read-only once imported)
media/<name>.words.json   cached word-level transcript per source
edit/takes_packed.md      phrase-level transcript, the primary reasoning artifact
edit/project.md           session state: sources, strategy, EDL, history
edit/edl.json             confirmed cut list
edit/final.mp4             output
```

## Related skills

- `motion-graphics` — for overlays, lower-thirds, animated titles, keyframed
  graphics composited into the timeline built here.
