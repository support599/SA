# Motion Graphics (HTML -> deterministic MP4)

Approach for building overlays, lower-thirds, animated titles, charts, and
keyframed graphics, adapted from heygen-com/hyperframes. Compositions are
plain HTML/CSS (+ optional GSAP/WAAPI/CSS animation), captured frame-by-frame
with headless Chrome, and muxed to video with ffmpeg. No React, no build step.

## Why HTML instead of a timeline tool

An LLM already writes HTML and CSS fluently. Expressing a composition as
markup with timing data attributes means the same model that plans the edit
can also write the graphic — no proprietary project format, and the result
previews directly in a browser before it's ever rendered to video.

## Determinism

The same composition HTML always renders to the same output. Frame capture
is driven by advancing a virtual clock inside the page (not wall-clock time),
so renders are reproducible and diffable — treat compositions like code, and
prefer fixing the previous render over hand-patching the output video.

## Composition format

A composition is a single `.html` file. Timing lives in data attributes on
the elements being animated:

```html
<div class="title" data-enter="0.0" data-exit="3.0" data-ease="out-cubic">
  Hello
</div>
```

- `data-enter` / `data-exit` — seconds, relative to the *composition's own*
  timeline (0 = first frame of this overlay), not the final video timeline.
- `data-duration` on the root element sets the composition length; render
  stops there.
- Animation can be driven by GSAP, CSS `@keyframes`/transitions, WAAPI, Lottie,
  or Three.js — pick whatever fits the effect; all of them are scrubbed by the
  same virtual-clock frame capture, so keep animations driven by elapsed time,
  not `requestAnimationFrame` deltas that assume real wall-clock playback.

## Pipeline

1. **Author** the composition as `.html` in `motion/compositions/<name>.html`.
   Preview live in a normal browser tab first — no render needed to iterate
   on layout/animation.
2. **Render** with `motion/render.js`: launches headless Chrome (Puppeteer),
   steps the virtual clock frame-by-frame at the target fps, screenshots each
   frame (transparent PNG if the overlay needs alpha), then calls ffmpeg to
   encode frames (+ optional audio) into an MP4 or MOV with alpha (ProRes 4444
   or VP9) depending on whether it composites over existing footage.
3. **Composite** the rendered overlay into the main edit timeline (see the
   `video-editing` skill) via ffmpeg `overlay`, PTS-shifted so the overlay's
   frame 0 lands on its intended window start in the output timeline.

## Conventions

- One composition per overlay/graphic, even small ones (a lower-third is its
  own file) — keeps renders independently cacheable and diffable.
- Keep compositions self-contained: inline or `motion/lib/` only, no network
  fetches at render time (renders must be reproducible offline).
- Name compositions for what they show, not where they're used:
  `lower-third-name-card.html`, not `intro-overlay-1.html`.
- Default easing: `out-cubic` for entrances, `in-cubic` for exits, unless the
  brief calls for something snappier (e.g. `out-back` for a playful brand).
- Default overlay duration for a title/name card: 3-4s on screen, 0.3-0.5s
  enter/exit transition, unless the cut length dictates otherwise.

## Directory layout this skill expects

```
motion/compositions/<name>.html   one file per overlay/graphic
motion/lib/                       shared CSS/JS helpers, no external fetches
motion/render.js                  Puppeteer + ffmpeg frame-capture renderer
motion/out/<name>.mov              rendered overlay (alpha channel preserved)
```

## Related skills

- `video-editing` — owns the cut timeline that these overlays composite into,
  and the rule that overlays render before subtitles are burned in.
