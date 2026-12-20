// Single-Source-of-Truth 2-Bone IK Stickman Rig (Bean Head + Shaded Torso + Straight 2-Bone Limbs + Planted Cycloid Walk & Painting)
export const INK = "#241726";
export const SKIN = "#fdf7f0";

export function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
export function lerp(a, b, t) { return a + (b - a) * t; }
export function smoothstep(a, b, x) {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
}

/** Analytical 2-Bone Inverse Kinematics (Returns crisp elbow/knee joint [jx, jy] for straight 2-bone limbs) */
export function solveIK(root, target, l1, l2, bendDir = 1) {
  const dx = target[0] - root[0], dy = target[1] - root[1];
  const d = clamp(Math.hypot(dx, dy), 1e-3, l1 + l2 - 0.01);
  const cosA = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1);
  const ang = Math.atan2(dy, dx) + bendDir * Math.acos(cosA);
  return [root[0] + Math.cos(ang) * l1, root[1] + Math.sin(ang) * l1];
}

/** Planted World-Space Cycloid Walk Cycle (Zero Foot Skating) */
export function walkPose(phase, stride = 78, lift = 36) {
  const legs = [];
  for (const [side, phOff] of [[-1, 0], [1, 0.5]]) {
    const c = (((phase + phOff) % 1) + 1) % 1;
    let dx = 0, dy = 0, pitch = 0;
    if (c < 0.55) {
      const s = c / 0.55;
      dx = stride * (0.5 - s);
    } else {
      const s = (c - 0.55) / 0.45;
      dx = -stride * 0.5 + stride * (s - Math.sin(2 * Math.PI * s) / (2 * Math.PI));
      dy = -lift * Math.sin(Math.PI * s);
      pitch = 18 * Math.sin(Math.PI * s) * (1 - 1.4 * s);
    }
    legs.push({ side, dx, dy, pitch });
  }
  return legs;
}

/** 3-Phase Straight-Arm Animator Painting Cycle (0..0.16 Dip -> 0.16..0.58 Linear Up-Stroke -> 0.58..1.00 Linear Down-Stroke) */
export function paintPose(phase, sh, armLen) {
  const p = ((phase % 1) + 1) % 1;
  let dipAmt = 0, strokePos = 0, strokeVel = 1;
  if (p < 0.16) {
    dipAmt = Math.sin((p / 0.16) * Math.PI);
    strokePos = -0.85;
    strokeVel = 0;
  } else if (p < 0.58) {
    strokePos = lerp(-0.85, 0.95, smoothstep(0, 1, (p - 0.16) / 0.42));
    strokeVel = 1;
  } else {
    strokePos = lerp(0.95, -0.85, smoothstep(0, 1, (p - 0.58) / 0.42));
    strokeVel = -1;
  }
  const hx = sh[0] + lerp(68, 32, dipAmt);
  const hy = sh[1] + lerp(-strokePos * 58, 95, dipAmt);
  const elb = solveIK(sh, [hx, hy], armLen * 0.52, armLen * 0.52, 1);
  const wristAngle = dipAmt > 0.2 ? 1.35 : (-0.35 - strokePos * 0.18);
  const bristleSplay = -strokeVel * (1 - dipAmt);
  return { sh, elb, hnd: [hx, hy], wristAngle, bristleSplay, dipAmt, strokePos };
}
