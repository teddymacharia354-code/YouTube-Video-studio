# Custom artwork character proof of concept

This benchmark proves that original layered 2D artwork can be attached to the Studio's existing rigging, motion, acting, camera, dialogue and rendering pipeline. No new animation engine or production workflow is used.

## Deliverables in this folder

- `characters/pip.json`, `characters/bram.json` — two reusable custom character definitions (`video-studio/custom-character/1`), 23 and 24 parts.
- `art/pip/`, `art/bram/` — original transparent PNG part artwork generated for this proof. Each drawing is a real supplied image element; characters are not redrawn procedurally at render time.
- `assets/` — street background SVG and lantern SVG props.
- `takes/` — synthetic placeholder dialogue WAV files and reviewed-format mouth cue JSON.
- `test-story.json` — single-character motion proof (stand, walk, turn, look up, point, wave, jump, land, pick up, react, settle; 260 frames, 24 fps, 960×540).
- `scene-story.json` — scripted two-character scene with dialogue timing, three camera shots, expressions, movement, prop handover, background and continuity (164 + 96 + 126 = 386 frames, 24 fps, 960×540).
- `tools/make_assets.py`, `tools/make_stories.py` — reproducible artwork and story generators.
- `out/test/video.mp4`, `out/scene/video.mp4`, `captions.srt`, `review.json` — rendered proof videos and outputs.
- `out/previews/pip/`, `out/previews/bram/` — engine previews (`neutral.png`, `motion-sheet.png`, `motion.mp4`, `validation.json`).
- `qa/report.json` — automated benchmark checks and measurements.
- `qa/test-contact-sheet.png`, `qa/scene-contact-sheet.png` — rendered frame sheets from the proof projects.
- `qa/compare-procedural-vs-custom.png` — existing procedural Mox rig (left pair) versus custom-artwork Pip rig (right pair), both animated through `produce.build` and `motion.animate`.

## What was reused

- `scripts/studio.py produce` story-to-video workflow and `scripts/produce.py` shot compilation, audio mix, subtitles, project serialization and render.
- `scripts/production/motion.py` track sampling, easing, two-link IK, bindings, attached props, camera view transforms and ToonForge element evaluation.
- `scripts/production/assets.py` PNG/WebP/JPEG/SVG loading.
- `scripts/production/sound.py` dialogue timing, viseme mouth cues and mix.
- `scripts/production/quality.py` rendered-video inspection.
- Existing rig node format, variant `choices`, `rigid` aim extension and optional angle `limits`.
- Existing vector characters, HTML Explainer, HYBRID mode and pages were not replaced or removed. `benchmarks/echo/mox.json` still builds and renders; `tests/test_custom_characters.py` includes a vector-rig regression check.

## Files added or changed

Added:
- `scripts/production/characters.py` — validator, repair, compiler, cast/namespace resolver, attachment and dialogue helpers, preview.
- `scripts/character.py` — `validate`, `repair`, `compile`, `preview`, `info` CLI.
- `benchmarks/custom-character/**` — characters, artwork, assets, takes, stories, generators, proof outputs, QA and this README.
- `tests/test_custom_characters.py` — automated custom-character tests.
- `docs/unified/custom-characters.md` — architecture, format and authoring guide.

Modified:
- `scripts/produce.py` — accepts custom character/cast shots and artistic shot modes; merges cast rest and expression tracks; validates dialogue mouth nodes.
- `scripts/production/motion.py` — `rigid` aim handling for artwork limbs and optional angle `limits`.
- `scripts/studio.py` — forwards the `character` subcommand.
- `docs/unified/performance.md`, `SKILL.md` — link to the custom character guide.

## Reproduce

From the repository root with the normal production environment (ToonForge, FFmpeg, resvg, PyAV, Pillow):

