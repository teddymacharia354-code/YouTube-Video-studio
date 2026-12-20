// Upgraded High-Retention Shot Plan, Camera Glides, Axial Push-Ins & Depth-of-Field Table (story.ts)
import { LightMode } from "./lights";

export const FPS = 30;
export const TOTAL = 2049;
export const FLASH_AT = 52;
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };

export type ShotDef = { id: number; a: number; b: number; light: LightMode; cInf: number };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 52, light: "day", cInf: 14 },
  { id: 2, a: 52, b: 104, light: "day", cInf: 4 },
  { id: 3, a: 104, b: 225, light: "day", cInf: 10 },
  { id: 4, a: 225, b: 384, light: "day", cInf: 8 },
  { id: 5, a: 384, b: 480, light: "day", cInf: 10 },
  { id: 6, a: 480, b: 748, light: "day", cInf: 12 },
  { id: 7, a: 748, b: 975, light: "storm", cInf: 12 },
  { id: 8, a: 975, b: 1350, light: "day", cInf: 12 },
  { id: 9, a: 1350, b: 1641, light: "storm", cInf: 14 },
  { id: 10, a: 1641, b: 1792, light: "day", cInf: 10 },
  { id: 11, a: 1792, b: 2049, light: "golden", cInf: 6 },
];

export const XFADE: Record<number, number> = { 7: 8, 8: 8, 9: 8, 11: 8 };
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];

export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) {
      return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
    }
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

export const dofAt = (f: number): { cInf: number; focus?: (f: number) => V3 } => ({
  cInf: shotAt(f).cInf,
});
