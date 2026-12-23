# Directing an illustrated performance

Visual Studio routes 2D, HTML and hybrid shots through `scripts/studio.py produce`. The agent reads the script, designs the art and supplies a directed storyboard. The CLI does not infer the acting or character design from free text. Keep the script, art, per-shot intent, timing decisions and review evidence together. Use the [Mox production](../../benchmarks/echo/README.md) as a worked example of the file format. Its characters and timing stay in that production.

## Run a directed project

From the YouTube-Video-studio root, the default runtime is the sibling Codex-gen checkout with its Python virtual environment. Set TOONFORGE_ROOT to override that directory. This installation uses the existing native ToonForge renderer, resvg, FFmpeg, PyAV and Pillow. HTML shots also need Node, Playwright Core and a headless Chromium installation.

```bash
python3 scripts/studio.py route "A courier presents a diagram" --json
python3 scripts/studio.py produce benchmarks/echo/story.json --out out/rehearsal --plan
python3 scripts/studio.py produce benchmarks/echo/story.json --out out/rehearsal --shot lift --frame 80
python3 scripts/studio.py produce benchmarks/echo/story.json --out out/episode --resume
python3 scripts/studio.py produce out/episode/project.toon --out out/inspection --frame 176
python3 scripts/studio.py produce benchmarks/echo/qa/modes/story.json --out out/graphics --resume
```

Render to fresh directories. For a small host, check memory and disk before starting and run one job at a time. The local pass uses the project canvas size, rounding odd dimensions up for encoding. The episode's QA renderer uses a separate 720p output size. On hosts below 2 GiB, local multi-shot `--resume` primes the native shot cache one scene at a time before final assembly. Validation, project JSON and assembly still need memory for the project. It does not make arbitrarily long scripts safe on 1 GiB.

## Author and correct

- In story.json, set width, height, fps and ordered shots. Frames start at zero. Paths resolve relative to the storyboard. Each shot needs id, frames, and actual sources. For animation, supply set, rig, art or cels. For HTML, supply html. Combine both to put the rendered plate between scenery and acting. Use a paused GSAP timeline exposed as window.__tl or an explicit deterministic seek function.
- Build original drawings with nested rig nodes and editable art. Use choices for replacement drawings and keep the same model across shots. A rig is optional. The cels map takes a local frame string and a list of drawings held until the next entry. An empty list ends a hold. Use dialogue files and timed mouth cues, shot events and music together. One mix supplies the final clock.
- Author tracks as [local frame, value, outgoing easing]. Use flow on adjacent moving segments to carry velocity through passing poses. Its monotone tangents stop at holds and reversals. Use smooth for complete ease-in/ease-out, hold for deliberate stops, or linear, in and out as needed. Use a passing key for a curved flow path. Use separate timing for gaze, leading body mass and trailing details.
- For a planted goal in stage coordinates, give the two-link chain its space list of parent ids and pivots in outer-to-inner order. Use a constant target through the stance. Drive the illustrated joints from the solved elbow and wrist channels. Check the heel and toe visually because a planted ankle can still roll.
- To follow a moving contact, name the effector drawing in id, its wrist channel in chain, its local point, the surface id and the surface-local at point. Start and end are inclusive. Omit surface for a stage target. The effector parent must share the chain space. The solver updates both links and bound artwork on correction. An unreachable target raises an error. Adjust the root, reach or staging. This is a two-link solver, not a general simultaneous collision solver.
- Save with --compile to obtain project.toon and captions.srt. Pass that project with --patch edits.json --isolate and a fresh --out directory to confine a native drawing change to one frame. Render its neighbors too. Bake repeatable creative changes into the storyboard or art source before recompiling.
- Inspect the decoded files. Review contact, silhouettes and gaze before and after the intended beat. Compare voice waveforms with the mix, then inspect mouth closures visually. Measure integrated loudness and true peak after AAC. An automated pass alone cannot judge acting.

## Custom artwork characters

To animate original layered 2D drawings with the same rig, motion, acting and shot pipeline, see [Custom artwork characters](custom-characters.md). The adapter compiles a persistent `video-studio/custom-character/1` definition into ordinary rig nodes whose artwork is PNG/SVG image elements; it does not replace the vector character path, HTML Explainer or HYBRID mode. A worked proof and rendered scene live in [benchmarks/custom-character](../../benchmarks/custom-character/README.md).

Shared implementation lives in scripts/production. The motion solver contains no episode artwork. The tests use another drawing rig with a moving table, plus a pixel test of a pen on paper after project serialization. They also verify independent cel editing, reusable shot caches, mesh deformation, modes, audio and video decoding.
