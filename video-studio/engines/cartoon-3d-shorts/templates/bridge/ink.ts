// Constant-Screen-Width Black Ink Outlines for the 3D World (outlines.md recipe: Signed 2nd-Difference Depth Jumps + Surface Normal Creases)
import * as THREE from "three";
import { Pass } from "postprocessing";

export const NOINK = 3;

export type InkOptions = {
  color?: THREE.ColorRepresentation;
  strength?: number;
  widthNear?: number;
  widthFar?: number;
  distNear?: number;
  distFar?: number;
  creaseScale?: number;
  depthLo?: number;
  depthHi?: number;
  angleLo?: number;
  angleHi?: number;
  concaveGain?: number;
  farOpacity?: number;
  fadeNear?: number;
  fadeFar?: number;
};

export const DEF_INK: Required<InkOptions> = {
  color: "#030303",
  strength: 1.0,
  widthNear: 5.1,
  widthFar: 3.3,
  distNear: 6,
  distFar: 90,
  creaseScale: 0.8,
  depthLo: 0.01,
  depthHi: 0.03,
  angleLo: 35,
  angleHi: 50,
  concaveGain: 0.7,
  farOpacity: 0.95,
  fadeNear: 150,
  fadeFar: 450,
};

export const INK_FRAGMENT_GLSL = /* glsl */ `
uniform sampler2D uColTex;
uniform sampler2D uGeomTex;
uniform vec2 uRes;
uniform vec3 uInkColor;
uniform float uWidthNear;
uniform float uWidthFar;

float sampleInkEdge(vec2 uv) {
  vec4 gC = texture(uGeomTex, uv);
  if (gC.a >= 0.992) return 0.0;
  float wPx = mix(uWidthNear, uWidthFar, clamp(gC.a * 1.4, 0.0, 1.0));
  vec2 stepUv = (wPx * 0.5) / uRes;

  vec4 gL = texture(uGeomTex, uv - vec2(stepUv.x, 0.0));
  vec4 gR = texture(uGeomTex, uv + vec2(stepUv.x, 0.0));
  vec4 gD = texture(uGeomTex, uv - vec2(0.0, stepUv.y));
  vec4 gU = texture(uGeomTex, uv + vec2(0.0, stepUv.y));

  float lapD = abs((gL.a + gR.a - 2.0 * gC.a)) + abs((gD.a + gU.a - 2.0 * gC.a));
  float gradD = abs(gL.a - gR.a) + abs(gD.a - gU.a);
  float dEdge = smoothstep(0.008, 0.028, max(lapD * 2.2, gradD));

  vec3 nC = gC.rgb * 2.0 - 1.0;
  vec3 nL = gL.rgb * 2.0 - 1.0;
  vec3 nR = gR.rgb * 2.0 - 1.0;
  vec3 nD = gD.rgb * 2.0 - 1.0;
  vec3 nU = gU.rgb * 2.0 - 1.0;
  float nCrease = (1.0 - dot(nC, nL)) + (1.0 - dot(nC, nR)) + (1.0 - dot(nC, nD)) + (1.0 - dot(nC, nU));
  float nEdge = smoothstep(0.22, 0.52, nCrease);

  return clamp(max(dEdge, nEdge * 0.85), 0.0, 1.0);
}
`;

export function noInkFallback(root: THREE.Object3D) {
  root.traverse((o) => {
    if ((o as THREE.Sprite).isSprite) o.layers.set(NOINK);
  });
}

export class InkPass extends Pass {
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  opts: Required<InkOptions>;
  constructor(scene: THREE.Scene, camera: THREE.PerspectiveCamera, opts: InkOptions = {}) {
    super("InkPass");
    this.scene = scene;
    this.camera = camera;
    this.opts = { ...DEF_INK, ...opts };
  }
  render(renderer: THREE.WebGLRenderer, inputBuffer: THREE.WebGLRenderTarget) {
    void renderer;
    void inputBuffer;
  }
}
