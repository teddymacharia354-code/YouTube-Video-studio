# Mox • Ground Floor

A bellhop on the night shift at the Eclipse Hotel asks for the ground floor. The lift takes her literally.

[Watch the 15-second master](master/video.mp4) · [Open the editable project](master/project.toon) · [See the acting sheet](qa/expressions.png) · [Shared studio workflow](../../docs/unified/performance.md)

## How the shot was made

I directed the shot list and drew the original illustration and backgrounds as editable vector data. The studio executes the acting tracks, joint solves, deformations, replacement drawings, overlap, effects, color, camera, voice cues, captions and mix. This benchmark uses assisted in-betweens and holds. It does not test unassisted prompt-to-film generation, full hand redraw on every frame or continuity across multiple episodes.

| Frames at 24 fps | Acting and timing | Evidence |
|---|---|---|
| 0–95 | Walk on alternating supports, absorb momentum, turn toward the audience and ask for the ground floor. Voice starts at 65. | [Entrance](master/walk.png) |
| 96–239 | Reassure the viewer at 101. Aim, touch at 172, play the click at 176, follow the button through 186 and release. Read the warning, recoil, compress and launch. | [Contact](master/press.png) · [Recoil](qa/f211.png) |
| 240–359 | Fall into lunar dust, recover, search the sky, face the audience and hold at 308–316. Deliver the excuse from 317. | [Look to camera](qa/f312.png) |

All three sets use mox.json. The crescent cap, asymmetrical bob, freckles, diamond earring and split teal coat anchor identity. The hand and face change drawings with the performance. Separate arm and leg contours still read as hinged in some poses. The turn uses a small number of drawn views, and the far arm has less variation than the leading one.

## What changed

The [previous Orchard entrance](qa/previous-walk.png) had nearly uniform horizontal travel and little vertical load. Shoes could be adjusted after the limb moved. Mox uses alternating fixed stage targets, a passing knee, pelvis compression, opposite arm swing and delayed hat and hair response. The old and new characters have different proportions, so this is a visual comparison across designs. The [first Mox cut](first/video.mp4) is the closer control for the [revised cut](master/video.mp4).

Shared motion interpolation now carries speed through passing poses and flattens at reversals or holds. The shared solver moves the chain with a live contact surface, including bound drawings. Neither rig names nor actions are built into the solver. Foot targets stayed within 0.01 design unit across five stance intervals. This measures ankle origin accuracy. The [walk sheet](master/walk.png) is the separate check of sole roll.

The press correction is small. At a normalized 768×432 grid the distance between the glove fill and red button fill, including dark outlines, went from 5–7 pixels to a steady 6. Neither cut showed wall between those fills on frames 172–186. In the revision the wall becomes visible on 187, a frame earlier. Initial suspicion of a visible gap during return was overstated. See [first](first/press.png), [final](master/press.png) and [measurements](qa/verification.json).

## Delivery checks

- 6,819,530 bytes, 1280×720, H.264 yuv420p, AAC, 360 decoded frames. Both streams are 15.000 s. No timestamp discontinuities. The longest low-change interval is the deliberate nine-frame hold.
- All three spoken takes correlate with the final mix within 0.34 ms of scheduled placement. This checks recording placement. The mouth cues use manually directed corrections to the original Rhubarb output. Glance and mouth timing are visual judgments.
- The first audio pass peaked at −0.4 dBTP. The shared limiter now remeasures and allows for AAC. Final integrated loudness is −15.7 LUFS against a −14 target, with a −2.0 dBTP peak. The [editorial report](qa/editorial/report.md) flags a brisk ending, an uncut walk and captions starting with the first dialogue. The final sting still ends quickly.
- [Mode sheet](qa/modes.png) shows the original animation, chart and hybrid clips in rows 1–3. Rows 4–5 show the [GSAP rerun](qa/modes/output/video.mp4) with a paused timeline and real character overlay.
- [Full-resolution contact sheets and all 360 frame thumbnails](qa/master/) cover the approved picture. Audio-only remastering reused the same shot cache. A second assembly using the shared small-host workflow matched the master SHA-256 in verification.json.

## Reproduction

Use a working copy to avoid overwriting the release. From the studio root with the sibling ToonForge environment, run the following commands sequentially. Existing recordings avoid paid inference. Only run jobs with adequate memory and disk headroom.

```bash
export PYTHONPATH="$PWD/../Codex-gen/src:$PWD/scripts"
export OPENBLAS_NUM_THREADS=1
python3 scripts/studio.py produce benchmarks/echo/story.json --out benchmarks/echo/master --compile
../Codex-gen/.venv/bin/python benchmarks/echo/qa/render.py
../Codex-gen/.venv/bin/python benchmarks/echo/qa/verify.py
```

The comparison verifier expects the first cut, Orchard clips and GSAP rerun present in this workspace. The source archive contains the editable episode and its source assets. It excludes studio dependencies and comparison videos.
