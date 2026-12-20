# Consistency and fluidity (what "perfect" means here)

## A. Consistency across scenes and engines
1. **Style lock** (`vs style`) is the only source of palette/type/line/motion; engines read tokens, never hard-code colours (html-explainer enforces this by lint).
2. **One hero colour per frame** (accent on the current focus only); brand font everywhere; px gaps around big type (em gaps resolve wrongly).
3. **Characters**: one sheet, one rig, fixed proportions/palette/outline weight. Never regenerate a character per scene. Same silhouette at phone size.
4. **Format**: identical resolution/fps/pixel format for every segment (compose normalises, but design for it: safe zones 11% top / 22% bottom / 5.5% sides on 9:16).
5. **Typography/captions**: one caption system per film, burned once, from word timings.
6. **Sound**: one narration take set + one music bed + one SFX language; loudness matched before the mix; one master at -14 LUFS.
7. **Naming**: stable beat IDs (storyboard -> timeline -> files) so edits stay surgical.

## B. Fluidity of motion
1. No linear easing for position. Entrances ease OUT, exits ease IN (~75% of entrance length). Springs need damping >= 0.7 unless playful (Remotion default 0.5: always pass a config).
2. Anticipation -> action -> overshoot/settle on every meaningful move; holds are deliberate (>= 0.3-0.75 s before a payoff). Settles are continuous curves, never keyed in 3-frame steps.
3. One dominant direction per film; other vectors reserved for meaning. Cuts land MID-motion with matched axis/direction/speed (velocity matching).
4. Something new every 2-4 s (cut, reframe, reveal, change of state); a shot that fills instantly then freezes is a slide. Under-filled shot -> staged reveal, camera move with intent, or less time. No idle breathing/floating on content.
5. Camera: `smootherstep` glides, slow axial push-ins on holds, crane/pull-back for payoffs, impact kick = 7 frames of sign-flipping offset with decay. Alternate shot types A-B-A-C.
6. Frame-accurate determinism: seed all randomness; render by seeking, never by recording; 30 fps default, 60 only for UI-heavy work; fast snaps get motion blur, read text gets none.
7. Loops: last frame matches frame 0 in position and velocity; cycles are whole numbers.
8. Foot contact: planted feet stay put (IK); only declared slides/skids move planted feet.
9. Rhythm is declared before building (fast-fast-SLOW-hit-hold); v1 slightly slower than feels right.

## C. Hook and retention
Motion in <= 0.5 s; promise visible muted; first cut/reframe within ~2 s; hook line <= 12 words; open loops paid before the end; ending lands (outcome, not summary).
