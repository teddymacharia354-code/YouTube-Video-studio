# Troubleshooting and honest limits

| symptom | cause / fix |
|---|---|
| `capture_frames.py` finds no seek function | page must define `window.seekToFrame(f)`, `renderFrame(t)` or `seekTo(t)`; check `--query capture=1` shows no UI chrome |
| blank/black frames | wait for fonts (`document.fonts.ready` is awaited); canvas must be selected with `--selector '#c'`; transparent pages need `--alpha` + `omit_background` |
| tool call limited to ~300 s | capture in chunks (`--start/--end`), then `--encode-only`; one render at a time (parallel renders thrash) |
| captions invisible after compose | libass style sizes are in a 288 px script space; compose.py converts; custom `force_style` must too |
| audio too quiet / peaks at 0 dBFS | route all audio through `compose.py` (two-pass loudnorm to -14 LUFS, limiter at -1.5 dBTP) |
| html-explainer: "playwright-core missing" | `cd engines/html-explainer/node && npm install` |
| html-explainer won't accept English captions well | see language caveat in `05-...`; split by phrase; preview first |
| art-motion scene error / missing glyph | CJK fonts were trimmed from this copy; add from upstream or avoid CJK text |
| Remotion render slow/hangs | one Studio/render at a time; draft with `--scale=0.5 --crf=28`; re-render only changed ranges (`--frames=a-b`) |
| review says FAIL "no movement in first second" | fix the first frames (start mid-action), not the detector |
| agent lacks a tool (no web, no keys, no browser) | do the phase with what exists, state the gap in `CREATIVE.md` and `handoff.md`; never fabricate sources or claim unmade files |

## Limits of this skill (what was and was not verified when it was built)
Verified end to end: scaffold, router, gates, frame capture, alpha overlay, compose (cut/crossfade/overlay/ducking/loudness/captions), automated QA, deliver,
art-motion still rendering, the stickman fight example. NOT executed in the build sandbox (no network): html-explainer rendering (needs `npm install`), Remotion projects,
vidIQ/YouTube/ElevenLabs/Deepgram integrations, CapCut bridge. Their upstream instructions are preserved intact in `engines/*`. Four requested repos were not supplied when this was assembled
(youtube-skill, sprite-stage, 2d-character-sketch, animeStudio); their roles are covered by `ai-video-marketing/yt-*`, `art-motion`, `cartoon-motion`, and the stickman rig. Drop them into `engines/` and add a line to `15-sources-and-attribution.md` to extend.
