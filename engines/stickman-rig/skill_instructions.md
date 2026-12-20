# Detailed Instructions — Stickman Animation & Short-Form Retention Rules

1. **Zero Curved Arms**: Always draw arms and legs as 2-segment straight polylines (`[shoulder, elbow, hand]` and `[hip, knee, ankle]`) using analytical 2-bone inverse kinematics (`solveIK`).
2. **Zero Floor Sliding**: During dialogue and acting holds, use an axial camera push-in (`pushCam`) along the optical axis (`camPos -> camLook`) rather than lateral camera translation so feet remain rock-solid on the pavement.
3. **Zero Stuck Frames**: Never quantize `camPos`, `camLook`, or `fov` to coarse steps (`0.1m`), and never clamp page-flip or cutaway animations early. Every frame `f = 0..TOTAL-1` must advance smoothly at `30.0 FPS`.
4. **Distinct Physical Visuals for Explanations**: Each scientific or narrative explanation beat must use a unique physical cutaway or everyday visual analogy (`references/07-storytelling-and-shots.md`).