```bash
python3 benchmarks/custom-character/tools/make_assets.py
python3 benchmarks/custom-character/tools/make_stories.py
python3 scripts/studio.py character validate benchmarks/custom-character/characters/pip.json
python3 scripts/studio.py character validate benchmarks/custom-character/characters/bram.json
python3 scripts/studio.py character preview benchmarks/custom-character/characters/pip.json --out benchmarks/custom-character/out/previews/pip
python3 scripts/studio.py produce benchmarks/custom-character/test-story.json --out benchmarks/custom-character/out/test
python3 scripts/studio.py produce benchmarks/custom-character/scene-story.json --out benchmarks/custom-character/out/scene
python3 -m pytest tests/test_custom_characters.py -q
python3 benchmarks/custom-character/qa/benchmark.py
```

`qa/benchmark.py` rebuilds the proof project if `out/*/project.toon` is absent, so the large compiled projects and caches are not committed.

## Proof scene description

- **Shot 1 (wide, 164 frames):** Pip walks in from the left with the lantern while Bram waits outside the workshop and waves. Dialogue timing drives mouth shapes for both characters. Expression tracks switch neutral/happy/blink.
- **Shot 2 (close-up, 96 frames):** Pip places the lantern on the crate, points up toward the street, reacts surprised, then smiles. Bram stays out of the close framing.
- **Shot 3 (two-shot, 126 frames):** Bram steps toward Pip, looks at the lantern, picks it up and holds it while speaking. The lantern changes from the table prop to a prop bound to `bram_wrist`; it stays in Bram's hand through the end of the shot.

## Test and benchmark results

Recorded at the last run in this workspace:

- `tests/test_custom_characters.py`: 10 passed.
- `qa/report.json`: all 9 checks passed.
  - `validate_pip`, `validate_bram`: 0 errors, 0 warnings; 23 / 24 parts.
  - `attachment_ik`: hand `grip` attachment sits on the solved IK wrist position (stage error < 0.01 px).
  - `rigid_aim`: aimed limb matrix scale stays 1.0 on both axes.
  - `layers_and_proportions`: torso order `torso_art, clothing, scarf, head`; head order `hair_back, head_art, eyes, brows, mouth, hair_front, cap`; height delta within tolerance.
  - `continuity`: same `source_hash` for both characters in all three shots; identical `pip_head_art` image bytes in rendered projects across cuts.
  - `held_prop`: gold lantern body remains below Bram's wrist in sampled rendered shot-3 frames (78, 100, 124); centroid drift 6.0 px across those samples.
  - `procedural_vs_custom`: legacy Mox vector rig renders `<path>` art and changes pixels; custom Pip rig renders `<image>` art and changes pixels.
  - `rendered_videos`: decoded and inspected both proof videos with the production quality tool (260 and 386 frames at 960×540).
- Visually inspected rendered frames from the actual MP4 files and the contact sheets: walking, pointing, waving, jump/land, pickup, two-character staging, close-up framing, mouth shapes, expressions, lantern placement/handover and continuity all render as intended.

## Important limitation of this workspace proof

The real sibling ToonForge runtime was not present in this cloud workspace (the public Codex-gen checkout contains only a README). The committed proof videos and QA renders were produced through the repository's real `produce.py` / `motion.py` / `sound.py` / `quality.py` pipeline using an API-compatible local ToonForge test runtime (editor, model, inbetween, render and export entry points) with imageio-ffmpeg. The rendered outputs were visually inspected, but they are not a substitute for a render on the official ToonForge checkout. Re-run the reproduce commands on a machine with the real `TOONFORGE_ROOT` and review the new video before release approval.

Other limitations:

- Dialogue WAVs in `takes/` are synthetic speech-like placeholder tones with valid mouth cues, not TTS recordings.
- Custom artwork limbs are rigid images rotated at joints. There is no mesh warping for custom PNGs; if you need squash/stretch or mesh deformation, use vector rig art or add enough variant drawings.
- `constraints.max_stretch` is validated and stored, but IK stretch still uses each chain's authored `stretch` value.
- The animation engine is 2D transform/IK based: there is no new perspective camera or 3D solver, and camera framing/continuity is authored in storyboards like existing productions.
- `character.py repair` fixes safe structural issues only; it does not draw missing body parts, fix bad artwork, or generate missing pivots automatically beyond reporting an estimate.
- The preview and validation work without a full render for quick checks; video export still requires the normal ToonForge environment.
