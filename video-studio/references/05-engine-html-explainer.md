# Engine: html-explainer (HTML/CSS/GSAP scenes -> deterministic frames -> MP4)

Best for: teaching/explainer, data and diagrams, product/tech/finance, kinetic type, "just HTML explaining", covers/thumbnails.
Full original skill (Chinese, 56 KB): `engines/html-explainer/UPSTREAM_SKILL.md`; docs: `engines/html-explainer/references/*`
(workflow-guide, frame-contract, style-catalog, template-guide, motion-library, render-profiles, lessons, cover-guide).
Author: Moh, MIT. Zero Remotion dependency; ships GSAP offline.

## What it gives you
- 23 style templates in 8 categories (12 "rich" single-file CSS ones run near-unchanged; 11 "gsap" ones are style DNA to rewrite as CSS keyframes, never copy code).
- Motion library `assets/motion.js` (`window.HXM`, 40+ action words), `style_director.py` (per-scene style choice + secondary styles + opening variant + transitions).
- Audio-picture lock: frame duration = MP3 container duration; subtitle beats = WORD-level timestamps; scenes use `B('block text')` to anchor
  animation to the moment a word is spoken. Two clocks: audio duration for scene length, real speech end for the last caption.
- Deterministic render: `tl.pause(t,false)` + CSS animation seek -> screenshot -> ffmpeg. 1080p/2K/4K, 30/60 fps, shutter motion blur, resume, parallel workers.
- Hard burned-in captions + progress bar injected by the renderer; covers 16:9, 3:4 (+9:16) with geometry checks.
- QC: `check_beats_refs.py`, `lint_frames.py` (8 contract rules), `check_layout.mjs` (overlap/out-of-bounds/caption-band), `qc_check.py`, `frame_at.py`
  (turn "1:23 the dot is off" into a scene file + frames).

## Setup (once)
`cd engines/html-explainer/node && npm install` (playwright-core), Chrome/Edge/Chromium on the machine, Python deps (edge-tts==7.3.1 pinned,
numpy, pillow, imageio-ffmpeg). `bash engines/html-explainer/setup_env.sh [--install]` self-checks. `vs doctor` shows readiness.
Set `PY` to the absolute python path in sub-agent prompts.

## Command order (inside a project dir; order matters)
```
PY=python3; E=$SKILL_DIR/engines/html-explainer
$PY $E/scripts/new_project.py <dir> <slug> --topic "..." --width 1080 --height 1920   # vertical for shorts; default 1920x1080
$PY $E/scripts/make_theme.py --project . --seed "<accent hex>" --use                   # colours live ONLY in theme.css variables
$PY $E/scripts/tts_setup.py --project .      # voice plan: edge (free) or volcano; pick provider + voice
$PY $E/scripts/tts_build.py --project .      # audio/*.mp3 + manifest
$PY $E/scripts/timeline_build.py --project . # layout.json + narration-full.mp3
$PY $E/scripts/subs.py --project .           # subs.json + beats.js + srt/vtt
$PY $E/scripts/check_beats_refs.py --project .
$PY $E/scripts/style_director.py --project .
$PY $E/scripts/gate_check.py --project .  [--phase render]
$PY $E/scripts/lint_frames.py --project . ; node $E/scripts/check_layout.mjs .
node $E/scripts/render_video.mjs . --preview 30           # sample first, then:
node $E/scripts/render_video.mjs . --profile balanced --png-fast [--workers N --resume]
$PY $E/scripts/qc_check.py --project .  ;  node $E/scripts/cover_build.mjs . ; node $E/scripts/check_cover.mjs .
```
Scene authoring contract (8 rules): system fonts only; colours only from theme.css variables; GSAP only (`window.__tl`), no CSS transition entrances;
beats via `B()` (prefix match of the caption block text!); caption band (80-170 px) and progress band (0-12 px) stay empty; ONE focus per scene
(hero >= 170 px or headline >= 96 px with accent glow); local GSAP `../assets/gsap.min.js`; main animation ends before speech_end. Bright backgrounds need `<body class="paper">`.

## Autonomy adaptations (video-studio policy)
The upstream skill has six confirmation points and a gate that refuses to proceed until `consent.json` choices are made by the user.
Under video-studio the user normally delegates: write `consent.json` with the user's own words if they gave choices; if they said
"you decide", set `"_override": "user-said-you-decide"` (upstream honours this) or `decided_by: "user-delegated"` (patched in this copy),
fill `choice` for theme, style, form, voice, duration_sec, cover, render_channel, and log each choice + reason in CREATIVE.md.
Render channel default: `--png-fast` for pure CSS/graphic frames; `--jpeg --jpeg-quality 95` for photo-heavy frames or 4K finals.
Shutter blur: only on camera-move scenes (`--shutter-only <ids>`); full-film blur is ~6x slower.

## Language caveat (be honest with the user)
The engine was written Chinese-first (caption blocks `|`-separated, <=16 CJK chars per block, Chinese voices by default). English works
through edge-tts English voices, but split caption blocks by speech phrase (~4-7 words, no end punctuation), set `--lang`/voice accordingly,
and run `subs.py` + `check_beats_refs.py` before rendering. It has not been regression-tested for English by this skill - run `--preview 30`
and read `qc_sheet.jpg` first.

## Fixing "1:23 something is wrong"
`frame_at.py --project . --at 1:23` -> look at final-state frame first (final wrong = layout bug; mid-only wrong = timing) -> fix `frames/<id>.html`
-> `check_layout.mjs` + `lint_frames.py` -> `render_video.mjs . --only <id>` (safe only for the LAST scene; otherwise re-render the range).

## Handing a scene to hybrid compose
Render the project to `out/<slug>.mp4` (silent if the narration is mixed later: `--audio` omitted) and reference it as a segment in `timeline.json`.
Transparent overlays: render the scene on a transparent body with `capture_frames.py --alpha` (see `09-hybrid-composition.md`).
