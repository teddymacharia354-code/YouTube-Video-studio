# Style Bible & Upgraded Production Rules (2D Stickman Characters in a Realistic 3D Toon World)

## Format & Pacing
- **Resolution & Frame Rate**: Vertical `1080×1920` (9:16), true un-quantized `30.0 FPS` (zero stuck frames or quantized camera jumps).
- **Retention Pacing**: Visual pattern interrupt or camera angle shift every `1.5–2.5 seconds`; A-B-A-C shot alternation (Wide Establishing -> Medium Character Acting -> Macro Physical Insert -> Low-Angle Dynamic Reveal).
- **Camera Grammar**: Continuous slow axial push-ins (`0.15–0.35 %/frame`) during acting holds so the floor never slides laterally under planted feet; symmetric smootherstep glides (`18–40 frames`) on deliberate camera moves; 7-frame sign-flipping impact kicks on physical strikes.

## Upgraded 3D World & Post-Processing Look
- **2-Pass MRT WebGL2 / Three.js Pipeline**:
  1. **Pass 1 (Two-Tone Stylized Lighting + Metallic Specular + Golden Rim)**: Warm sunlight key (`[1.58, 1.50, 1.33]`), saturated cobalt/violet-blue shadows (`#444380` at sunset), `1.26x–1.34x` chroma boost, and horizon aerial perspective fog (`28 -> 280 m`).
  2. **Pass 2 (Screen-Space Ink Outlines + Bokeh Depth-of-Field + S-Curve Grade)**: Constant-screen-width `#030303` black ink lines (`3.4 px` near -> `1.8 px` far) on silhouettes, depth jumps, and convex surface creases, composited before a Golden-Angle Vogel-disk bokeh Depth-of-Field blur so distant buildings and trees blur together with their ink lines.
- **Realistic 3D World Building**:
  - Multi-tier structural latticework (double St. Andrew's X-bracing, K-trusses, gusset plates), real inclined switchback staircases inside piers (step treads, risers, stringers, handrails), inclined double-deck hydraulic elevator tracks, and open observation galleries (never solid walls blocking the skyline).

## Character Rig & Physical Explanation Scenes
- **2-Bone Straight Stickman Limbs (`toon.ts` + `rig.js`)**: Superellipse bean heads (`H/W = 0.94`) with radial crescent shading and variable-width `#241726` plum ink outlines; straight 2-bone IK arms and legs (`[shoulder, elbow, hand]` and `[hip, knee, foot]`); planted cycloid walk cycle; 3-phase linear girder painting cycle; shaped 4-frame blinks every `1.45 s`.
- **Full-Stage Physical Cutaway Demonstrations**: Every scientific beat is illustrated through a distinct, full-frame physical cutaway or mechanical analogy (parchment blueprint scroll, 3D microscopic scratch canyon with `fxSplash` rain crowns, 3D peeling-paint girder cutaway, macro steel chisel pry with `fxBurst` flying shards, `7,300 T` I-beam load test, and `600%` volumetric rust wedge snapping a steel rivet) — never repeated diagrams or floating sci-fi HUD boxes.
