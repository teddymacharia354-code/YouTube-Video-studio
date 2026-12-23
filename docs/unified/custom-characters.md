# Custom artwork characters

Custom artwork characters let you supply original layered 2D drawings and animate them with the existing Video Studio rig, motion, acting, camera, dialogue, rendering and continuity pipeline. The adapter only changes the character's visual representation. It does not add a second animation engine or a separate production workflow.

See the working example and rendered proof in [benchmarks/custom-character](../../benchmarks/custom-character/README.md).

## Existing architecture that is reused

- `scripts/studio.py produce` reads a directed `story.json`, resolves each shot, compiles it to `project.toon` and renders it through ToonForge.
- `scripts/production/motion.py` samples authored tracks, solves the two-link IK chains and evaluates rig nodes into ToonForge elements. `scripts/production/assets.py` already loads PNG, WebP, JPEG and SVG as image elements.
- A rig is a tree of nodes with `pivot`, `origin`, `angle`, optional `aim`/`length`, `choices`, `children`, plus `chains`, `bindings`, `drawings`, mounted props and cels. Existing vector characters such as `benchmarks/echo/mox.json` use path/ellipse art in those nodes. The same node transforms, chains and tracks drive both vector and custom artwork rigs.
- `scripts/production/sound.py` handles dialogue, viseme mouth cues and the final mix. `scripts/production/quality.py` inspects the rendered video.

The one small renderer addition is `rigid: true` on a node: an aimed limb rotates to its target without stretching its artwork. Without it, a custom PNG would stretch when an IK arm or leg changes length. Rotation limits in `constraints.rotation_limits` compile to an optional `limits` clamp on existing nodes. Vector rigs do not set either field and behave as before.

## Adapter flow

```text
character JSON + PNG/SVG artwork
        -> validate / repair (scripts/character.py, characters.py)
        -> compile_character(): artwork loaded as image elements on existing skeleton nodes
        -> resolve_shot_rig(): builds single rigs or namespaced cast rigs, merges shot props
        -> produce.build(): adds rest, cast and expression tracks, validates dialogue mouth variants
        -> motion.animate(): existing posing, IK, tracks and timing
        -> ToonForge project.toon -> rendered video
```

No character id (including Mox) is hardcoded in the adapter. Two different characters (`pip` and `bram`) use the same code with different artwork, proportions, skeletons and expressions.

## Character format (`video-studio/custom-character/1`)

A character is one JSON file. Artwork paths are relative to that JSON file unless absolute.

| Field | Purpose |
| --- | --- |
| `format` | Must be `video-studio/custom-character/1`. |
| `id`, `name`, `version`, `description` | Persistent identity for the asset library and reports. |
| `canvas` | Optional reference canvas `[width, height]`. |
| `parts` | Map of part id to artwork part. See below. |
| `rig` | Optional inline skeleton, or a string path to an existing rig JSON. It uses the existing rig format (`nodes`, `chains`, `bindings`, `drawings`). If it is inline, part `at`, `pivot`, `scale` and `length` update matching nodes. |
| `expressions` | Map of expression name to `{part_id: variant_name}`. Each expression compiles into hold-track keys on the existing variant nodes (for example `mouth.choice`, `eyes.choice`, `brows.choice`). |
| `required_expressions` | Expressions validation must find. Default `["neutral"]`. |
| `visemes` | Optional list of mouth variants required for dialogue. Defaults are the Studio viseme set; set `dialogue: false` for a character that never speaks. |
| `attachments` | Named stage-space attachment helpers: `{name: {node, point}}` where `point` is in that node's artwork pixel space. |
| `clothing`, `accessories` | Named documentation/continuity groups referencing part ids (for example `{"coat": "torso+clothing"}`). They do not create render layers; layers are still controlled by each part's `layer`. |
| `constraints` | `rotation_limits: {node_id: [min_deg, max_deg]}` and `max_stretch` (validated; chain stretch remains authored in `rig.chains`). |
| `proportions` | `height`, `head_ratio`, `shoulder_width`, `leg_length`. Declared `height` is checked against computed rest artwork height (20% tolerance) and can be auto-repaired. |
| `identity` | Palette, silhouette features and visual continuity metadata. Stored in the compiled character metadata and identity hash. |
| `reuse` | `share_across_episodes` and `scope` metadata; a project can reference the same character file from any episode story. |
| `required_roles` | Optional override of required core roles. |
| `layer_order` | Flat paint order, generated and maintained by validation/repair. |
| `source_hash` / `source_path` | Added at compile time from file bytes and resolved path; stable across shots for the same definition. |

