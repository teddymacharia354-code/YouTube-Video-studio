// Non-Linear Easing Library (Never use linear easing for spatial camera or character motion)
export const clamp01 = (x) => Math.max(0, Math.min(1, x));
export const power2Out = (t) => { const u = clamp01(t); return 1 - (1 - u) * (1 - u); };
export const power2InOut = (t) => { const u = clamp01(t); return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; };
export const smootherstep = (t) => { const u = clamp01(t); return u * u * u * (u * (6 * u - 15) + 10); };
export const backOut = (t, s = 1.70158) => { const u = clamp01(t) - 1; return u * u * ((s + 1) * u + s) + 1; };
