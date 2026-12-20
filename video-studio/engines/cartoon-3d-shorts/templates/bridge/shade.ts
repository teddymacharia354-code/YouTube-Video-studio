// Stylized Two-Tone + Specular + Golden Rim World Shader (lighting.md 9.2 + Upgraded High-Chroma & Metallic Rim)
import * as THREE from "three";

export const TONE = {
  uLitCol: { value: new THREE.Vector3(1.58, 1.50, 1.33) },
  uShadeCol: { value: new THREE.Vector3(0.48, 0.47, 0.58) },
  uShadeLift: { value: new THREE.Vector3(0.04, 0.05, 0.10) },
  uLambert: { value: 0.35 },
  uSideK: { value: 0.84 },
  uTerm: { value: 0.20 },
  uBounce: { value: new THREE.Vector3(0.08, 0.05, 0.01) },
  uSat: { value: 1.26 },
  uSpecK: { value: 0.35 },
  uRimCol: { value: new THREE.Vector3(1.0, 0.84, 0.42) },
};

export const CHAR = {
  uCharTint: { value: new THREE.Vector3(1.0, 0.96, 0.94) },
  uCharShade: { value: 0.88 },
  uGrad: { value: 0.08 },
  uBodyGrad: { value: 0.22 },
  uSideTint: { value: new THREE.Vector3(0.92, 0.90, 0.96) },
};

export const LFB = THREE.ShaderChunk.lights_fragment_begin
  .replace("directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ]",
    "sunVis = ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ]")
  .replace("vDirectionalShadowCoord[ i ] ) : 1.0;", "vDirectionalShadowCoord[ i ] ) : 1.0;\n\t\tdirectLight.color *= sunVis;");

const TWO_TONE = /* glsl */ `
#if NUM_DIR_LIGHTS > 0
{
  vec3 sunV = directionalLights[ 0 ].direction;
  vec3 upV = normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz );
  float ndl = max( dot( geometryNormal, sunV ), 0.0 );
  float sunTerm = sunVis * smoothstep( 0.0, uTerm, ndl );
  float skyK = mix( uSideK, 1.0, 0.5 + 0.5 * dot( geometryNormal, upV ) );
  vec3 lit = uLitCol * mix( 1.0, ndl, uLambert );
  float facing = max( dot( geometryNormal, geometryViewDir ), 0.0 );
  vec3 alb = max( mix( vec3( dot( diffuseColor.rgb, vec3( 0.2126, 0.7152, 0.0722 ) ) ), diffuseColor.rgb, uSat ), 0.0 );
  vec3 H = normalize( sunV + geometryViewDir );
  float spec = pow( max( dot( geometryNormal, H ), 0.0 ), 20.0 ) * uSpecK * sunTerm;
  float rim = pow( clamp( 1.0 - facing, 0.0, 1.0 ), 2.6 ) * sunTerm * 0.28;
  reflectedLight.directDiffuse = alb * ( mix( uShadeCol, lit, sunTerm ) * skyK + uBounce * facing * clamp( 1.0 - dot( geometryNormal, upV ), 0.0, 1.0 ) * ( 1.0 - sunTerm ) )
    + uShadeLift * LIFT_K * ( 1.0 - sunTerm ) + vec3( 1.0, 0.95, 0.82 ) * spec + uRimCol * rim;
  reflectedLight.indirectDiffuse = vec3( 0.0 );
}
#endif
`;

const DECL = "#include <common>\nuniform vec3 uLitCol; uniform vec3 uShadeCol; uniform vec3 uShadeLift; uniform float uLambert; uniform float uSideK; uniform float uTerm; uniform vec3 uBounce; uniform float uSat; uniform float uSpecK; uniform vec3 uRimCol;";

export function twoTone<T extends THREE.MeshLambertMaterial | THREE.MeshPhongMaterial>(m: T, liftK = 1): T {
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, TONE);
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", DECL + `\n#define LIFT_K ${liftK.toFixed(3)}`)
      .replace("#include <lights_fragment_begin>", "float sunVis = 1.0;\n" + LFB)
      .replace("#include <lights_fragment_end>", "#include <lights_fragment_end>\n" + TWO_TONE);
  };
  m.customProgramCacheKey = () => "twoToneUpgraded_" + liftK.toFixed(3);
  return m;
}

const neutral = (c: number[]) => {
  const x = Math.min(c[0], c[1], c[2]), off = x < 0.08 ? x - 6.25 * x * x : 0.04;
  const v = c.map((k) => k - off), peak = Math.max(v[0], v[1], v[2]), S = 0.76;
  if (peak < S) return v;
  const d = 1 - S, np = 1 - (d * d) / (peak + d - S), g = 1 - 1 / (0.15 * (peak - np) + 1);
  return v.map((k) => (k * np) / peak * (1 - g) + np * g);
};

export const untone = (target: THREE.ColorRepresentation, out = new THREE.Color()) => {
  const t = new THREE.Color(target);
  const tt = [t.r, t.g, t.b].map((k) => Math.min(k, 0.985));
  let c = tt.slice();
  for (let i = 0; i < 60; i++) { const y = neutral(c); c = c.map((k, j) => Math.max(0, k + (tt[j] - y[j]))); }
  return out.setRGB(c[0], c[1], c[2]);
};