### Part fields

```json
{
  "head": {
    "role": "head",
    "art": "../art/pip/head.png",
    "pivot": [56, 98],
    "at": [0, -92],
    "layer": 30,
    "attachments": {"top": [56, 2], "chin": [56, 102]}
  },
  "eyes": {
    "role": "eyes",
    "art": "../art/pip/eyes_open.png",
    "variants": {"open": "...", "blink": "...", "happy": "...", "wide": "..."},
    "default": "open",
    "pivot": [29, 14],
    "at": [0, -150],
    "layer": 31
  }
}
```

- `role`: semantic body part. Core roles are head, torso, upper/lower arms, hands, upper/lower legs and feet, for near and far sides. Optional roles include hair, clothing, eyes, brows, mouth, accessory, held items and mouth. Missing roles are reported with a concrete suggestion.
- `art` or `variants`: transparent PNG, WebP, JPEG or SVG. `variants` plus `default` gives expression/pose replacement drawings on the same node (for example hand relax/point/open, eye open/blink/happy/wide, mouth visemes).
- `pivot`: pixel coordinate in the artwork that sits on the joint or attachment anchor. Each pivot must lie inside the image bounds.
- `at`: rest position in parent skeleton space. `parent` selects another part as parent; otherwise the skeleton hierarchy controls it.
- `layer`: numeric paint order within siblings. Nodes that have children get an `_art` wrapper leaf so the parent's own drawing paints at the right time (for example `torso_art` paints before `clothing`, `scarf` and `head`).
- `scale`: optional positive number or `[sx, sy]`.
- `attachments`: named pixel points on that part, exposed as `part.attachment` metadata and available to prop bindings (`hand_near.grip`).
- `length`: optional aim length for aimed limb nodes.
- `rig`: optional node id to map this part onto a specific skeleton node.

## Prepare and validate artwork

1. Export each body part as a separate transparent PNG (or SVG) on one common character scale. Keep line weight and style consistent across parts.
2. Create `characters/<id>.json` with the format above. Start from a copy of `benchmarks/custom-character/characters/pip.json` or write a minimal skeleton; fields `id`, `name`, `parts` with roles, artwork, pivots, layers, expressions and proportions are the minimum useful definition.
3. Use a pixel editor or an art script to read each image size. Pivots must use the image's pixel coordinates with origin at the top-left; draw limbs vertically so the pivot is on the joint line, then place `at` in the rest pose.
4. Run validation and preview:

```bash
python3 scripts/studio.py character validate path/to/character.json
python3 scripts/studio.py character validate path/to/character.json --fix
python3 scripts/studio.py character repair path/to/character.json --out fixed.json
python3 scripts/studio.py character info path/to/character.json
python3 scripts/studio.py character preview path/to/character.json --out out/character-preview --frames 48
python3 scripts/studio.py character compile path/to/character.json --out out/rig.json --namespace hero
```

Validation reports missing body parts, invalid or missing pivots, missing artwork, unsupported image formats, duplicate or missing layers, missing rig mappings, incompatible proportions, broken attachments, missing required expressions, unknown or missing expression variants, missing viseme variants and invalid constraints. Each error carries a path, message and a suggested fix where one is available. `repair` safely fixes missing/duplicate layers, stale `layer_order`, generated `layer_order`, missing `proportions.height` and some attachment/variant issues; it never changes artwork or invents missing body parts.

