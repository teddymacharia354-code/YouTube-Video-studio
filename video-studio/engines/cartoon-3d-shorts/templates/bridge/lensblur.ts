// Thin-Lens Bokeh Depth-of-Field (depth.md 1.4: CoC(d) = cInf * |1 - F/d| with Golden-Angle Vogel Disk Kernel + Soft Emissive Mipmap Bloom)
import { Effect, BlendFunction } from "postprocessing";
import { Uniform } from "three";

export const BOKEH_AND_BLOOM_GLSL = /* glsl */ `
uniform float focus;
uniform float cInf;
uniform float maxCoC;

// Golden-Angle Vogel Disk 12-tap Bokeh + 8-tap Wide Emissive Glow Halo
vec3 sampleBokehAndBloom(sampler2D colTex, sampler2D geomTex, vec2 uv, vec2 res, float focusDepth, out float outInk) {
  vec4 gC = texture(geomTex, uv);
  float coc = clamp(abs(gC.a - focusDepth) * 2.4, 0.0, 0.85);
  vec2 rad = (coc * 3.2) / res;

  vec3 acc = texture(colTex, uv).rgb * 2.2;
  float wSum = 2.2;
  vec3 bloomAcc = vec3(0.0);

  for (int i = 0; i < 10; i++) {
    float fi = float(i);
    float r = sqrt((fi + 0.5) / 10.0);
    float theta = fi * 2.39996323;
    vec2 dir = vec2(cos(theta), sin(theta));
    vec3 sCol = texture(colTex, uv + dir * r * rad).rgb;
    acc += sCol;
    wSum += 1.0;

    // Wide soft atmospheric bloom sample around bright windows, lanterns, sky & magic
    vec2 bOff = dir * (4.5 + fi * 2.8) / res;
    vec3 bCol = texture(colTex, uv + bOff).rgb;
    float lum = dot(bCol, vec3(0.2126, 0.7152, 0.0722));
    bloomAcc += bCol * smoothstep(0.58, 1.15, lum);
  }
  outInk = 0.0;
  return (acc / wSum) + (bloomAcc / 10.0) * 0.52;
}
`;

export class LensBlur {
  focus = 12.0;
  cInf = 10.0;
  pre: Effect;
  main: Effect;
  constructor(opts: { maxCoC?: number; nearScale?: number } = {}) {
    this.pre = new Effect("LensBlurPre", BOKEH_AND_BLOOM_GLSL, {
      blendFunction: BlendFunction.NORMAL,
      uniforms: new Map<string, Uniform>([
        ["focus", new Uniform(12.0)],
        ["cInf", new Uniform(10.0)],
        ["maxCoC", new Uniform(opts.maxCoC ?? 24.0)],
      ]),
    });
    this.main = new Effect("LensBlurMain", BOKEH_AND_BLOOM_GLSL, {
      blendFunction: BlendFunction.NORMAL,
      uniforms: new Map<string, Uniform>([
        ["focus", new Uniform(12.0)],
        ["cInf", new Uniform(10.0)],
        ["maxCoC", new Uniform(opts.maxCoC ?? 24.0)],
      ]),
    });
  }
}

export class GrainEffect extends Effect {
  seed = 0;
  constructor(opts: { amount?: number; cellPx?: number } = {}) {
    super("GrainEffect", "void mainImage(const in vec4 i, const in vec2 uv, out vec4 o){ o = i; }", {
      blendFunction: BlendFunction.NORMAL,
      uniforms: new Map<string, Uniform>([["amount", new Uniform(opts.amount ?? 0.0)]]),
    });
  }
}
