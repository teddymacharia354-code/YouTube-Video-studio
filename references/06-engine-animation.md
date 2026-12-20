# Engines: animation (stickman-rig, art-motion, cartoon-motion, cartoon-3d-shorts)

Choose by what moves: bodies in action -> stickman-rig; painterly/period/explainer grammar -> art-motion; one expressive character
(mascot, face, rig) -> cartoon-motion; stylised 3D world -> cartoon-3d-shorts.

## stickman-rig (`engines/stickman-rig`, original by Shashank Singh, MIT)
Code-drawn stickman: seekable HTML/Canvas (optionally Three.js), `window.seekToFrame(f)`, captured at true 30 fps.
Hard rules: straight 2-bone IK limbs (`solveIK`) - never curved noodle arms; planted-foot locomotion (zero foot skating); non-linear easing
(`easing.js`: smootherstep for camera glides, power2Out decelerations, 7-frame sign-flipping impact kicks); camera grammar (`camera.js`);
toon effects (`effects.js`); retention formula: hook 0-3 s action + paradox, visual change/reframe every 1.5-2.5 s (A-B-A-C shot alternation),
5 distinct non-repeating demonstrations, climax with crane pull-back. 1080x1920, 30 fps, vertical default.
References: `references/01..07,11-ship-gates.md`; library `library/js/*`; templates `templates/*`.
NOTE: the upstream capture/stitch/preflight scripts are stubs - use `scripts/capture_frames.py` (this skill) which is tested.
**Worked, tested example:** `engines/stickman-rig/examples/fight/` (30 s, 900 frames, health bars, comic bursts, KO) + its README
describing the exchange DSL (`ex(t, attacker, type, reaction)`), pose envelopes, footwork helpers and shot list. Copy it, change names/colours
(from `style/tokens.js`), re-time the `ex(...)` list, re-cut `SHOTS`, render, then `sfx_synth.py` from `window.EVENTS`.
Implementation lessons from that build:
 - keep joint math in LOCAL coordinates (x forward, y up), mirror by facing at the end; rotate only the upper body for flips/KO; feet are absolute targets.
 - blend poses over 3 frames at action boundaries; evaluate the previous action at its CUT time, not its end.
 - keep the gap constant: every attack auto-advances the attacker to the reach distance, victims get knock-back, footwork closes the rest.
 - contact is a timed event: attack c-fraction (~0.42) -> hit burst + camera kick + health drop + victim reaction all start the same frame.
 - heavy art on a tall canvas: put ground at ~60% height, headroom for jumps, HUD in the top 11% (safe zone).

## art-motion (`engines/art-motion`, Hostlife22, MIT)
Original skill: `UPSTREAM_SKILL.md`; guides `references/01..12`; **35 style recipes** (`references/style-recipes/INDEX.md`: cave, egypt, greek, roman, gothic,
renaissance, impressionism, post-impressionism, ... ghibli, vaporwave, kirby, monet, seurat, rubberhose, shadow puppet, shinkai, picasso blue), **9 explainer
grammars** (`references/animation-grammars/`: y1 Kurzgesagt, y2 Vox collage, y3 whiteboard, y4 storytime, y5 kinetic type, y6 presenter explainer, t1 3b1b,
t2 keynote UI, t3 finance chart) with parameterised clips (`scripts/engine/clips/*.js`, JSON spec -> exact-duration video).
Workflows: breakdown a reference -> mechanics -> recreate; make an artist-style film; animate narration (shot list -> world canvas + camera -> visual track);
characters via AI-generated frames + code compositing (`10-characters.md`); long-scroll walk through worlds (`11`).
Five-layer mechanism: fixed scene structure x a living painting per scene (main action + motif loops) x transitions in the next style's language x accelerating beat grid x a continuous narrative anchor + ending joke.
Requirements: every scene moves (measure frame differences), seed every random (pixel-identical re-renders), explore 3 directions of the key frame, independent viewing review before delivery.
Run (system Python with playwright works; `uv run --with playwright python ...` equivalent):
```
E=$SKILL_DIR/engines/art-motion/scripts/engine
python3 $E/render.py --film gallery --solo 25_ghibli --stills 0.5,1.5 --out renders/ghibli     # verified in this build
python3 $E/render.py --out film.mp4 --audio music.wav [--fps 30]                              # full film from eras.js
python3 $E/render.py --spec clip.json --out clip.mp4 [--alpha]                                # grammar clip; --alpha -> ProRes 4444 overlay
python3 $E/compare.py --a reference.mp4 --b film.mp4 --times 1.5,2.0 --out comparison.jpg
```
New film: copy `engine/` to `<project>/animation-project/`, edit `eras.js`, write `scenes/<id>.js`. Playwright Chromium must be installed once.
This copy omits CJK fonts, demos and reference films (size); fetch from upstream if a scene needs them. Add `--fps 30` for shorts (default 60).

## cartoon-motion (`engines/cartoon-motion`, Griff2325, MIT)
Character design -> poses/expressions -> separable parts -> rig -> tested runtime motion. Name what you actually delivered (pose sheet vs layered art vs rig vs
integrated animation). Simplest useful motion first (pose swaps before rigs). Judge poses at display size; consistent canvas/anchor/baseline.
Code-drawn path: `references/code-drawn-svg.md` (design exploration, construction rules, finish recipe avoiding clip-art look, data-driven rig, frame-exact timeline,
contact-sheet review, synthesized sound). Blender path: `references/blender.md`. Runtimes: `references/rig-and-runtime.md`. Do not claim tool calls or files you did not create;
ask only for choices that change the output; bounded iteration budget with a named defect per pass.

## cartoon-3d-shorts (`engines/cartoon-3d-shorts`)
55-70 s vertical story shorts: flat bean-head cards with plum ink outlines in a realistic 3D world (three.js/WebGL2 in Remotion), constant-width ink lines,
high-chroma lighting, S-curve grade, depth-of-field, continuous gliding cameras, 5-beat physical cutaway demonstrations. Heavy: needs Node + Remotion + WebGL.
Use only when the brief calls for 3D; otherwise stay 2D.

## Common animation finish
Segment out: `capture_frames.py` (or the engine's renderer) -> `out/seg/<id>.mp4`; SFX via `sfx_synth.py`; hybrid/captions/music via `compose.py`; then phase 6 review.
