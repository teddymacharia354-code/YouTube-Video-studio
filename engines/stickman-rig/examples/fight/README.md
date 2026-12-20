# Worked example: 30 s stickman fight (1080x1920, 30 fps, 900 frames)

Built with the stickman-rig rules (2-bone IK, straight limbs, smootherstep cameras, 7-frame impact kicks, seekable `window.seekToFrame`).
Everything is in ONE html file - copy it and edit the timeline section.

How it is organised (search for these in the file)
- `ex(t, attacker, type, reaction, {dmg, push})`   one exchange: attacker move + victim reaction + hit event + health damage.
  types: jab cross uppercut kick roundhouse low | reactions: hitS hitB block duck slip jump launch
- `stepTo / close / meet`  footwork that keeps the gap at the attack reach so contacts always land.
- `actPose(...)`           every move is a pose function of progress p (0..1) built from a windup -> snap -> hold -> recover envelope (`env`).
- `SHOTS`                  camera cut list [t0,t1,focus,z0,z1,offsetX,cy0,cy1] (A-B-A-C alternation, slow axial pushes on holds).
- `CAPS`, `drawHUD`        captions / health bars. `EV` = event list also exported (`window.EVENTS`) for sound.
- Feet planted: only `step` moves feet with arcs; lunges/skids slide (accepted, dust fx covers it).

Render it
  python3 $SKILL_DIR/scripts/capture_frames.py stickman-fight.html --frames 900 --fps 30 --size 1080x1920 --selector '#c' \
          --query capture=1 --start 0 --end 450 --frames-dir work/f      (then --start 450 --end 900 ...)
  python3 $SKILL_DIR/scripts/capture_frames.py --encode-only --frames-dir work/f --fps 30 --out out/seg/fight.mp4 --audio audio/sfx.wav
Sound: dump `window.EVENTS` (t, kind, big) to events.json and run `scripts/sfx_synth.py events.json --duration 30 --out audio/sfx.wav --wind`.

Known QA findings on the first render (fix before shipping any variant): audio peaked at -0.2 dBFS and measured -17.6 LUFS
(mix through compose.py which masters to -14 LUFS / -1.5 dBTP).
