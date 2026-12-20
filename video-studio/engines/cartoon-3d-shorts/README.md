# Claude Animated Shorts (Upgraded Edition: High-Chroma Lighting, S-Curve Contrast & Realistic 3D World Building)

The Claude skill for creating 55–70 s vertical animated story shorts: **2D characters in a colourful, realistic 3D world**, with constant-width screen-space black ink outlines (`ink.ts`), hand-painted procedural & architectural textures (`paint.ts`), realistic multi-tier 3D structural & urban world-building (`build.ts` / `world.ts`), Golden-Angle Vogel-disk bokeh lens blur (`lensblur.ts`), high-vibrance sun-kissed lighting (`lights.ts` / `shade.ts`), S-curve & 3-way split-toned colour grading (`grade.ts`), gliding cameras (`story.ts`), and synthesized SFX + score (`templates/audio/`).

## What's Inside

| Path | What it is |
| :--- | :--- |
| `SKILL.md` | The complete pipeline, upgraded lighting/contrast/saturation look values, and realistic 3D world-building rules |
| `templates/bridge/` | Full upgraded Three.js + Remotion / WebGL2 source (`Bridge.tsx`, `lights.ts`, `shade.ts`, `cardshade.ts`, `grade.ts`, `ink.ts`, `lensblur.ts`, `paint.ts`, `build.ts`, `world.ts`, `toon.ts`, `cast.ts`, `story.ts`) |
| `templates/audio/` | Synthesized sound pipeline: SFX generator, march/dramatic score, ducking and -14 LUFS loudness mix |
| `templates/scripts/` | Stills capture, side-by-side comparison sheets, sandbox merger, and frame-by-frame QA helpers |
| `references/STYLE_BIBLE.md` | Script, pacing, retention, and visual formula measured from reference shorts |
| `references/reports/` | Seven measured engineering reports (`lighting.md`, `grade.md`, `outlines.md`, `textures.md`, `depth.md`, `motion.md`, `characters.md`) + `CONTEXT.md` |
