# Hybrid: animation + HTML explainer (or footage) in one film

Principle: **segment-and-stitch on one clock.** Each scene is rendered by the engine that does it best, to an identical intermediate
(same resolution, fps, pixel format), then `scripts/compose.py` joins them. Do NOT try to run two engines inside one page.
Tested in this build: capture of a canvas page, alpha overlay (ProRes 4444) over a scene, crossfade/hard cuts, ducked music, two-pass loudness master, burned captions.

## When to split which scene
| scene needs | engine |
|---|---|
| numbers, charts, diagrams, definitions, kinetic type, lists | html-explainer (or a small HTML canvas page from this skill) |
| a character acting / fighting / reacting, story beats, gags | stickman-rig / cartoon-motion / art-motion |
| real people / screen recordings | footage |
| brand-locked product moments | Remotion (video-director) |
Alternate on meaning, not randomly: character poses the question -> explainer scene proves it -> character reacts (the "A-B-A" rhythm keeps both engines alive).

## Recipe
1. `vs style ...` first. Every engine reads the same tokens (palette, line weight, fonts, easing). html-explainer: `make_theme.py --seed <accent>`; canvas: `style/tokens.js`.
2. ONE narration clock: write the script with `ENGINE:` per beat; generate VO once (`10-voice-sound-images.md`); get word timings; derive each segment's start/end from the beat
   that contains it (`timeline.json` segment durations = beat durations). html-explainer produces its own narration/timeline for its scenes - for hybrid, render its scenes
   SILENT (omit `--audio`) at the beat's duration and let compose mix the single narration track.
3. Build each segment to `out/seg/<id>.mp4` at the project size/fps. Explainer scene durations must equal the beat length: set the scene text/pacing to fit, never stretch video.
4. Overlay (chart over character, character over explainer): render the small piece with a transparent background -
   `capture_frames.py piece.html --alpha --out out/seg/piece.mov` (ProRes 4444) or art-motion `render.py --spec clip.json --alpha`; place it with `overlays: [{src, at, duration, x, y, scale}]`.
   html-explainer frames are opaque full-screen scenes: use them as segments, not overlays.
5. Transitions: default hard cut on matched motion; `fade:0.25` only when the story changes place/time. Match axis/direction/speed across the cut (exit direction of A = entry direction of B).
6. Characters stay identical across segments (same rig constants/colours); an explainer scene may show the character as a small recurring "presenter" only if rendered from the same rig.
7. Captions: burn ONCE in compose (`captions.srt`) - never in two engines. If html-explainer's renderer burns its own captions, disable or crop them for hybrid segments, or take its srt as the source.
8. `vs compose --draft` -> check hook/seams on the sheets -> `vs compose`.

## timeline.json example (hybrid)
```json
{"width":1080,"height":1920,"fps":30,
 "segments":[
  {"id":"hook","engine":"stickman-rig","src":"out/seg/hook.mp4"},
  {"id":"why","engine":"html-explainer","src":"out/seg/why.mp4","transition":"cut"},
  {"id":"react","engine":"stickman-rig","src":"out/seg/react.mp4","transition":"fade:0.25"}],
 "overlays":[{"src":"out/seg/stat.mov","at":6.2,"duration":2.4,"x":"(W-w)/2","y":"H*0.12","scale":0.9}],
 "audio":{"narration":"audio/narration.wav","music":"audio/bed.mp3","sfx":"audio/sfx.wav","music_db":-16,"target_lufs":-14,"true_peak":-1.5},
 "captions":{"srt":"audio/captions.srt","burn":true,"size":64,"margin_v":420}}
```
Segment trims: `"trim":[start,end]` (seconds into the source). Off-aspect sources are padded (`"fit":"cover"` crops instead - avoid for text-heavy segments).

## Seam checklist (review sheet: `around_events.png`)
No colour jump at the cut (same palette), no style jump (same line weight/type), audio continuous (one mix), motion direction continues, text stays inside the same safe zones,
the first frame of every segment is already moving.
