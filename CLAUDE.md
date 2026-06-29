# SA — Video Editing Studio

This project turns raw footage (cut, trimmed, or untouched) into edited video
through a conversational pipeline: transcribe -> propose an edit -> confirm
-> cut -> add motion graphics -> caption -> self-check -> deliver.

Methodology is adapted from two open-source references:

- **browser-use/video-use** — transcript-first editing workflow (filler-word
  removal, EDL generation, ffmpeg cut/concat/fade rules). See
  `skills/video-editing/SKILL.md`.
- **heygen-com/hyperframes** — HTML + headless-Chrome + ffmpeg deterministic
  rendering for motion graphics/overlays. See `skills/motion-graphics/SKILL.md`.

Transcription here uses a local, open-source backend (faster-whisper) rather
than video-use's ElevenLabs Scribe API, so there's no external API key
dependency.

## How to work in this repo

1. Read `skills/video-editing/SKILL.md` before touching any edit — it has the
   non-negotiable production rules (word-boundary cuts, fade timing, overlay
   ordering, subtitle-last).
2. Read `skills/motion-graphics/SKILL.md` before building any overlay/graphic.
3. Always propose an editing strategy and get user confirmation before
   executing cuts — don't silently re-edit.
4. All per-project working files (transcripts, packed transcript, EDL,
   rendered output) live under `<videos_dir>/edit/`, never in the repo root.

## Layout

```
skills/video-editing/SKILL.md      editing methodology and hard rules
skills/motion-graphics/SKILL.md    motion graphics / overlay methodology
studio/                            Python editing pipeline (transcribe, EDL, render, CLI)
motion/                            Node motion-graphics renderer (Puppeteer + ffmpeg)
media/                             raw source footage (per-project, gitignored)
edit/                              per-project working state and output (gitignored)
```

## Dependencies

- `ffmpeg` on PATH (both pipelines shell out to it).
- Python 3.11+, `uv` for the `studio/` package (`uv sync`).
- Node 20+ for the `motion/` renderer (`npm install`); uses the
  Playwright-bundled Chromium already present in this environment.