The preview runs the existing engine: `neutral.png` (rest pose), `motion-sheet.png` (stand, walk, wave, point, jump, turn and expression beat), neutral and motion renders, optional `motion.mp4`, and `validation.json`.

## Import into a storyboard

Characters resolve relative to the story JSON, like sets and rigs.

```json
{
  "characters": {
    "pip": "characters/pip.json",
    "bram": "characters/bram.json"
  },
  "shots": [
    {
      "id": "wide",
      "frames": 164,
      "set": "assets/street.svg",
      "cast": [
        {"character": "pip", "namespace": "pip", "xy": [140, 356]},
        {"character": "bram", "namespace": "bram", "xy": [700, 388]}
      ],
      "expressions": [
        {"frame": 0, "character": "pip", "expression": "neutral"},
        {"frame": 30, "character": "pip", "expression": "happy"}
      ],
      "dialogue": [
        {"frame": 62, "character": "pip", "mouth": "pip_mouth", "file": "takes/line0.wav", "text": "..."}
      ],
      "actions": [
        {"tracks": {"pip.xy": [[0, [140, 356]]], "pip_foot": [[0, [134, 356]]]}}
      ]
    }
  ]
}
```

Backwards-compatible forms are also accepted:

- `"character": "characters/pip.json"` on a shot (single custom character without cast).
- `"rig": "characters/pip.json"` on a shot, detected by `format`.
- `"cast": ["pip", {"character": "bram", "namespace": "rival"}]` with story-level `characters`.
- A story with no custom character keeps its existing vector rig / HTML / hybrid behavior unchanged.

Namespacing prefixes every compiled node, chain target, mouth node and track (`pip_head`, `pip_foot`, `pip_wrist`, `pip_mouth`). Use `pip.xy`, `pip.scale`, `pip.angle`, `pip_foot`, `pip_farFoot`, `pip_reach` and part tracks in shot actions. Idle/rest IK targets are generated automatically, so only the motion you want needs authoring. Expressions are ordinary hold tracks and can be overridden by later action keys.

To attach a prop to a moving hand, add a node to the shot's `rig` with `attach_to` and a binding to the namespaced wrist track (see `scene-story.json`):

```json
"rig": {
  "nodes": [{"id": "lantern_bram", "attach_to": "bram", "art": "assets/lantern_held.svg"}],
  "bindings": {"lantern_bram": {"from": "bram_wrist", "rest": [0, 0]}}
}
```

Props without `attach_to` still merge into the same rig as before. `produce.build` validates that every dialogue mouth node exists and has the requested viseme variants before rendering.

## Compile and render

The existing command is unchanged:

```bash
python3 scripts/studio.py produce story.json --out out/episode --compile
python3 scripts/studio.py produce story.json --out out/episode
```

`--compile` writes `project.toon` and `captions.srt`; without `--resume` it also renders `video.mp4` and writes `review.json`. Real production rendering needs the normal ToonForge runtime (`TOONFORGE_ROOT` or the sibling Codex-gen checkout), FFmpeg, resvg, PyAV and Pillow, as documented for vector productions.

## Continuity and overrides

The compiled character stores `source_hash`, `source_path`, `layer_order`, `attachments`, `part_attachments`, `expressions`, `expression_tracks` and `constraints` in its metadata. The same file always produces the same artwork bytes and paint order in every shot and episode. Per-shot differences are limited to explicit expression events, variant tracks and shot actions. Because the format is plain data, characters can be shared between projects by path or copied into a project's own `characters/` folder; `reuse` records the intended scope.

## Tests

```bash
python3 -m pytest tests/test_custom_characters.py -q
python3 benchmarks/custom-character/qa/benchmark.py
```

`tests/test_custom_characters.py` covers validation and repair, artwork-to-rig compilation, namespacing and cast resolution, rigid aim and limit clamping, a serialized project pixel/layer/identity test and a small custom render. `qa/benchmark.py` writes `qa/report.json` and rendered contact sheets comparing custom-artwork and procedural rigs.
