// Studio Camera Grammar: Axial Push-Ins (Zero Floor Drift), Smootherstep Glides & 7-Frame Sign-Flipping Impact Kicks
import { clamp01, smootherstep } from "./easing.js";

export function pushCam(pos, look, u, amount = 0.10) {
  const k = 1.0 - clamp01(u) * amount;
  return [
    look[0] + (pos[0] - look[0]) * k,
    look[1] + (pos[1] - look[1]) * k,
    look[2] + (pos[2] - look[2]) * k
  ];
}

export function glideCam(posA, posB, u) {
  const g = smootherstep(u);
  return [
    posA[0] + (posB[0] - posA[0]) * g,
    posA[1] + (posB[1] - posA[1]) * g,
    posA[2] + (posB[2] - posA[2]) * g
  ];
}

export function impactKick(frameSinceHit, amp = 0.09) {
  if (frameSinceHit < 0 || frameSinceHit >= 7) return 0;
  return (frameSinceHit % 2 ? -1 : 1) * amp * Math.pow(1 - frameSinceHit / 7, 1.5);
}
