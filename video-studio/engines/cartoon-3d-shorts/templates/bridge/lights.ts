// Upgraded Light Presets & World Look Palettes (High-Chroma Sun-Kissed Day, Storm/Winter, and Violet-Shadow Golden Hour)
export type C3 = [number, number, number];
export type LightMode = "day" | "golden" | "storm";

export type LightPreset = {
  az: number; el: number;
  lit: C3; shade: C3; lift: C3; lambert: number; sideK: number; term: number;
  charTint: C3; charShade: number; charGrad: number; bodyGrad: number; sideTint: C3;
  blob: C3; actorShadow: boolean;
  top: string; hor: string; skyCurve: C3; fog: string; fogNear: number; fogFar: number; sunDisc: string;
  sunCol: string; sunI: number; sky: string; ground: string; hemiI: number;
  bias: number; normalBias: number;
};

export const LIGHTS: Record<LightMode, LightPreset> = {
  day: {
    az: 75, el: 48,
    lit: [1.58, 1.50, 1.33], shade: [0.48, 0.47, 0.58], lift: [0.04, 0.05, 0.10], lambert: 0.35, sideK: 0.84, term: 0.20,
    charTint: [1.0, 0.96, 0.94], charShade: 0.88, charGrad: 0.08, bodyGrad: 0.22, sideTint: [0.92, 0.90, 0.96],
    blob: [0.58, 0.54, 0.58], actorShadow: false,
    top: "#1e6be6", hor: "#e6f2ff", skyCurve: [0.0, 0.48, 0.62], fog: "#b8d0ec", fogNear: 28, fogFar: 280, sunDisc: "#fff7d6",
    sunCol: "#fff3e0", sunI: 3.1, sky: "#dcecff", ground: "#b49a78", hemiI: 0.58,
    bias: -0.00025, normalBias: 0.015,
  },
  golden: {
    az: 6, el: 7,
    lit: [1.54, 0.78, 0.32], shade: [0.28, 0.27, 0.52], lift: [0.04, 0.05, 0.16], lambert: 0.35, sideK: 0.82, term: 0.09,
    charTint: [1.0, 0.82, 0.62], charShade: 0.88, charGrad: 0.11, bodyGrad: 0.25, sideTint: [0.85, 0.80, 0.95],
    blob: [0.72, 0.70, 0.88], actorShadow: true,
    top: "#5a3f82", hor: "#ffd08a", skyCurve: [0.05, 0.58, 1.0], fog: "#efb489", fogNear: 45, fogFar: 340, sunDisc: "#ffcf9e",
    sunCol: "#ffab5e", sunI: 5.8, sky: "#d8b0b8", ground: "#8a6a60", hemiI: 0.52,
    bias: -0.0006, normalBias: 0.03,
  },
  storm: {
    az: 110, el: 38,
    lit: [0.95, 1.00, 1.08], shade: [0.42, 0.48, 0.64], lift: [0.03, 0.05, 0.11], lambert: 0.30, sideK: 0.86, term: 0.24,
    charTint: [0.94, 0.96, 1.0], charShade: 0.84, charGrad: 0.06, bodyGrad: 0.18, sideTint: [0.82, 0.86, 0.94],
    blob: [0.64, 0.66, 0.72], actorShadow: false,
    top: "#344966", hor: "#adc0d6", skyCurve: [0.0, 0.5, 0.7], fog: "#adc0d6", fogNear: 22, fogFar: 220, sunDisc: "#000000",
    sunCol: "#cbd5e1", sunI: 1.8, sky: "#94a3b8", ground: "#64748b", hemiI: 0.50,
    bias: -0.00025, normalBias: 0.015,
  }
};

export type WorldLook = {
  sky: { c: string[]; e: number[] };
  water: { near: string; mid: string; far: string; crest: string; trough: string; glint: string; shade: C3 };
  bounce: C3;
  sat: number;
  cloud: { lit: string; mid: string; shade: string };
};

export const LOOK: Record<LightMode, WorldLook> = {
  day: {
    sky: { c: ["#e6f2ff", "#9cbfea", "#5294e8", "#2974dc", "#0d4ec2"], e: [0, 3, 8, 18, 42] },
    water: { near: "#22a7b6", mid: "#167fb2", far: "#1a5596", crest: "#88ecff", trough: "#0e4a80", glint: "#ffffff", shade: [0.50, 0.56, 0.72] },
    cloud: { lit: "#fffdf7", mid: "#e1e8f7", shade: "#b8c7eb" },
    bounce: [0.08, 0.05, 0.01],
    sat: 1.26,
  },
  golden: {
    sky: { c: ["#ffd08a", "#f7ae78", "#e8886c", "#b86b82", "#5a3f82"], e: [0, 4, 10, 20, 42] },
    water: { near: "#1e3a6e", mid: "#355f96", far: "#d4a48e", crest: "#ffb884", trough: "#16294f", glint: "#ffe6b8", shade: [0.42, 0.46, 0.72] },
    cloud: { lit: "#ffe0b2", mid: "#f29c85", shade: "#9c7ec4" },
    bounce: [0.12, 0.06, 0.01],
    sat: 1.32,
  },
  storm: {
    sky: { c: ["#b8c7d9", "#8fa3ba", "#687d96", "#4b5e75", "#324257"], e: [0, 4, 10, 20, 42] },
    water: { near: "#385a7c", mid: "#2d4b68", far: "#1e364f", crest: "#bae6fd", trough: "#0f2338", glint: "#e0f2fe", shade: [0.45, 0.52, 0.68] },
    cloud: { lit: "#dce4ee", mid: "#94a3b8", shade: "#64748b" },
    bounce: [0.0, 0.0, 0.0],
    sat: 1.12,
  }
};
