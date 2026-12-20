import os, json, math, wave, struct

WORDS_PATH = "/working_dir/c_e18bf26fc50cdff7/artifacts/file_generation/ttl=63d/intermediate/studio/videos/whisper_after_sunset/audio/words.json"
VOICE_PATH = "/working_dir/c_e18bf26fc50cdff7/artifacts/file_generation/ttl=63d/intermediate/studio/videos/whisper_after_sunset/audio/voice.wav"
OUT_DIR = "/working_dir/c_c422546ac6a7f676/artifacts/file_generation/ttl=63d/output"
os.makedirs(OUT_DIR, exist_ok=True)
OUT_HTML = os.path.join(OUT_DIR, "kingdom_whisper_cartoon_3d.html")

SUBTITLES = [
    {"start": 0.05, "end": 1.65, "text": "IN OUR WORLD, EVERYONE"},
    {"start": 1.65, "end": 2.48, "text": "HAD TO WHISPER AFTER SUNSET."},
    {"start": 2.50, "end": 4.62, "text": "EVEN THE KING."},
    {"start": 4.65, "end": 5.90, "text": "BECAUSE THE LAST PERSON WHO SCREAMED"},
    {"start": 5.90, "end": 7.18, "text": "WAS NEVER SEEN AGAIN."},
    {"start": 7.25, "end": 9.36, "text": "EVERY HOUSE HAD THICK CURTAINS,"},
    {"start": 9.40, "end": 11.56, "text": "EVERY DOOR HAD THREE LOCKS,"},
    {"start": 11.60, "end": 13.78, "text": "NO SOUND AFTER THE EVENING BELL."},
    {"start": 13.85, "end": 16.42, "text": "I THOUGHT IT WAS A STUPID TRADITION."},
    {"start": 16.45, "end": 17.82, "text": "UNTIL I ACCIDENTALLY DROPPED A GLASS."},
    {"start": 17.85, "end": 18.70, "text": "IT SHATTERED."},
    {"start": 18.72, "end": 20.18, "text": "AND SOMETHING OUTSIDE MY WINDOW"},
    {"start": 20.18, "end": 20.98, "text": "WHISPERED, \"I HEARD YOU.\""},
    {"start": 21.05, "end": 22.06, "text": "I FROZE."},
    {"start": 22.10, "end": 23.96, "text": "FOOTSTEPS CIRCLED MY HOUSE."},
    {"start": 24.00, "end": 25.12, "text": "THEY STOPPED OUTSIDE MY BEDROOM."},
    {"start": 25.15, "end": 26.20, "text": "SOMETHING KNOCKED THREE TIMES."},
    {"start": 26.22, "end": 27.34, "text": "AND MY MOTHER WHISPERED,"},
    {"start": 27.34, "end": 28.78, "text": "\"WHATEVER HAPPENS, DON'T ANSWER IT.\""},
    {"start": 28.85, "end": 30.66, "text": "I ASKED MY MOTHER WHAT LIVED OUTSIDE."},
    {"start": 30.70, "end": 32.19, "text": "SHE STARTED CRYING."},
    {"start": 32.22, "end": 33.78, "text": "CREATURES CAME OUT OF THE FOREST"},
    {"start": 33.78, "end": 34.56, "text": "SEARCHING FOR NOISE."},
    {"start": 34.60, "end": 35.78, "text": "BUT SHE NEVER TOLD ME WHY."},
    {"start": 35.85, "end": 36.92, "text": "THAT EVENING, I HID UNDER MY BED."},
    {"start": 36.95, "end": 38.19, "text": "AT MIDNIGHT, MY MOTHER SCREAMED."},
    {"start": 38.22, "end": 39.26, "text": "I RAN OUTSIDE."},
    {"start": 39.30, "end": 41.62, "text": "THE ENTIRE VILLAGE STOOD PERFECTLY STILL,"},
    {"start": 41.65, "end": 43.18, "text": "AND MY MOTHER WAS BESIDE THEM."},
    {"start": 43.25, "end": 44.56, "text": "I LOOKED BACK AT MY BEDROOM WINDOW."},
    {"start": 44.60, "end": 45.46, "text": "IT WASN'T MY MOTHER."},
    {"start": 45.50, "end": 46.20, "text": "IT WAS WEARING HER FACE."},
    {"start": 46.22, "end": 47.68, "text": "THEN QUEEN BLOSSOM APPEARED:"},
    {"start": 47.68, "end": 48.96, "text": "\"EVERYONE COVER YOUR EARS!\""},
    {"start": 49.00, "end": 50.16, "text": "THEY DIDN'T HUNT PEOPLE WHO MADE NOISE."},
    {"start": 50.20, "end": 51.12, "text": "THEY HUNTED PEOPLE WHO COULD HEAR THEM."},
    {"start": 51.15, "end": 51.98, "text": "AND NOW, ONE KNEW I COULD."},
    {"start": 52.05, "end": 54.16, "text": "WOULD YOU SURVIVE ONE NIGHT HERE?"},
    {"start": 54.20, "end": 55.95, "text": "FOLLOW FOR ANOTHER WORLD."}
]

voice_env = []
with wave.open(VOICE_PATH, "rb") as wf:
    sr = wf.getframerate()
    nch = wf.getnchannels()
    sw = wf.getsampwidth()
    samples_per_f = int(sr / 30.0)
    for f_idx in range(1680):
        raw = wf.readframes(samples_per_f)
        if not raw:
            voice_env.append(0.0)
            continue
        cnt = len(raw) // (sw * nch)
        if cnt == 0:
            voice_env.append(0.0)
            continue
        fmt = f"<{cnt * nch}h" if sw == 2 else f"<{cnt * nch}b"
        vals = struct.unpack(fmt, raw[:cnt * nch * sw])
        rms = math.sqrt(sum(v * v for v in vals) / len(vals)) / 32768.0
        voice_env.append(round(min(1.0, rms * 4.2), 3))

HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>The Kingdom Where Everyone Had to Whisper — Reference-Matched Cartoon 3D Short</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #0b0914;
    color: #f8fafc;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    overflow: hidden;
  }
  #stage-wrap {
    position: relative;
    width: min(92vw, 50.625vh);
    aspect-ratio: 9 / 16;
    box-shadow: 0 24px 80px rgba(0,0,0,0.88), 0 0 0 1px rgba(255,255,255,0.16);
    border-radius: 14px;
    overflow: hidden;
    background: #120e24;
  }
  canvas#c {
    width: 100%;
    height: 100%;
    display: block;
  }
  #hud {
    margin-top: 10px;
    display: flex;
    gap: 10px;
    align-items: center;
    background: rgba(18, 14, 34, 0.94);
    padding: 7px 14px;
    border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.16);
    font-size: 13px;
  }
  button {
    background: #f59e0b;
    color: #1e1b4b;
    border: none;
    padding: 5px 14px;
    border-radius: 999px;
    font-weight: 800;
    cursor: pointer;
  }
  button:hover { background: #fbbf24; }
  input[type=range] { width: 190px; accent-color: #f59e0b; }
  body.headless #hud { display: none !important; }
  body.headless #stage-wrap {
    width: 1080px !important;
    height: 1920px !important;
    border-radius: 0 !important;
    box-shadow: none !important;
  }
</style>
</head>
<body>
  <div id="stage-wrap">
    <canvas id="c" width="1080" height="1920"></canvas>
  </div>
  <div id="hud">
    <button id="playBtn">Play / Pause</button>
    <input id="scrub" type="range" min="0" max="56.0" step="0.0333" value="0">
    <span id="timeLbl">0.00s / 56.00s</span>
  </div>

<script>
const W = 1080, H = 1920, FPS = 30, DURATION = 56.0, TOTAL_FRAMES = 1680;
// High-resolution WebGL2 3D render target for crisp 3D ink outlines & hand-painted procedural textures
const GL_W = 360, GL_H = 640;
const SUBTITLES = __SUBTITLES_JSON__;
const VOICE_ENV = __VOICE_ENV_JSON__;

const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d', { alpha: false });

const glCanvas = document.createElement('canvas');
glCanvas.width = GL_W;
glCanvas.height = GL_H;
const gl = glCanvas.getContext('webgl2', { alpha: false, depth: true, antialias: false, preserveDrawingBuffer: true });

// ============================================================================
// 1. MATH, EASING & DETERMINISTIC HASH UTILITIES
// ============================================================================
const rad = (d) => (d * Math.PI) / 180;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const smoothstep = (a, b, x) => {
  const t = clamp((x - a) / Math.max(1e-5, b - a), 0, 1);
  return t * t * (3 - 2 * t);
};
const glide = (u) => {
  const x = clamp(u, 0, 1);
  return x * x * x * (x * (6 * x - 15) + 10);
};
const easeOutBack = (t) => {
  const c1 = 1.70158, c3 = c1 + 1;
  const p = clamp(t, 0, 1) - 1;
  return 1 + c3 * p * p * p + c1 * p * p;
};
const rnd = (seed, k) => {
  const x = Math.sin(seed * 127.1 + k * 311.7) * 43758.5453123;
  return x - Math.floor(x);
};

// ============================================================================
// 2. REFERENCE-CALIBRATED 2-PASS WEBGL2 SHADERS
//    Pass 1: Hand-Painted Procedural Textures (paint.ts: stoneHD, cobbleHD,
//            planksHD, grassHD, roofTileHD, plasterHD) + Two-Tone Stylized
//            Sun/Twilight Lighting (shade.ts) + Animated 3D Props (Bell,
//            Curtains, 3 Brass Deadbolts, Falling Glass)
//    Pass 2: Constant-Width #030303 Ink Outlines (ink.ts) + Golden-Angle
//            Vogel-Disk Bokeh DoF (lensblur.ts) + Wide Emissive Glow Bloom +
//            7-Knot Hermite S-Curve & 1.34x Saturation Grade (grade.ts)
// ============================================================================
const VS_SCENE = `#version 300 es
precision highp float;
layout(location=0) in vec3 aPos;
layout(location=1) in vec3 aNorm;
layout(location=2) in vec3 aCol;
layout(location=3) in float aMat;

uniform mat4 uProj;
uniform mat4 uView;
uniform float uTime;
uniform float uBellAngle;
uniform float uCurtainClose; // 0.0=open, 1.0=closed
uniform vec3 uLockSlide;     // x,y,z = lock 1,2,3 slide [0..1]

out vec3 vWorldPos;
out vec3 vWorldNorm;
out vec3 vViewPos;
out vec3 vCol;
out float vMat;

void main() {
  vec3 pos = aPos;
  vec3 norm = aNorm;
  int mat = int(floor(aMat + 0.5));

  // Mat 1: Volumetric multi-lobe 3D tree canopy wind sway
  if (mat == 1 && pos.y > 1.2) {
    float sway = sin(uTime * 2.2 + pos.x * 0.4 + pos.z * 0.3) * 0.16;
    pos.x += sway * clamp((pos.y - 1.2) * 0.3, 0.0, 1.5);
  }
  // Mat 8: Swinging 3D Bronze Evening Bell at (-9.5, 18.8, -14.0)
  if (mat == 8 && pos.y > 14.0 && pos.y < 50.0) {
    vec3 pivot = vec3(-9.5, 18.8, -14.0);
    vec3 rel = pos - pivot;
    float c = cos(uBellAngle), s = sin(uBellAngle);
    pos.x = pivot.x + rel.x * c - rel.y * s;
    pos.y = pivot.y + rel.x * s + rel.y * c;
    norm.x = aNorm.x * c - aNorm.y * s;
    norm.y = aNorm.x * s + aNorm.y * c;
  }
  // Mat 9: Animated 3D Pleated Crimson Velvet Curtains inside bedroom window (y > 95)
  if (mat == 9) {
    float side = sign(pos.x);
    float slide = uCurtainClose * 0.92;
    // Expand curtain inward toward x=0 as uCurtainClose goes 0 -> 1
    float distFromOuter = abs(pos.x - side * 1.65);
    pos.x = side * 1.65 - side * distFromOuter * (0.32 + 0.68 * slide);
    pos.z += sin(distFromOuter * 18.0) * 0.06;
  }
  // Mat 10, 11, 12: Animated 3D Brass Deadbolts sliding right into the stone doorframe
  if (mat == 10) pos.x += uLockSlide.x * 0.34;
  if (mat == 11) pos.x += uLockSlide.y * 0.34;
  if (mat == 12) pos.x += uLockSlide.z * 0.34;

  vec4 wp = vec4(pos, 1.0);
  vec4 vp = uView * wp;
  vWorldPos = wp.xyz;
  vWorldNorm = normalize(norm);
  vViewPos = vp.xyz;
  vCol = aCol;
  vMat = aMat;
  gl_Position = uProj * vp;
}`;

const FS_SCENE = `#version 300 es
precision highp float;
in vec3 vWorldPos;
in vec3 vWorldNorm;
in vec3 vViewPos;
in vec3 vCol;
in float vMat;

uniform vec3 uCamPos;
uniform float uTime;
uniform float uSeason; // 0=Bright Morning Day, 1=Luminous Twilight/Night, 2=Blazing Golden Hour Sunset, 3=Crimson-Violet Climax

layout(location=0) out vec4 outColor;
layout(location=1) out vec4 outGeom;

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}

void main() {
  vec3 N = normalize(vWorldNorm);
  vec3 V = normalize(uCamPos - vWorldPos);
  int mat = int(floor(vMat + 0.5));
  vec3 base = vCol;

  // ==========================================================================
  // PROCEDURAL HAND-PAINTED HD TEXTURES (paint.ts: stoneHD, cobbleHD, planksHD, grassHD, roofTileHD)
  // ==========================================================================
  if (mat == 0) {
    // stoneHD: Ashlar stone masonry courses with mortar joints & warm sandstone blocks
    vec2 uv = (abs(N.z) > 0.5) ? vWorldPos.xy : vWorldPos.zy;
    float row = floor(uv.y * 1.8);
    float xOff = mod(row, 2.0) * 0.45;
    vec2 cell = floor(vec2((uv.x + xOff) * 1.1, uv.y * 1.8));
    vec2 f = fract(vec2((uv.x + xOff) * 1.1, uv.y * 1.8));
    float mortar = smoothstep(0.03, 0.08, min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y)));
    float h = hash21(cell);
    vec3 blockCol = base * (0.90 + 0.20 * h);
    base = mix(base * 0.52, blockCol, mortar);
  } else if (mat == 1) {
    // grassHD / lush foliage blades & dappled patches
    vec2 gUv = vWorldPos.xz * 3.2 + vWorldPos.xy * 1.5;
    float blade = hash21(floor(gUv * 4.0));
    float patchN = sin(vWorldPos.x * 0.6) * cos(vWorldPos.z * 0.6);
    base *= (0.92 + 0.18 * blade + 0.08 * patchN);
  } else if (mat == 2) {
    // cobbleHD: Staggered rounded cobblestones with warm limestone/ochre variety
    vec2 uv = vWorldPos.xz * 2.2;
    float row = floor(uv.y);
    uv.x += mod(row, 2.0) * 0.5;
    vec2 cell = floor(uv);
    vec2 f = fract(uv) - 0.5;
    float dist = length(f * vec2(1.05, 1.15));
    float stoneMask = 1.0 - smoothstep(0.36, 0.47, dist);
    float h = hash21(cell);
    vec3 cobCol = mix(vec3(0.76, 0.67, 0.54), vec3(0.88, 0.80, 0.66), h);
    if (h > 0.7) cobCol = vec3(0.72, 0.68, 0.74);
    float dome = clamp(1.0 - dist * 1.4, 0.4, 1.0);
    base = mix(vec3(0.38, 0.32, 0.28), cobCol * dome, stoneMask);
  } else if (mat == 3) {
    // plasterHD: Warm hand-troweled cottage stucco plaster
    float stucco = sin(vWorldPos.x * 5.0) * sin(vWorldPos.y * 5.0) * 0.035;
    base = base + vec3(stucco);
  } else if (mat == 4) {
    // planksHD: Warm golden-ochre & walnut wooden planks (#e29849 / #d88c3e with #571e00 seams & grain)
    vec2 uv = (abs(N.y) > 0.5) ? vWorldPos.xz : vWorldPos.xy;
    float pRow = floor(uv.x * 2.6);
    float fX = fract(uv.x * 2.6);
    float fY = fract(uv.y * 0.55 + mod(pRow, 2.0) * 0.5);
    float seam = smoothstep(0.03, 0.08, min(fX, 1.0 - fX)) * smoothstep(0.015, 0.04, min(fY, 1.0 - fY));
    float grain = sin(uv.y * 18.0 + sin(uv.x * 6.0) * 1.5) * 0.05;
    float h = hash21(vec2(pRow, floor(uv.y * 0.55)));
    vec3 woodCol = (base + vec3(grain)) * (0.92 + 0.16 * h);
    base = mix(vec3(0.28, 0.12, 0.05), woodCol, seam);
  } else if (mat == 5) {
    // Emissive Glowing Cottage Windows, Lanterns & Sunlit Panes (drives Pass 2 Bloom!)
    float pulse = 0.94 + 0.06 * sin(uTime * 3.8 + vWorldPos.x * 1.2);
    vec3 glow = (uSeason > 2.5) ? vec3(1.45, 0.48, 0.55) : vec3(1.48, 1.18, 0.58);
    outColor = vec4(base * glow * pulse, 1.0);
    outGeom = vec4(N * 0.5 + 0.5, clamp(-vViewPos.z / 130.0, 0.0, 1.0));
    return;
  } else if (mat == 6) {
    // Queen Blossom's Iridescent Crystal Spires & Bioluminescent Fairy Mushrooms
    float shimmer = 0.92 + 0.12 * sin(uTime * 4.5 + vWorldPos.y * 1.4 + vWorldPos.x);
    outColor = vec4(base * shimmer * 1.32, 1.0);
    outGeom = vec4(N * 0.5 + 0.5, clamp(-vViewPos.z / 130.0, 0.0, 1.0));
    return;
  } else if (mat == 7) {
    // roofTileHD: Scalloped medieval roof shingles
    vec2 uv = vWorldPos.xy * 2.5 + vWorldPos.zy * 1.2;
    float row = floor(uv.y);
    vec2 f = fract(vec2(uv.x + mod(row, 2.0) * 0.5, uv.y));
    float scallop = smoothstep(0.06, 0.16, f.y) * smoothstep(0.04, 0.12, min(f.x, 1.0 - f.x));
    float h = hash21(floor(vec2(uv.x + mod(row, 2.0) * 0.5, uv.y)));
    base = mix(base * 0.58, base * (0.92 + 0.18 * h), scallop);
  } else if (mat == 9) {
    // Pleated Crimson Velvet Curtains
    float pleat = 0.82 + 0.24 * sin(vWorldPos.x * 26.0);
    base *= pleat;
  }

  // ==========================================================================
  // TWO-TONE STYLIZED LIGHTING + METALLIC SPECULAR + GOLDEN RIM (shade.ts)
  // Calibrated to @RicksClips3000 reference ("What the Grave Bell Really Meant")
  // ==========================================================================
  vec3 L = normalize(vec3(0.48, 0.72, 0.50));
  vec3 uLitCol = vec3(1.22, 1.15, 1.02);
  vec3 uShadeCol = vec3(0.52, 0.52, 0.68);
  vec3 uShadeLift = vec3(0.05, 0.06, 0.12);
  vec3 uRimCol = vec3(1.0, 0.88, 0.52);
  float uSat = 1.28;

  if (uSeason > 0.5 && uSeason < 1.5) {
    // Luminous Twilight / Whisper Night (Bright warm lantern/moon key + saturated royal indigo-violet shadows #484585!)
    L = normalize(vec3(-0.38, 0.68, 0.62));
    uLitCol = vec3(1.16, 1.04, 0.94);
    uShadeCol = vec3(0.42, 0.39, 0.68);
    uShadeLift = vec3(0.06, 0.05, 0.15);
    uRimCol = vec3(1.0, 0.74, 0.42);
    uSat = 1.32;
  } else if (uSeason >= 1.5 && uSeason < 2.5) {
    // Blazing Golden-Amber Sunset ("What the Grave Bell Really Meant" look!)
    L = normalize(vec3(0.52, 0.36, 0.77));
    uLitCol = vec3(1.26, 0.90, 0.58);
    uShadeCol = vec3(0.44, 0.36, 0.66);
    uShadeLift = vec3(0.07, 0.04, 0.14);
    uRimCol = vec3(1.0, 0.82, 0.44);
    uSat = 1.36;
  } else if (uSeason >= 2.5) {
    // Crimson-Magenta-Violet Revelation Climax (High-chroma, luminous, never muddy!)
    L = normalize(vec3(-0.32, 0.64, 0.70));
    uLitCol = vec3(1.18, 0.76, 0.92);
    uShadeCol = vec3(0.38, 0.28, 0.58);
    uShadeLift = vec3(0.08, 0.03, 0.14);
    uRimCol = vec3(1.0, 0.48, 0.68);
    uSat = 1.35;
  }

  // Boost base albedo chroma (shade.ts uSat)
  float luma = dot(base, vec3(0.2126, 0.7152, 0.0722));
  vec3 alb = max(mix(vec3(luma), base, uSat), 0.0);

  float ndl = max(dot(N, L), 0.0);
  float sunTerm = smoothstep(0.05, 0.28, ndl);
  float skyK = mix(0.84, 1.0, 0.5 + 0.5 * N.y);
  vec3 lit = uLitCol * mix(1.0, ndl, 0.32);

  vec3 H = normalize(L + V);
  float specK = (mat == 8 || mat >= 10) ? 0.78 : 0.22;
  float spec = pow(max(dot(N, H), 0.0), 22.0) * specK * sunTerm;
  float facing = max(dot(N, V), 0.0);
  float rim = pow(clamp(1.0 - facing, 0.0, 1.0), 2.5) * 0.34;

  vec3 col = alb * (mix(uShadeCol, lit, sunTerm) * skyK) + uShadeLift * (1.0 - sunTerm) + vec3(1.0, 0.95, 0.82) * spec + uRimCol * rim;

  // Warm golden lantern spill on the village plaza & cottage porch
  if (vWorldPos.y < 50.0) {
    float dPorch = length(vWorldPos - vec3(0.0, 2.8, 23.2));
    col += alb * vec3(1.0, 0.76, 0.36) * clamp(1.0 / (1.0 + dPorch * dPorch * 0.035), 0.0, 1.0) * 0.48;
  } else {
    // Upstairs Bedroom: Warm bedside candle glow + moonlight window shaft on floorboards
    float dCandle = length(vWorldPos - vec3(1.55, 101.6, 18.7));
    col += alb * vec3(1.0, 0.78, 0.38) * clamp(1.0 / (1.0 + dCandle * dCandle * 0.08), 0.0, 1.0) * 0.55;
    // Diagonal window light rectangle on the bedroom plank floor ("The Window That Breaks Japan's..." look!)
    if (abs(vWorldPos.x) < 1.35 && vWorldPos.z > 16.5 && vWorldPos.z < 21.8 && vWorldPos.y < 100.2) {
      vec3 shaftCol = (uSeason > 2.5) ? vec3(0.95, 0.38, 0.58) : vec3(0.58, 0.82, 1.15);
      col += shaftCol * 0.28;
    }
  }

  // Horizon Aerial Perspective Fog (depth.md)
  float dist = -vViewPos.z;
  if (vWorldPos.y < 50.0) {
    float fogF = smoothstep(32.0, 125.0, dist);
    vec3 fogCol = (uSeason < 0.5) ? vec3(0.76, 0.86, 0.98) :
                  (uSeason < 1.5) ? vec3(0.42, 0.36, 0.64) :
                  (uSeason < 2.5) ? vec3(0.92, 0.64, 0.54) : vec3(0.58, 0.26, 0.48);
    col = mix(col, fogCol, fogF * 0.72);
  }

  outColor = vec4(col, 1.0);
  outGeom = vec4(N * 0.5 + 0.5, clamp(dist / 130.0, 0.0, 1.0));
}`;

const VS_POST = `#version 300 es
precision highp float;
layout(location=0) in vec2 aPos;
out vec2 vUv;
void main() {
  vUv = aPos * 0.5 + 0.5;
  gl_Position = vec4(aPos, 0.0, 1.0);
}`;

const FS_POST = `#version 300 es
precision highp float;
in vec2 vUv;
uniform sampler2D uColTex;
uniform sampler2D uGeomTex;
uniform vec2 uRes;
uniform float uFocusDepth;
uniform float uSeason;
uniform float uTime;
out vec4 fragColor;

// Luminous Multi-Stop Sky Gradient + Glowing Sun/Moon Disc (lights.ts LOOK)
vec3 sampleSky(vec2 uv) {
  vec3 c0, c1, c2, c3;
  vec2 sunUv = vec2(0.72, 0.74);
  vec3 sunDiscCol = vec3(1.0, 0.94, 0.78);

  if (uSeason < 0.5) {
    // Bright Sun-Kissed Day (#e6f2ff -> #9cbfea -> #5294e8 -> #1e6be6)
    c0 = vec3(0.90, 0.95, 1.00);
    c1 = vec3(0.61, 0.75, 0.92);
    c2 = vec3(0.32, 0.58, 0.91);
    c3 = vec3(0.12, 0.42, 0.90);
  } else if (uSeason < 1.5) {
    // Luminous Twilight / Whisper Night ("What the Grave Bell Really Meant" violet-amber-indigo sky!)
    c0 = vec3(0.92, 0.62, 0.54);
    c1 = vec3(0.68, 0.42, 0.68);
    c2 = vec3(0.36, 0.28, 0.58);
    c3 = vec3(0.18, 0.15, 0.38);
    sunUv = vec2(0.76, 0.78);
    sunDiscCol = vec3(0.95, 0.92, 1.0);
  } else if (uSeason < 2.5) {
    // Blazing Golden Sunset Bell (#ffd08a -> #f7ae78 -> #e8886c -> #5a3f82)
    c0 = vec3(1.00, 0.82, 0.54);
    c1 = vec3(0.97, 0.62, 0.46);
    c2 = vec3(0.78, 0.42, 0.58);
    c3 = vec3(0.35, 0.25, 0.52);
    sunUv = vec2(0.28, 0.66);
    sunDiscCol = vec3(1.0, 0.88, 0.62);
  } else {
    // Crimson-Magenta-Violet Revelation Sky
    c0 = vec3(0.94, 0.44, 0.56);
    c1 = vec3(0.72, 0.26, 0.52);
    c2 = vec3(0.44, 0.16, 0.44);
    c3 = vec3(0.22, 0.09, 0.30);
    sunUv = vec2(0.74, 0.78);
    sunDiscCol = vec3(1.0, 0.45, 0.62);
  }

  vec3 sky = mix(c0, c1, smoothstep(0.0, 0.38, uv.y));
  sky = mix(sky, c2, smoothstep(0.35, 0.72, uv.y));
  sky = mix(sky, c3, smoothstep(0.68, 1.0, uv.y));

  // Glowing Sun / Full Moon Disc + Exponential Atmospheric Bloom Halo
  float dSun = length((uv - sunUv) * vec2(uRes.x / uRes.y, 1.0));
  float disc = 1.0 - smoothstep(0.055, 0.068, dSun);
  float halo = exp(-dSun * 6.5) * 0.48;
  sky += sunDiscCol * (disc * 0.85 + halo);
  return sky;
}

// Constant-Screen-Width #030303 Black Ink Outlines (ink.ts)
float sampleInkAt(vec2 uv) {
  vec4 gC = texture(uGeomTex, uv);
  if (gC.a >= 0.992) return 0.0;
  float wPx = mix(2.2, 1.25, clamp(gC.a * 1.4, 0.0, 1.0));
  vec2 stepUv = (wPx * 0.5) / uRes;

  vec4 gL = texture(uGeomTex, uv - vec2(stepUv.x, 0.0));
  vec4 gR = texture(uGeomTex, uv + vec2(stepUv.x, 0.0));
  vec4 gD = texture(uGeomTex, uv - vec2(0.0, stepUv.y));
  vec4 gU = texture(uGeomTex, uv + vec2(0.0, stepUv.y));

  float dEdge = abs(gL.a - gR.a) + abs(gD.a - gU.a);
  vec3 nDiff = abs(gL.rgb - gR.rgb) + abs(gD.rgb - gU.rgb);
  float nEdge = (nDiff.r + nDiff.g + nDiff.b) * 0.58;
  return clamp(smoothstep(0.018, 0.052, dEdge * 1.55) + smoothstep(0.28, 0.58, nEdge), 0.0, 1.0);
}

void main() {
  vec4 gC = texture(uGeomTex, vUv);
  vec3 skyHere = sampleSky(vUv);
  vec3 col;
  if (gC.a >= 0.992) {
    col = skyHere;
  } else {
    // 4-tap Vogel-disk Bokeh Depth-of-Field (lensblur.ts)
    float coc = clamp(abs(gC.a - uFocusDepth) * 1.85, 0.0, 0.65);
    vec2 radius = (coc * 2.2) / uRes;
    vec3 acc = texture(uColTex, vUv).rgb * 2.0;
    float wSum = 2.0;
    for (int i = 0; i < 4; i++) {
      float fi = float(i);
      float theta = fi * 2.39996323;
      vec2 off = vec2(cos(theta), sin(theta)) * radius;
      vec4 sG = texture(uGeomTex, vUv + off);
      vec3 sC = (sG.a >= 0.992) ? skyHere : texture(uColTex, vUv + off).rgb;
      acc += sC;
      wSum += 1.0;
    }
    col = acc / wSum;
  }

  // 4-tap Wide Soft Emissive Mipmap Bloom Halo around glowing windows, lanterns & sky horizon
  vec3 bloom = vec3(0.0);
  for (int i = 0; i < 4; i++) {
    float fi = float(i);
    float theta = fi * 1.5707963;
    vec2 bOff = vec2(cos(theta), sin(theta)) * (4.5 / uRes);
    vec4 bG = texture(uGeomTex, vUv + bOff);
    vec3 bC = (bG.a >= 0.992) ? skyHere : texture(uColTex, vUv + bOff).rgb;
    float lum = dot(bC, vec3(0.2126, 0.7152, 0.0722));
    bloom += bC * smoothstep(0.68, 1.25, lum);
  }
  col += (bloom * 0.25) * 0.42;

  // Composite Constant-Width #030303 Black Ink Outlines (ink.ts DEF_INK)
  float ink = sampleInkAt(vUv);
  col = mix(col, vec3(0.04, 0.03, 0.07), ink * 0.88);

  // Soft-shoulder highlight rolloff (shade.ts neutral) + Monotone S-Curve Contrast (grade.ts)
  col = col / (1.0 + col * 0.28);
  col = clamp(col * 1.18, 0.0, 1.0);
  vec3 sCurve = col * col * (3.0 - 2.0 * col);
  col = mix(col, sCurve, 0.24);

  float y = dot(col, vec3(0.2126, 0.7152, 0.0722));
  col = clamp(vec3(y) + 1.32 * (col - vec3(y)), 0.0, 1.0);

  // Subtle Elliptical Vignette (gradeVig = [0.14, 0.45])
  vec2 p = vUv * 2.0 - 1.0;
  float r = length(p) * 0.7071;
  col *= 1.0 - 0.14 * smoothstep(0.45, 1.0, r);

  fragColor = vec4(col, 1.0);
}`;

function compileShader(type, src) {
  const s = gl.createShader(type);
  gl.shaderSource(s, src);
  gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(s));
  return s;
}
function createProgram(vsSrc, fsSrc) {
  const p = gl.createProgram();
  gl.attachShader(p, compileShader(gl.VERTEX_SHADER, vsSrc));
  gl.attachShader(p, compileShader(gl.FRAGMENT_SHADER, fsSrc));
  gl.linkProgram(p);
  return p;
}

const sceneProg = createProgram(VS_SCENE, FS_SCENE);
const postProg = createProgram(VS_POST, FS_POST);

const fbo = gl.createFramebuffer();
gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
function makeTex() {
  const t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, GL_W, GL_H, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  return t;
}
const colTex = makeTex();
const geomTex = makeTex();
gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, colTex, 0);
gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, geomTex, 0);
const depthRbo = gl.createRenderbuffer();
gl.bindRenderbuffer(gl.RENDERBUFFER, depthRbo);
gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, GL_W, GL_H);
gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, depthRbo);
gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]);
gl.bindFramebuffer(gl.FRAMEBUFFER, null);

const quadVAO = gl.createVertexArray();
gl.bindVertexArray(quadVAO);
const quadVBO = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, quadVBO);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, -1,1, 1,-1, 1,1]), gl.STATIC_DRAW);
gl.enableVertexAttribArray(0);
gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

// ============================================================================
// 3. RICH 3D ARCHITECTURAL & INTERIOR SET BUILDER (build.ts + world.ts)
//    - Exterior Fairy Kingdom Square (y = 0m): Cobblestone plaza, stone curbs,
//      flower boxes, shutters, arched doorways with 3 animated 3D brass locks,
//      wrought-iron lanterns, Stone Bell Tower, Queen Blossom's Crystal Castle,
//      wooden fences, barrels/crates, and multi-lobe 3D trees & bushes.
//    - Upstairs Bedroom Set (y = 100m): Ochre plank floorboards, wainscoted
//      plaster walls, timber ceiling beams, paned window with 3D pleated
//      crimson velvet curtains & brass rod, 3D bed with quilt/pillow, 3D oak
//      table with glowing candle, 3D bookshelf, and woven rug.
// ============================================================================
const verts = [];
function pushTri(p1, p2, p3, col, mat, customNorm = null) {
  let nx, ny, nz;
  if (customNorm) {
    [nx, ny, nz] = customNorm;
  } else {
    const ux = p2[0] - p1[0], uy = p2[1] - p1[1], uz = p2[2] - p1[2];
    const vx = p3[0] - p1[0], vy = p3[1] - p1[1], vz = p3[2] - p1[2];
    nx = uy * vz - uz * vy; ny = uz * vx - ux * vz; nz = ux * vy - uy * vx;
    const len = Math.hypot(nx, ny, nz) || 1;
    nx /= len; ny /= len; nz /= len;
  }
  for (const p of [p1, p2, p3]) {
    verts.push(p[0], p[1], p[2], nx, ny, nz, col[0], col[1], col[2], mat);
  }
}

function addBox(cx, cy, cz, sx, sy, sz, col, mat) {
  const x0 = cx - sx/2, x1 = cx + sx/2, y0 = cy - sy/2, y1 = cy + sy/2, z0 = cz - sz/2, z1 = cz + sz/2;
  const faces = [
    [[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1],[0,0,1]],
    [[x1,y0,z0],[x0,y0,z0],[x0,y1,z0],[x1,y1,z0],[0,0,-1]],
    [[x0,y1,z1],[x1,y1,z1],[x1,y1,z0],[x0,y1,z0],[0,1,0]],
    [[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[0,-1,0]],
    [[x1,y0,z1],[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],[1,0,0]],
    [[x0,y0,z0],[x0,y0,z1],[x0,y1,z1],[x0,y1,z0],[-1,0,0]],
  ];
  for (const [a,b,c,d,n] of faces) {
    pushTri(a, b, c, col, mat, n);
    pushTri(a, c, d, col, mat, n);
  }
}

function addCylinder(cx, y0, cz, rBot, rTop, h, segs, col, mat) {
  const y1 = y0 + h;
  for (let i = 0; i < segs; i++) {
    const a0 = (i / segs) * Math.PI * 2, a1 = ((i + 1) / segs) * Math.PI * 2;
    const c0 = Math.cos(a0), s0 = Math.sin(a0), c1 = Math.cos(a1), s1 = Math.sin(a1);
    const p00 = [cx + c0 * rBot, y0, cz + s0 * rBot], p10 = [cx + c1 * rBot, y0, cz + s1 * rBot];
    const p11 = [cx + c1 * rTop, y1, cz + s1 * rTop], p01 = [cx + c0 * rTop, y1, cz + s0 * rTop];
    pushTri(p00, p11, p10, col, mat);
    pushTri(p00, p01, p11, col, mat);
    if (rTop > 0.01) pushTri([cx, y1, cz], p01, p11, col, mat, [0, 1, 0]);
  }
}

function addPitchedRoof(cx, y0, cz, sx, sy, sz, col, mat) {
  const x0 = cx - sx/2, x1 = cx + sx/2, z0 = cz - sz/2, z1 = cz + sz/2, y1 = y0 + sy;
  pushTri([x0, y0, z1], [x1, y0, z1], [cx, y1, z1], col, mat);
  pushTri([x1, y0, z0], [x0, y0, z0], [cx, y1, z0], col, mat);
  pushTri([x0, y0, z0], [x0, y0, z1], [cx, y1, z1], col, mat);
  pushTri([x0, y0, z0], [cx, y1, z1], [cx, y1, z0], col, mat);
  pushTri([x1, y0, z1], [x1, y0, z0], [cx, y1, z0], col, mat);
  pushTri([x1, y0, z1], [cx, y1, z0], [cx, y1, z1], col, mat);
}

function addCottage(cx, cz, sx, sy, sz, wallCol, roofCol, isHero = false) {
  // Ashlar stone foundation plinth + front stone steps
  addBox(cx, 0.5, cz, sx + 0.4, 1.0, sz + 0.4, [0.76, 0.72, 0.66], 0);
  const zFace = cz + sz/2;
  addBox(cx, 0.25, zFace + 0.45, 2.2, 0.5, 0.7, [0.74, 0.70, 0.64], 0);

  // Cream plaster walls (Mat 3)
  addBox(cx, 1.0 + sy/2, cz, sx, sy, sz, wallCol, 3);

  // Carved walnut timber framing (Mat 4)
  const timberCol = [0.38, 0.22, 0.13];
  for (const dx of [-sx/2, -sx*0.22, sx*0.22, sx/2]) {
    addBox(cx + dx, 1.0 + sy/2, zFace + 0.06, 0.22, sy, 0.16, timberCol, 4);
  }
  addBox(cx, 1.0 + sy * 0.48, zFace + 0.06, sx + 0.24, 0.26, 0.18, timberCol, 4);
  addBox(cx, 1.0 + sy * 0.96, zFace + 0.06, sx + 0.24, 0.26, 0.18, timberCol, 4);

  // Scalloped shingle roof (Mat 7) + stone chimney
  addPitchedRoof(cx, 1.0 + sy, cz, sx + 1.0, sy * 0.54, sz + 1.0, roofCol, 7);
  addBox(cx + sx * 0.30, 1.0 + sy + sy * 0.36, cz - sz * 0.15, 0.85, 2.4, 0.85, [0.74, 0.66, 0.60], 0);

  // Heavy Oak Plank Front Door (Mat 4) recessed in a carved Stone Archway (Mat 0)
  addBox(cx - 0.92, 2.15, zFace + 0.12, 0.28, 2.5, 0.28, [0.78, 0.74, 0.68], 0);
  addBox(cx + 0.92, 2.15, zFace + 0.12, 0.28, 2.5, 0.28, [0.78, 0.74, 0.68], 0);
  addBox(cx, 3.45, zFace + 0.12, 2.15, 0.32, 0.30, [0.78, 0.74, 0.68], 0);
  addBox(cx, 2.10, zFace + 0.08, 1.56, 2.4, 0.16, [0.72, 0.44, 0.22], 4);

  // Three 3D Brass Deadbolts on the Door! (Hero cottage uses animated Mat 10, 11, 12)
  const lockYs = [2.65, 2.10, 1.55];
  for (let i = 0; i < 3; i++) {
    const ly = lockYs[i];
    // Iron lock mounting plate on oak door
    addBox(cx + 0.42, ly, zFace + 0.18, 0.46, 0.22, 0.06, [0.32, 0.34, 0.38], 0);
    // Brass receiver keeper on right stone jamb
    addBox(cx + 0.88, ly, zFace + 0.20, 0.22, 0.22, 0.10, [0.85, 0.65, 0.18], 8);
    // Sliding 3D Brass Deadbolt bar
    const lMat = isHero ? (10 + i) : 8;
    const baseBoltX = isHero ? (cx + 0.42) : (cx + 0.66);
    addBox(baseBoltX, ly, zFace + 0.22, 0.44, 0.11, 0.08, [0.98, 0.82, 0.24], lMat);
  }

  // Ground-floor glowing windows + wooden shutters + flower boxes
  for (const wx of [-sx * 0.32, sx * 0.32]) {
    addBox(cx + wx, 2.35, zFace + 0.08, 1.18, 1.32, 0.14, [1.0, 0.88, 0.52], 5);
    addBox(cx + wx, 2.35, zFace + 0.12, 1.24, 0.10, 0.14, timberCol, 4);
    addBox(cx + wx, 2.35, zFace + 0.12, 0.10, 1.38, 0.14, timberCol, 4);
    // Painted teal/green wooden shutters & flower box
    addBox(cx + wx - 0.74, 2.35, zFace + 0.11, 0.26, 1.34, 0.10, [0.22, 0.52, 0.48], 4);
    addBox(cx + wx + 0.74, 2.35, zFace + 0.11, 0.26, 1.34, 0.10, [0.22, 0.52, 0.48], 4);
    addBox(cx + wx, 1.56, zFace + 0.20, 1.36, 0.26, 0.28, [0.58, 0.34, 0.18], 4);
    addBox(cx + wx, 1.74, zFace + 0.20, 1.28, 0.22, 0.24, [0.42, 0.76, 0.34], 1);
  }

  // Upstairs 2nd-story bedroom window (at y = 5.15m) with shutters & gable trim
  addBox(cx, 5.15, zFace + 0.08, 1.62, 1.52, 0.14, [1.0, 0.88, 0.52], 5);
  addBox(cx, 5.15, zFace + 0.12, 1.70, 0.10, 0.14, timberCol, 4);
  addBox(cx, 5.15, zFace + 0.12, 0.10, 1.58, 0.14, timberCol, 4);
  addBox(cx - 0.98, 5.15, zFace + 0.11, 0.30, 1.52, 0.10, [0.68, 0.22, 0.32], 4);
  addBox(cx + 0.98, 5.15, zFace + 0.11, 0.30, 1.52, 0.10, [0.68, 0.22, 0.32], 4);
}

function addLushTree(cx, cz, sc = 1.0, blossom = false) {
  addCylinder(cx, 0, cz, 0.42 * sc, 0.26 * sc, 3.0 * sc, 8, [0.54, 0.34, 0.20], 4);
  const c1 = blossom ? [0.92, 0.54, 0.74] : [0.42, 0.74, 0.30];
  const c2 = blossom ? [0.96, 0.68, 0.84] : [0.52, 0.82, 0.36];
  // Multi-lobe volumetric canopy spheres/cones
  addCylinder(cx, 2.3 * sc, cz, 2.15 * sc, 0.8 * sc, 2.6 * sc, 9, c1, 1);
  addCylinder(cx - 0.6*sc, 3.6 * sc, cz + 0.4*sc, 1.65 * sc, 0.4 * sc, 2.3 * sc, 9, c2, 1);
  addCylinder(cx + 0.5*sc, 4.4 * sc, cz - 0.3*sc, 1.45 * sc, 0.15 * sc, 2.2 * sc, 9, c1, 1);
}

// --- 1. EXTERIOR FAIRY KINGDOM VILLAGE SQUARE (y = 0m) ---
// Lush green meadow ground + Staggered Cobblestone Plaza & Main Street + Stone Curbs
addBox(0, -0.2, 0, 180, 0.4, 180, [0.46, 0.74, 0.32], 1);
addBox(0, 0.03, 8, 18.5, 0.08, 86, [0.78, 0.70, 0.58], 2);
addBox(0, 0.04, 27, 32.0, 0.08, 22, [0.80, 0.72, 0.60], 2);
// Raised stone sidewalk curbs & wooden picket fences
for (const sx of [-9.6, 9.6]) {
  addBox(sx, 0.18, 2, 0.8, 0.32, 42, [0.76, 0.72, 0.66], 0);
}

// Hero Cottage at (0, 0, 18.0), front facade at z = 22.5
addCottage(0, 18.0, 7.8, 5.8, 9.0, [0.85, 0.77, 0.65], [0.72, 0.26, 0.36], true);
// Wooden barrels & crates beside cottage porch (like reference set dressing!)
addCylinder(-3.2, 0.08, 23.3, 0.42, 0.42, 0.95, 8, [0.76, 0.48, 0.24], 4);
addCylinder(-2.3, 0.08, 23.5, 0.38, 0.38, 0.85, 8, [0.72, 0.44, 0.22], 4);

// Neighboring Fairy Kingdom Cottages lining the plaza
addCottage(-11.2, 20.5, 6.6, 5.4, 7.8, [0.94, 0.88, 0.80], [0.28, 0.48, 0.72], false);
addCottage(11.2, 20.5, 6.6, 5.4, 7.8, [0.95, 0.89, 0.78], [0.76, 0.34, 0.28], false);
addCottage(-13.2, 7.5, 6.4, 5.2, 7.4, [0.90, 0.92, 0.86], [0.34, 0.58, 0.52], false);
addCottage(13.2, 7.5, 6.4, 5.2, 7.4, [0.94, 0.86, 0.88], [0.58, 0.32, 0.64], false);

// The 3D Stone Evening Bell Tower at (-9.5, 0, -14.0)
addBox(-9.5, 7.5, -14.0, 4.6, 15.0, 4.6, [0.82, 0.76, 0.68], 0);
addBox(-9.5, 15.1, -14.0, 5.0, 0.45, 5.0, [0.74, 0.68, 0.60], 0);
for (const [px, pz] of [[-1.8,-1.8],[1.8,-1.8],[-1.8,1.8],[1.8,1.8]]) {
  addBox(-9.5 + px, 17.6, -14.0 + pz, 0.82, 4.8, 0.82, [0.78, 0.72, 0.64], 0);
}
addPitchedRoof(-9.5, 20.0, -14.0, 5.6, 5.0, 5.6, [0.34, 0.46, 0.74], 7);
// Swinging 3D Bronze Bell (Mat 8) inside belfry arch
addCylinder(-9.5, 16.7, -14.0, 1.32, 0.58, 1.95, 12, [0.98, 0.78, 0.26], 8);
addBox(-9.5, 18.8, -14.0, 0.42, 0.70, 0.42, [0.52, 0.34, 0.18], 4);

// Queen Blossom's Grand Fairy Castle at (0, 0, -52)
addBox(0, 8.5, -52.0, 19.0, 17.0, 12.0, [0.90, 0.86, 0.94], 0);
for (const [tx, tz, th, r] of [[-8.8,-47,23,2.3],[8.8,-47,23,2.3],[0,-52,29,3.2],[-5.8,-56,25,2.1],[5.8,-56,25,2.1]]) {
  addCylinder(tx, 0, tz, r, r * 0.92, th, 10, [0.92, 0.88, 0.96], 0);
  addCylinder(tx, th, tz, r * 1.22, 0.08, 8.0, 10, [0.64, 0.84, 1.0], 6);
}
for (const wx of [-5.2, 0.0, 5.2]) {
  addBox(wx, 11.5, -45.9, 1.5, 3.0, 0.2, [1.0, 0.88, 0.52], 5);
}

// Lush Trees, Fairy Blossom Trees & Glowing Mushrooms framing the village & forest
for (let i = 0; i < 44; i++) {
  const side = (i % 2 === 0) ? -1 : 1;
  const x = side * (16.5 + (i * 6.7) % 26.0);
  const z = -38.0 + ((i * 11.3) % 74.0);
  addLushTree(x, z, 0.9 + (i % 4) * 0.22, (i % 5 === 0));
  if (i % 3 === 0) {
    addCylinder(x - side * 2.0, 0, z + 1.2, 0.16, 0.12, 0.68, 6, [0.94, 0.90, 0.82], 0);
    addCylinder(x - side * 2.0, 0.62, z + 1.2, 0.52, 0.08, 0.42, 8, [0.42, 0.92, 0.98], 6);
  }
}

// Ornate Wrought-Iron Street Lanterns along the Cobblestone Square
for (const lz of [14.0, 24.5, 34.0]) {
  for (const lx of [-6.0, 6.0]) {
    addCylinder(lx, 0, lz, 0.16, 0.11, 3.6, 6, [0.22, 0.24, 0.30], 0);
    addBox(lx, 3.8, lz, 0.58, 0.68, 0.58, [1.0, 0.88, 0.48], 5);
    addPitchedRoof(lx, 4.14, lz, 0.72, 0.32, 0.72, [0.22, 0.24, 0.30], 0);
  }
}

// --- 2. UPSTAIRS BEDROOM 3D FILM SET AT (y = 100m, z = 16..26m) ---
// Warm Ochre-Walnut Plank Floor (Mat 4: planksHD!) + Woven Crimson-Gold Rug
addBox(0, 99.85, 21.0, 12.0, 0.3, 11.0, [0.84, 0.56, 0.28], 4);
addBox(0.2, 100.02, 20.6, 3.6, 0.04, 2.8, [0.72, 0.22, 0.34], 7);

// Wainscoted Cream Plaster Walls (Mat 3) + Wooden Baseboards & Ceiling Beams (Mat 4)
addBox(-3.6, 103.2, 16.0, 4.8, 6.4, 0.35, [0.94, 0.89, 0.80], 3);
addBox(3.6, 103.2, 16.0, 4.8, 6.4, 0.35, [0.94, 0.89, 0.80], 3);
addBox(0.0, 100.65, 16.0, 2.6, 1.5, 0.35, [0.94, 0.89, 0.80], 3);
addBox(0.0, 105.1, 16.0, 2.6, 2.2, 0.35, [0.94, 0.89, 0.80], 3);
addBox(0.0, 100.45, 16.18, 11.6, 0.9, 0.08, [0.68, 0.42, 0.22], 4); // Wainscot trim
addBox(-5.8, 103.2, 21.0, 0.35, 6.4, 11.0, [0.92, 0.86, 0.78], 3);
addBox(5.8, 103.2, 21.0, 0.35, 6.4, 11.0, [0.92, 0.86, 0.78], 3);

// Paned Bedroom Window at (0, 102.7, 16.0) + Brass Curtain Rod + Animated 3D Velvet Curtains (Mat 9)
addBox(0.0, 102.7, 15.65, 2.55, 2.75, 0.10, [0.42, 0.58, 0.92], 5);
addBox(0.0, 102.7, 16.10, 2.45, 0.12, 0.14, [0.42, 0.24, 0.14], 4);
addBox(0.0, 102.7, 16.10, 0.12, 2.65, 0.14, [0.42, 0.24, 0.14], 4);
// Brass Curtain Rod above window
addBox(0.0, 104.22, 16.28, 3.6, 0.12, 0.12, [0.96, 0.78, 0.24], 8);
// Left & Right 3D Pleated Crimson Velvet Curtains (Mat 9 - slides shut via uCurtainClose!)
addBox(-0.88, 102.65, 16.24, 1.54, 3.05, 0.14, [0.78, 0.14, 0.28], 9);
addBox(0.88, 102.65, 16.24, 1.54, 3.05, 0.14, [0.78, 0.14, 0.28], 9);

// 3D Wooden Bed on Left (-2.5, 100.0, 19.3) with high crawlspace underneath
addBox(-2.5, 100.78, 19.3, 2.5, 0.30, 3.4, [0.68, 0.42, 0.22], 4);
addBox(-2.5, 101.08, 19.3, 2.35, 0.34, 3.2, [0.96, 0.94, 0.90], 3);
addBox(-2.5, 101.14, 19.8, 2.38, 0.36, 2.1, [0.32, 0.56, 0.82], 7);
addBox(-2.5, 101.35, 18.05, 1.5, 0.24, 0.65, [0.98, 0.96, 0.92], 3);
addBox(-2.5, 101.55, 17.65, 2.5, 1.6, 0.24, [0.62, 0.38, 0.18], 4);
for (const [lx, lz] of [[-3.65,17.75],[-1.35,17.75],[-3.65,20.85],[-1.35,20.85]]) {
  addBox(lx, 100.45, lz, 0.22, 0.90, 0.22, [0.58, 0.34, 0.16], 4);
}

// 3D Oak Side Table at (1.55, 100.0, 18.7) + Glowing Bedside Lantern
addBox(1.55, 101.12, 18.7, 1.38, 0.16, 1.18, [0.78, 0.48, 0.24], 4);
for (const [tx, tz] of [[1.0,18.25],[2.1,18.25],[1.0,19.15],[2.1,19.15]]) {
  addBox(tx, 100.55, tz, 0.15, 1.10, 0.15, [0.68, 0.40, 0.20], 4);
}
addBox(1.88, 101.42, 18.55, 0.28, 0.44, 0.28, [1.0, 0.88, 0.48], 5);

// 3D Wooden Bookshelf & Framed Picture on Right Bedroom Wall
addBox(3.4, 101.6, 16.45, 1.8, 3.2, 0.55, [0.68, 0.42, 0.22], 4);
addBox(-2.5, 103.1, 16.20, 1.3, 1.0, 0.08, [0.85, 0.68, 0.24], 8);

const worldVAO = gl.createVertexArray();
gl.bindVertexArray(worldVAO);
const worldVBO = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, worldVBO);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(verts), gl.STATIC_DRAW);
const stride = 10 * 4;
gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, stride, 0);
gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, stride, 12);
gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 3, gl.FLOAT, false, stride, 24);
gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 1, gl.FLOAT, false, stride, 36);
const worldVertCount = verts.length / 10;

// ============================================================================
// 4. 3D CAMERA MATRICES & WORLD RENDERER
// ============================================================================
function mat4Perspective(fovRad, aspect, near, far) {
  const f = 1.0 / Math.tan(fovRad / 2), nf = 1 / (near - far);
  return new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,(2*far*near)*nf,0]);
}
function mat4LookAt(eye, target, up = [0, 1, 0]) {
  let zx = eye[0]-target[0], zy = eye[1]-target[1], zz = eye[2]-target[2];
  let len = Math.hypot(zx, zy, zz) || 1; zx /= len; zy /= len; zz /= len;
  let xx = up[1]*zz - up[2]*zy, xy = up[2]*zx - up[0]*zz, xz = up[0]*zy - up[1]*zx;
  len = Math.hypot(xx, xy, xz) || 1; xx /= len; xy /= len; xz /= len;
  const yx = zy*xz - zz*xy, yy = zz*xx - zx*xz, yz = zx*xy - zy*xx;
  return new Float32Array([
    xx, yx, zx, 0,  xy, yy, zy, 0,  xz, yz, zz, 0,
    -(xx*eye[0]+xy*eye[1]+xz*eye[2]), -(yx*eye[0]+yy*eye[1]+yz*eye[2]), -(zx*eye[0]+zy*eye[1]+zz*eye[2]), 1
  ]);
}
function project3D(wx, wy, wz, view, proj) {
  const vx = view[0]*wx + view[4]*wy + view[8]*wz + view[12];
  const vy = view[1]*wx + view[5]*wy + view[9]*wz + view[13];
  const vz = view[2]*wx + view[6]*wy + view[10]*wz + view[14];
  if (vz > -0.25) return null;
  const cx = proj[0]*vx + proj[4]*vy + proj[8]*vz + proj[12];
  const cy = proj[1]*vx + proj[5]*vy + proj[9]*vz + proj[13];
  const cw = -vz;
  return {
    x: ((cx / cw) * 0.5 + 0.5) * W,
    y: (1.0 - ((cy / cw) * 0.5 + 0.5)) * H,
    depth: cw,
    scale: (H * 0.92) / cw
  };
}

function render3DWorld(camEye, camTarget, fovDeg, season, timeSec, bellAngle = 0, curtainClose = 0, lockSlide = [0,0,0]) {
  const proj = mat4Perspective(rad(fovDeg), W / H, 0.4, 145.0);
  const view = mat4LookAt(camEye, camTarget);
  const focusDist = clamp(Math.hypot(camEye[0]-camTarget[0], camEye[1]-camTarget[1], camEye[2]-camTarget[2]) / 130.0, 0.04, 0.85);

  gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
  gl.viewport(0, 0, GL_W, GL_H);
  gl.enable(gl.DEPTH_TEST);
  gl.clearColor(0, 0, 0, 1);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.clearBufferfv(gl.COLOR, 1, new Float32Array([0.5, 0.5, 1.0, 1.0]));

  gl.useProgram(sceneProg);
  gl.uniformMatrix4fv(gl.getUniformLocation(sceneProg, 'uProj'), false, proj);
  gl.uniformMatrix4fv(gl.getUniformLocation(sceneProg, 'uView'), false, view);
  gl.uniform3fv(gl.getUniformLocation(sceneProg, 'uCamPos'), camEye);
  gl.uniform1f(gl.getUniformLocation(sceneProg, 'uTime'), timeSec);
  gl.uniform1f(gl.getUniformLocation(sceneProg, 'uSeason'), season);
  gl.uniform1f(gl.getUniformLocation(sceneProg, 'uBellAngle'), bellAngle);
  gl.uniform1f(gl.getUniformLocation(sceneProg, 'uCurtainClose'), curtainClose);
  gl.uniform3fv(gl.getUniformLocation(sceneProg, 'uLockSlide'), lockSlide);

  gl.bindVertexArray(worldVAO);
  gl.drawArrays(gl.TRIANGLES, 0, worldVertCount);

  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.viewport(0, 0, GL_W, GL_H);
  gl.disable(gl.DEPTH_TEST);
  gl.useProgram(postProg);

  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, colTex);
  gl.uniform1i(gl.getUniformLocation(postProg, 'uColTex'), 0);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, geomTex);
  gl.uniform1i(gl.getUniformLocation(postProg, 'uGeomTex'), 1);

  gl.uniform2f(gl.getUniformLocation(postProg, 'uRes'), GL_W, GL_H);
  gl.uniform1f(gl.getUniformLocation(postProg, 'uFocusDepth'), focusDist);
  gl.uniform1f(gl.getUniformLocation(postProg, 'uSeason'), season);
  gl.uniform1f(gl.getUniformLocation(postProg, 'uTime'), timeSec);

  gl.bindVertexArray(quadVAO);
  gl.drawArrays(gl.TRIANGLES, 0, 6);

  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(glCanvas, 0, 0, W, H);
  return { view, proj };
}

// ============================================================================
// 5. EXACT REFERENCE TOON.TS CHARACTER & PROP ENGINE (@RicksClips3000 Style!)
//    - Superellipse Bean Heads (headBlob + blobPts: pointed crown 1.75 / jaw 2.3)
//    - Radial Crescent Skin Shading (Pen.shadedFill: #ffe2c2 -> #e0b494) + Golden Rim
//    - Variable-Width Plum-Black Ink Ring (Pen.inkRing #241726)
//    - Detailed Outfits (Pen.gradFill jackets, collars, lapels, brass buttons, belts,
//      hats, crowns, parted hair, shawls, fairy wings)
//    - Signature Oval Sclera Eyes (#ffffff) + Heavy Angled Eyebrows + Under-Eye Bags
//    - Signature Rounded/D-Mouths with #5a1e28 Interior, Crisp White Teeth Row
//      (with vertical tooth dividers!) & #e86e78 Tongue
//    - Straight 2-Bone IK Stick Limbs (solveIK) + Planted Boots & Ground Shadow
// ============================================================================
const INK = '#241726';
const SKIN = '#ffe2c2';
const SKIN_SHADE = '#dead8d';
const MOUTH_BG = '#5a1e28';
const TONGUE_COL = '#e86e78';

function headBlob(seed, a = 48, facing = 1) {
  return {
    a,
    b: a * (0.93 + 0.04 * (rnd(seed, 1) - 0.5)),
    nTop: 1.75 + 0.15 * (rnd(seed, 2) - 0.5),
    nBot: 2.30 + 0.15 * (rnd(seed, 3) - 0.5),
    egg: -0.12,
    asym: 0.05 * facing,
    rot: rad(4 * (rnd(seed, 7) - 0.5)),
    noise: 0.006,
    seed
  };
}

function blobPts(cx, cy, B, n = 48) {
  const ph0 = rnd(B.seed, 11) * Math.PI * 2;
  const ph1 = rnd(B.seed, 12) * Math.PI * 2;
  const pts = [];
  for (let i = 0; i < n; i++) {
    const t = (i / n) * Math.PI * 2, c = Math.cos(t), s = Math.sin(t);
    const e = 2 / (s < 0 ? B.nTop : B.nBot);
    let X = Math.sign(c) * Math.pow(Math.abs(c), e);
    const Y = Math.sign(s) * Math.pow(Math.abs(s), e);
    X *= (1 + B.egg * Y) * (1 + B.asym * Math.sign(X));
    const r = 1 + B.noise * (Math.cos(2 * t + ph0) + 0.6 * Math.cos(3 * t + ph1));
    const x = B.a * X * r, y = B.b * Y * r;
    pts.push([cx + x * Math.cos(B.rot) - y * Math.sin(B.rot), cy + x * Math.sin(B.rot) + y * Math.cos(B.rot)]);
  }
  return pts;
}

function drawShadedBlob(pts, cx, cy, R, baseCol, shadeCol, rimCol = 'rgba(255, 196, 110, 0.55)', inkW = 6.8, lightAngle = -2.2) {
  const gx = cx + Math.cos(lightAngle) * 0.42 * R;
  const gy = cy + Math.sin(lightAngle) * 0.42 * R;
  const gr = ctx.createRadialGradient(gx, gy, R * 0.1, cx, cy, R * 1.22);
  gr.addColorStop(0, baseCol);
  gr.addColorStop(0.72, baseCol);
  gr.addColorStop(1, shadeCol);

  ctx.beginPath();
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i];
    if (i) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]);
  }
  ctx.closePath();
  ctx.fillStyle = gr;
  ctx.fill();
  ctx.lineWidth = inkW;
  ctx.lineJoin = 'round';
  ctx.strokeStyle = INK;
  ctx.stroke();
}

function solveIK2(ax, ay, tx, ty, L1, L2, bendDir = 1) {
  let dx = tx - ax, dy = ty - ay;
  let d = Math.hypot(dx, dy);
  const maxR = (L1 + L2) * 0.995, minR = Math.abs(L1 - L2) + 0.01;
  if (d > maxR) { dx *= maxR / d; dy *= maxR / d; d = maxR; }
  if (d < minR) { dx *= minR / (d || 1); dy *= minR / (d || 1); d = minR; }
  const cosA = clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1);
  const ang = Math.atan2(dy, dx) + bendDir * Math.acos(cosA);
  return { jx: ax + Math.cos(ang) * L1, jy: ay + Math.sin(ang) * L1, ex: ax + dx, ey: ay + dy };
}

function drawStickLimb(ax, ay, jx, jy, ex, ey, w = 8.2) {
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.strokeStyle = INK;
  ctx.lineWidth = w;
  ctx.beginPath();
  ctx.moveTo(ax, ay);
  ctx.lineTo(jx, jy);
  ctx.lineTo(ex, ey);
  ctx.stroke();
  ctx.restore();
}

function fxBurst(x, y, r, spikes, fillCol, strokeCol = INK) {
  ctx.save();
  ctx.translate(x, y);
  ctx.beginPath();
  for (let i = 0; i < spikes * 2; i++) {
    const rad = (i % 2 === 0) ? r : r * 0.44;
    const ang = (i / (spikes * 2)) * Math.PI * 2;
    const px = Math.cos(ang) * rad, py = Math.sin(ang) * rad;
    if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
  }
  ctx.closePath();
  ctx.fillStyle = fillCol; ctx.fill();
  ctx.lineWidth = 4.5; ctx.strokeStyle = strokeCol; ctx.stroke();
  ctx.restore();
}

function fxRing(x, y, r, color, lineW = 5.5, alpha = 0.85) {
  if (r <= 1 || alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = clamp(alpha, 0, 1);
  ctx.strokeStyle = color;
  ctx.lineWidth = lineW;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();
}

function drawWhisperWaves(x, y, dir, timeSec, color = '#f59e0b', scale = 1.0) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(dir * scale, scale);
  for (let i = 0; i < 3; i++) {
    const phase = (timeSec * 2.4 + i * 0.33) % 1.0;
    const r = 22 + phase * 64;
    ctx.globalAlpha = (1.0 - phase) * 0.92;
    ctx.strokeStyle = color;
    ctx.lineWidth = 5.2 - phase * 2.2;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.arc(0, 0, r, -0.58, 0.58);
    ctx.stroke();
  }
  ctx.restore();
}

// Reference-style Parchment / Royal Charter Banner & Speech Callout (matches south_sea_bubble_short.mp4 & @RicksClips3000!)
function drawParchmentBanner(x, y, w, h, titleText, subText, accentCol = '#15803d', isAlert = false, alpha = 1.0) {
  if (alpha <= 0.02) return;
  ctx.save();
  ctx.globalAlpha = clamp(alpha, 0, 1);
  const x0 = x - w / 2, y0 = y - h / 2;

  // Drop shadow
  ctx.fillStyle = 'rgba(18, 12, 34, 0.42)';
  ctx.beginPath(); ctx.roundRect(x0 + 8, y0 + 10, w, h, 16); ctx.fill();

  // Warm parchment body (#fcf6e8 -> #f2e4c8 gradient) with gold/oak border
  const gr = ctx.createLinearGradient(x0, y0, x0, y0 + h);
  gr.addColorStop(0, '#fdf8ed');
  gr.addColorStop(1, '#efe0c2');
  ctx.fillStyle = gr;
  ctx.strokeStyle = '#b4833e';
  ctx.lineWidth = 5.5;
  ctx.beginPath(); ctx.roundRect(x0, y0, w, h, 16); ctx.fill(); ctx.stroke();

  // Header bar (Green for truth/status, Crimson for warning/myth)
  ctx.fillStyle = isAlert ? '#dc2626' : accentCol;
  ctx.beginPath(); ctx.roundRect(x0 + 3, y0 + 3, w - 6, 46, [13, 13, 0, 0]); ctx.fill();

  ctx.fillStyle = '#ffffff';
  ctx.font = '900 23px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText(titleText, x0 + 22, y0 + 26);

  if (subText) {
    ctx.fillStyle = INK;
    ctx.font = '800 28px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(subText, x, y0 + 46 + (h - 46) * 0.52);
  }
  ctx.restore();
}

// Master Reference-Matched Character Renderer (@RicksClips3000 / toon.ts)
function drawStickCharacter(opts) {
  const {
    x, y, scale = 1.0, facing = 1, role = 'protagonist',
    pose = 'idle', walkPhase = 0, expr = 'neutral',
    talkAmt = 0, timeSec = 0, seed = 1, alpha = 1.0
  } = opts;

  if (alpha <= 0.01 || scale <= 0.04) return;
  ctx.save();
  ctx.globalAlpha = clamp(alpha, 0, 1);
  ctx.translate(x, y);
  ctx.scale(scale, scale);

  const inkW = 7.8;
  const breathe = Math.sin(timeSec * 2.8 + seed) * 2.5;
  const shiver = (pose === 'froze' || pose === 'fear' || expr === 'shock')
    ? Math.sin(timeSec * 42.0 + seed) * 2.8 : 0;

  // Rich Period Outfits & Palettes (matching @RicksClips3000 screenshots)
  let jacketCol = '#14b8a6', jacketShade = '#0f766e', vestCol = '#f8fafc', buttonCol = '#fbbf24';
  let hatType = 'hair_parted', hairCol = '#451a03', skinBase = SKIN, skinShade = SKIN_SHADE;

  if (role === 'protagonist') {
    jacketCol = '#0d9488'; jacketShade = '#115e59'; vestCol = '#fef3c7'; hatType = 'cap_medieval'; hairCol = '#3b1806';
  } else if (role === 'king') {
    jacketCol = '#dc2626'; jacketShade = '#991b1b'; vestCol = '#eab308'; hatType = 'crown_king'; hairCol = '#e2e8f0';
  } else if (role === 'mother') {
    jacketCol = '#be185d'; jacketShade = '#831843'; vestCol = '#fbcfe8'; hatType = 'bun_shawl'; hairCol = '#4c0519';
  } else if (role === 'queen_blossom') {
    jacketCol = '#a855f7'; jacketShade = '#6b21a8'; vestCol = '#fef08a'; hatType = 'crown_fairy'; hairCol = '#fde047';
  } else if (role === 'villager') {
    const vPals = [
      ['#2563eb', '#1e40af', 'tophat', '#1e293b'],
      ['#15803d', '#166534', 'bowler', '#3f2305'],
      ['#b45309', '#78350f', 'cap_medieval', '#27272a'],
      ['#4f46e5', '#3730a3', 'tophat', '#451a03']
    ];
    const p = vPals[Math.abs(seed) % vPals.length];
    jacketCol = p[0]; jacketShade = p[1]; hatType = p[2]; hairCol = p[3];
  } else if (role === 'mimic') {
    jacketCol = '#1e1b4b'; jacketShade = '#09071a'; skinBase = '#130e26'; skinShade = '#070510'; hatType = 'horns';
  }

  // Foot & Hip kinematics (planted cycloid walk cycle)
  let hipX = shiver, hipY = -102 + breathe;
  let lFootX = -20, lFootY = 0, rFootX = 20, rFootY = 0;
  if (pose === 'walk' || pose === 'run') {
    const stride = (pose === 'run') ? 44 : 30;
    const lift = (pose === 'run') ? 26 : 15;
    const sL = Math.sin(walkPhase), cL = Math.cos(walkPhase);
    const sR = Math.sin(walkPhase + Math.PI), cR = Math.cos(walkPhase + Math.PI);
    lFootX = sL * stride * facing; lFootY = -Math.max(0, cL) * lift;
    rFootX = sR * stride * facing; rFootY = -Math.max(0, cR) * lift;
    hipY = -102 - Math.abs(Math.cos(walkPhase)) * 7;
  } else if (pose === 'crouch') {
    hipY = -70;
  }

  // Soft Ground Contact Shadow Blob (fxContact / fxShadow)
  ctx.fillStyle = 'rgba(18, 12, 34, 0.44)';
  ctx.beginPath(); ctx.ellipse(0, 5, 48, 13, 0, 0, Math.PI * 2); ctx.fill();

  // Queen Blossom's Iridescent Multi-Lobe Fairy Wings
  if (role === 'queen_blossom') {
    const wingFlap = 0.94 + 0.14 * Math.sin(timeSec * 6.5);
    ctx.save();
    ctx.translate(hipX, hipY - 52);
    for (const side of [-1, 1]) {
      ctx.save();
      ctx.scale(side * wingFlap, 1);
      const wGr = ctx.createRadialGradient(20, -10, 5, 50, -10, 65);
      wGr.addColorStop(0, 'rgba(254, 240, 138, 0.88)');
      wGr.addColorStop(0.6, 'rgba(216, 180, 254, 0.78)');
      wGr.addColorStop(1, 'rgba(147, 51, 234, 0.65)');
      ctx.fillStyle = wGr;
      ctx.strokeStyle = INK;
      ctx.lineWidth = 5.5;
      ctx.beginPath(); ctx.ellipse(48, -22, 52, 30, -0.32, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(38, 18, 38, 22, 0.28, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.restore();
    }
    ctx.restore();
  }

  // Royal Crimson Velvet Mantle for King
  if (role === 'king') {
    ctx.fillStyle = '#b91c1c';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 6.5;
    ctx.beginPath();
    ctx.moveTo(hipX - 28, hipY - 66);
    ctx.lineTo(hipX + 28, hipY - 66);
    ctx.lineTo(hipX + 42 - facing * 10, -6);
    ctx.lineTo(hipX - 42 - facing * 10, -6);
    ctx.closePath();
    ctx.fill(); ctx.stroke();
  }

  // 2-Bone Straight IK Stick Legs + Planted Boots
  const legL = solveIK2(hipX - 13, hipY, lFootX, lFootY, 54, 54, facing);
  const legR = solveIK2(hipX + 13, hipY, rFootX, rFootY, 54, 54, facing);
  drawStickLimb(hipX - 13, hipY, legL.jx, legL.jy, legL.ex, legL.ey, inkW);
  drawStickLimb(hipX + 13, hipY, legR.jx, legR.jy, legR.ex, legR.ey, inkW);
  // Boots
  for (const [fx, fy] of [[legL.ex, legL.ey], [legR.ex, legR.ey]]) {
    ctx.fillStyle = INK;
    ctx.beginPath();
    ctx.ellipse(fx + facing * 5, fy - 2, 12, 7.5, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  // Torso Bean / Period Coat / Dress with Linear Gradient Shading (Pen.gradFill)
  const shX = hipX + (pose === 'run' ? facing * 8 : 0);
  const shY = hipY - 68;
  const tGr = ctx.createLinearGradient(shX - 28, shY, shX + 28, hipY + 12);
  tGr.addColorStop(0, jacketCol);
  tGr.addColorStop(0.55, jacketCol);
  tGr.addColorStop(1, jacketShade);

  ctx.fillStyle = tGr;
  ctx.strokeStyle = INK;
  ctx.lineWidth = 6.8;
  ctx.beginPath();
  if (role === 'mother' || role === 'queen_blossom') {
    ctx.moveTo(shX - 22, shY);
    ctx.lineTo(shX + 22, shY);
    ctx.lineTo(hipX + 38, hipY + 36);
    ctx.lineTo(hipX - 38, hipY + 36);
    ctx.closePath();
  } else {
    ctx.roundRect(shX - 27, shY, 54, 72, 24);
  }
  ctx.fill(); ctx.stroke();

  // Outfit Details: Shirt V-Neck / Cravat / Ermine Collar / Brass Buttons / Belt
  if (role === 'king') {
    // Royal white ermine collar with black spots + gold chain
    ctx.fillStyle = '#fffbeb'; ctx.strokeStyle = INK; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.roundRect(shX - 30, shY - 6, 60, 20, 10); ctx.fill(); ctx.stroke();
    for (const sx of [-18, -6, 6, 18]) {
      ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(shX + sx, shY + 4, 2.5, 0, Math.PI * 2); ctx.fill();
    }
  } else if (role === 'mother' || role === 'queen_blossom') {
    // Shawl / Fairy collar + center bodice trim
    ctx.fillStyle = vestCol; ctx.strokeStyle = INK; ctx.lineWidth = 4.5;
    ctx.beginPath();
    ctx.moveTo(shX - 20, shY + 2);
    ctx.quadraticCurveTo(shX, shY + 24, shX + 20, shY + 2);
    ctx.closePath();
    ctx.fill(); ctx.stroke();
  } else if (role !== 'mimic') {
    // Period V-neck cravat/tie + vertical brass buttons (matches @RicksClips3000!)
    ctx.fillStyle = '#ffffff'; ctx.strokeStyle = INK; ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(shX - 11, shY + 2);
    ctx.lineTo(shX + 11, shY + 2);
    ctx.lineTo(shX, shY + 24);
    ctx.closePath();
    ctx.fill(); ctx.stroke();
    for (let b = 0; b < 4; b++) {
      ctx.fillStyle = buttonCol;
      ctx.beginPath();
      ctx.arc(shX + facing * 2, shY + 28 + b * 10, 3.6, 0, Math.PI * 2);
      ctx.fill(); ctx.stroke();
    }
  }

  // Head Center & Superellipse Bean Head (headBlob + blobPts!)
  const headX = shX + facing * 2;
  const headY = shY - 44;
  const headB = headBlob(seed, 46, facing);
  const hPts = blobPts(headX, headY, headB, 28);

  // Arm Target Poses (2-Bone Straight IK Stick Arms)
  let lHand = { x: shX - 38, y: hipY - 8 };
  let rHand = { x: shX + 38, y: hipY - 8 };
  if (pose === 'whisper' || pose === 'shh') {
    lHand = { x: shX - 32 * facing, y: hipY - 12 };
    rHand = { x: headX + facing * 18, y: headY + 14 };
  } else if (pose === 'cover_ears') {
    lHand = { x: headX - 44, y: headY - 2 };
    rHand = { x: headX + 44, y: headY - 2 };
  } else if (pose === 'cry') {
    lHand = { x: headX - 20, y: headY + 8 + Math.sin(timeSec * 8) * 4 };
    rHand = { x: headX + 20, y: headY + 8 - Math.sin(timeSec * 8) * 4 };
  } else if (pose === 'hold_glass') {
    lHand = { x: shX - 30, y: hipY - 10 };
    rHand = { x: shX + facing * 46, y: shY + 16 };
  } else if (pose === 'froze' || pose === 'shock') {
    lHand = { x: shX - 42, y: shY + 8 };
    rHand = { x: shX + 42, y: shY + 8 };
  } else if (pose === 'walk' || pose === 'run') {
    const armSw = Math.sin(walkPhase) * (pose === 'run' ? 36 : 24);
    lHand = { x: shX - armSw * facing, y: hipY - 14 - Math.abs(armSw) * 0.25 };
    rHand = { x: shX + armSw * facing, y: hipY - 14 - Math.abs(armSw) * 0.25 };
  } else if (pose === 'point_warn') {
    lHand = { x: headX + facing * 14, y: headY + 14 };
    rHand = { x: shX + facing * 52, y: shY + 2 };
  }

  // Back Arm
  const armL = solveIK2(shX - 22, shY + 10, lHand.x, lHand.y, 36, 36, -facing);
  drawStickLimb(shX - 22, shY + 10, armL.jx, armL.jy, armL.ex, armL.ey, inkW * 0.92);
  ctx.fillStyle = skinBase; ctx.strokeStyle = INK; ctx.lineWidth = 4.5;
  ctx.beginPath(); ctx.arc(armL.ex, armL.ey, 8.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  // Back hair bun for Mother
  if (hatType === 'bun_shawl') {
    ctx.fillStyle = hairCol; ctx.strokeStyle = INK; ctx.lineWidth = 5.5;
    ctx.beginPath(); ctx.arc(headX - facing * 34, headY - 6, 16, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }

  // Render Superellipse Bean Head with Radial Crescent Shading + Golden Rim + Variable-Width InkRing!
  drawShadedBlob(hPts, headX, headY, 46, skinBase, skinShade,
    role === 'mimic' ? 'rgba(34, 211, 238, 0.45)' : 'rgba(255, 196, 110, 0.55)', 6.8, -2.2);

  // Hair / Hat / Crown on top of Bean Head (matching @RicksClips3000!)
  ctx.save();
  ctx.strokeStyle = INK;
  ctx.lineWidth = 5.5;
  if (hatType === 'cap_medieval') {
    // Parted hair + beret/cap with visor
    ctx.fillStyle = hairCol;
    ctx.beginPath();
    ctx.arc(headX, headY - 12, 44, Math.PI * 1.05, Math.PI * 1.95);
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = jacketCol;
    ctx.beginPath();
    ctx.ellipse(headX - facing * 2, headY - 34, 44, 15, -0.08 * facing, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();
  } else if (hatType === 'tophat' || hatType === 'bowler') {
    // Classic @RicksClips3000 dark felt hat with colored band!
    ctx.fillStyle = '#272730';
    ctx.beginPath();
    ctx.ellipse(headX, headY - 30, 54, 11, 0, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();
    ctx.beginPath();
    ctx.roundRect(headX - 32, headY - 72, 64, 42, [12, 12, 2, 2]);
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = jacketCol;
    ctx.beginPath();
    ctx.rect(headX - 32, headY - 42, 64, 10);
    ctx.fill(); ctx.stroke();
  } else if (hatType === 'bun_shawl') {
    // Swept parted hair framing forehead
    ctx.fillStyle = hairCol;
    ctx.beginPath();
    ctx.arc(headX, headY - 8, 45, Math.PI * 1.08, Math.PI * 1.92);
    ctx.quadraticCurveTo(headX, headY - 22, headX - 42, headY - 8);
    ctx.fill(); ctx.stroke();
  } else if (hatType === 'crown_king' || hatType === 'crown_fairy') {
    // Ornate Golden Crown with jewels
    ctx.fillStyle = '#facc15';
    ctx.beginPath();
    ctx.moveTo(headX - 32, headY - 28);
    ctx.lineTo(headX - 28, headY - 60);
    ctx.lineTo(headX - 12, headY - 40);
    ctx.lineTo(headX, headY - 66);
    ctx.lineTo(headX + 12, headY - 40);
    ctx.lineTo(headX + 28, headY - 60);
    ctx.lineTo(headX + 32, headY - 28);
    ctx.closePath();
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = (hatType === 'crown_king') ? '#ef4444' : '#ec4899';
    ctx.beginPath(); ctx.arc(headX, headY - 44, 5.5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  } else if (hatType === 'horns') {
    // Shadowy forest creature horns
    ctx.fillStyle = '#09071a';
    for (const s of [-1, 1]) {
      ctx.beginPath();
      ctx.moveTo(headX + s * 22, headY - 28);
      ctx.quadraticCurveTo(headX + s * 44, headY - 56, headX + s * 32, headY - 72);
      ctx.quadraticCurveTo(headX + s * 18, headY - 52, headX + s * 10, headY - 32);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
    }
  }
  ctx.restore();

  // ==========================================================================
  // SIGNATURE @RicksClips3000 FACIAL FEATURES (Oval Sclera Eyes, Heavy Brows,
  // Under-Eye Bags, White Teeth Bar with Dividers & Tongue!)
  // ==========================================================================
  const isBlink = ((Math.floor(timeSec * 30 + seed * 17) % 95) < 4);
  const eyeOffX = facing * 6;
  const lEyeX = headX - 14 + eyeOffX, rEyeX = headX + 14 + eyeOffX, eyeY = headY - 4;

  if (role === 'mimic') {
    // Glowing Neon-Cyan Hollow Eyes + Stitched Crimson Grin
    ctx.save();
    ctx.fillStyle = '#22d3ee';
    ctx.shadowColor = '#22d3ee';
    ctx.shadowBlur = 18;
    ctx.beginPath();
    ctx.ellipse(lEyeX, eyeY, 9, 11, 0, 0, Math.PI * 2);
    ctx.ellipse(rEyeX, eyeY, 9, 11, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
    // Stitched jagged grin
    ctx.strokeStyle = '#f43f5e';
    ctx.lineWidth = 4.5;
    ctx.beginPath();
    ctx.moveTo(headX - 22, headY + 14);
    ctx.quadraticCurveTo(headX, headY + 28, headX + 22, headY + 14);
    ctx.stroke();
  } else {
    // 1. Oval White Sclera Eyes (#ffffff) with #241726 Ink Outline
    const eyeRx = (expr === 'shock' || expr === 'fear') ? 11.5 : 9.8;
    const eyeRy = (expr === 'shock' || expr === 'fear') ? 13.5 : 11.2;

    if (isBlink || expr === 'cry_closed') {
      ctx.strokeStyle = INK; ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.moveTo(lEyeX - 9, eyeY); ctx.lineTo(lEyeX + 9, eyeY);
      ctx.moveTo(rEyeX - 9, eyeY); ctx.lineTo(rEyeX + 9, eyeY);
      ctx.stroke();
    } else {
      for (const ex of [lEyeX, rEyeX]) {
        ctx.fillStyle = '#ffffff';
        ctx.strokeStyle = INK;
        ctx.lineWidth = 4.5;
        ctx.beginPath();
        ctx.ellipse(ex, eyeY, eyeRx, eyeRy, 0, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();

        // Pupil + White Specular Catchlight
        const pR = (expr === 'shock' || expr === 'fear') ? 3.8 : 4.8;
        ctx.fillStyle = INK;
        ctx.beginPath();
        ctx.arc(ex + facing * 1.8, eyeY, pR, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.arc(ex + facing * 0.5, eyeY - 2.0, 1.8, 0, Math.PI * 2);
        ctx.fill();
      }
      // Under-eye crease bags when scared/crying/shocked
      if (expr === 'shock' || expr === 'fear' || pose === 'cry') {
        ctx.strokeStyle = 'rgba(36, 23, 38, 0.55)';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(lEyeX, eyeY + 4, eyeRx * 0.85, 0.25, Math.PI - 0.25);
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(rEyeX, eyeY + 4, eyeRx * 0.85, 0.25, Math.PI - 0.25);
        ctx.stroke();
      }
    }

    // 2. Heavy Expressive Eyebrows (tilted for worry/fear/sternness)
    const browTilt = (expr === 'fear' || expr === 'shock' || pose === 'cry') ? -0.28 : 0.08;
    const browLift = (expr === 'shock') ? -5 : 0;
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5.5;
    ctx.lineCap = 'round';
    // Left brow
    ctx.beginPath();
    ctx.moveTo(lEyeX - 10, eyeY - 14 + browLift - browTilt * 12);
    ctx.lineTo(lEyeX + 9, eyeY - 15 + browLift + browTilt * 12);
    ctx.stroke();
    // Right brow
    ctx.beginPath();
    ctx.moveTo(rEyeX - 9, eyeY - 15 + browLift + browTilt * 12);
    ctx.lineTo(rEyeX + 10, eyeY - 14 + browLift - browTilt * 12);
    ctx.stroke();

    // 3. Animated Blue Teardrop Streams for Mother Crying (Block 05)
    if (pose === 'cry' || expr === 'cry') {
      const tearY = (timeSec * 55) % 26;
      ctx.fillStyle = '#38bdf8'; ctx.strokeStyle = INK; ctx.lineWidth = 2.5;
      for (const [tx, ty] of [[lEyeX - 3, eyeY + 10 + tearY], [rEyeX + 3, eyeY + 10 + ((tearY + 13) % 26)]]) {
        ctx.beginPath(); ctx.ellipse(tx, ty, 4.2, 6.2, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      }
    }

    // 4. Signature @RicksClips3000 Mouth (D-shape / Clenched White Teeth Bar / Tongue)
    const mx = headX + eyeOffX * 0.65, my = headY + 19;
    if (expr === 'shock' || expr === 'fear') {
      // Clenched grimace mouth with crisp white teeth & vertical dividers (like "What the Grave Bell Really Meant"!)
      const mw = 26, mh = 13;
      ctx.fillStyle = '#ffffff';
      ctx.strokeStyle = INK;
      ctx.lineWidth = 4.2;
      ctx.beginPath();
      ctx.roundRect(mx - mw/2, my - mh/2, mw, mh, 6);
      ctx.fill(); ctx.stroke();
      ctx.lineWidth = 2.8;
      ctx.beginPath();
      ctx.moveTo(mx - mw/2, my); ctx.lineTo(mx + mw/2, my);
      for (const dx of [-6, 0, 6]) {
        ctx.moveTo(mx + dx, my - mh/2); ctx.lineTo(mx + dx, my + mh/2);
      }
      ctx.stroke();
    } else if (talkAmt > 0.10 || expr === 'scream') {
      // Open D-mouth with #5a1e28 cavity, white upper teeth bar & pink tongue!
      const mw = (expr === 'scream') ? 28 : 20;
      const mh = (expr === 'scream') ? 20 : (8 + talkAmt * 12);
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(mx - mw/2, my - mh/2, mw, mh, 8);
      ctx.fillStyle = MOUTH_BG; ctx.fill();
      ctx.clip();
      // White teeth bar along top
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(mx - mw/2, my - mh/2, mw, mh * 0.36);
      // Pink tongue oval at bottom
      ctx.fillStyle = TONGUE_COL;
      ctx.beginPath();
      ctx.ellipse(mx, my + mh * 0.38, mw * 0.42, mh * 0.32, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      ctx.strokeStyle = INK; ctx.lineWidth = 4.2;
      ctx.beginPath(); ctx.roundRect(mx - mw/2, my - mh/2, mw, mh, 8); ctx.stroke();
    } else if (pose === 'whisper' || pose === 'shh') {
      // Small round "O" whisper mouth
      ctx.fillStyle = MOUTH_BG; ctx.strokeStyle = INK; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(mx, my, 4.8, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    } else {
      // Confident smile curve
      ctx.strokeStyle = INK; ctx.lineWidth = 4.5;
      ctx.beginPath(); ctx.arc(mx, my - 3, 8, 0.2, Math.PI - 0.2); ctx.stroke();
    }
  }

  // Front Arm (drawn over head/chest so "Shhh" finger or ear-covering hands read clearly)
  const armR = solveIK2(shX + 22, shY + 10, rHand.x, rHand.y, 36, 36, facing);
  drawStickLimb(shX + 22, shY + 10, armR.jx, armR.jy, armR.ex, armR.ey, inkW * 0.92);
  ctx.fillStyle = skinBase; ctx.strokeStyle = INK; ctx.lineWidth = 4.5;
  ctx.beginPath(); ctx.arc(armR.ex, armR.ey, 8.8, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  if (pose === 'whisper' || pose === 'shh') {
    ctx.strokeStyle = INK; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(armR.ex, armR.ey); ctx.lineTo(armR.ex, armR.ey - 18); ctx.stroke();
  }
  ctx.restore();
}

// ============================================================================
// 6. CAPTION / SUBTITLE RENDERER (Clean High-Contrast Studio Pill)
// ============================================================================
function drawSubtitles(t) {
  let active = null;
  for (const s of SUBTITLES) {
    if (t >= s.start && t <= s.end + 0.12) { active = s; break; }
  }
  if (!active) return;

  ctx.save();
  const yPos = H - 220;
  ctx.font = '900 44px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
  const text = active.text;
  const tw = ctx.measureText(text).width;
  const bw = Math.min(W - 76, tw + 72), bh = 90;

  ctx.fillStyle = 'rgba(16, 12, 32, 0.88)';
  ctx.strokeStyle = 'rgba(251, 191, 36, 0.78)';
  ctx.lineWidth = 4.5;
  ctx.beginPath();
  ctx.roundRect((W - bw) / 2, yPos - bh / 2, bw, bh, 24);
  ctx.fill(); ctx.stroke();

  ctx.fillStyle = '#ffffff';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.shadowColor = 'rgba(0,0,0,0.85)';
  ctx.shadowBlur = 8;
  ctx.fillText(text, W / 2, yPos + 2, bw - 32);
  ctx.restore();
}

// ============================================================================
// 7. MASTER 8-BLOCK TIMELINE CHOREOGRAPHY (100% 3D WORLD STAGING!)
// ============================================================================
function renderFrameAtTime(t) {
  const fIdx = clamp(Math.floor(t * FPS), 0, TOTAL_FRAMES - 1);
  const talkAmt = VOICE_ENV[fIdx] || 0;

  // 7-Frame Impact Camera Kick on key strikes (locks, glass shatter, knocks, midnight scream, mimic reveal)
  let shakeX = 0, shakeY = 0;
  const impacts = [9.65, 10.30, 10.95, 11.75, 12.65, 17.85, 24.18, 24.83, 25.48, 36.95, 44.55];
  for (const imp of impacts) {
    const dt = t - imp;
    if (dt >= 0 && dt < 0.28) {
      const mag = (1 - dt / 0.28) * 0.36;
      shakeX += Math.sin(t * 105) * mag;
      shakeY += Math.cos(t * 120) * mag;
    }
  }

  // Animated 3D World Uniforms (Bell swing, 3D Velvet Curtains closing, 3 Brass Deadbolts locking)
  let bellAngle = 0;
  if (t >= 11.55 && t < 14.0) {
    bellAngle = Math.sin((t - 11.55) * 7.8) * 0.52 * Math.exp(-(t - 11.55) * 0.32);
  }
  const curtainClose = (t >= 7.85 && t < 9.45) ? glide((t - 7.85) / 1.05) : ((t >= 9.45 && t < 18.65) ? 1.0 : 0.0);
  const lockSlide = [
    clamp((t - 9.65) / 0.20, 0, 1),
    clamp((t - 10.30) / 0.20, 0, 1),
    clamp((t - 10.95) / 0.20, 0, 1)
  ];

  // Camera & Lighting Schedule across all 20 Shots (100% inside the 3D World!)
  let camEye = [0, 4.0, 34], camTarget = [0, 1.5, 22], fov = 48, season = 1.0;

  if (t < 3.15) {
    // SHOT 1 (01 HOOK): Crane descent into the luminous twilight Fairy Kingdom square
    const u = glide(t / 3.15);
    season = lerp(2.0, 1.0, u);
    camEye = [lerp(-5.0, -1.2, u), lerp(6.8, 3.1, u), lerp(38.0, 32.5, u)];
    camTarget = [0, lerp(2.2, 1.4, u), lerp(16.0, 22.5, u)];
    fov = 50;
  } else if (t < 4.75) {
    // SHOT 2 (01 HOOK - "Even the King"): Axial push-in on the King in front of the glowing cottage archway
    const u = glide((t - 3.15) / 1.60);
    season = 1.0;
    camEye = [lerp(0.6, 0.1, u), 2.35, lerp(29.8, 27.6, u)];
    camTarget = [0.0, 1.45, 22.8];
    fov = 45;
  } else if (t < 7.85) {
    // SHOT 3 (01 HOOK -> 02 LEAD): "Because the last person who screamed at night was never seen again."
    const u = glide((t - 4.75) / 3.10);
    season = 1.0;
    camEye = [lerp(-2.8, 2.6, u), 2.95, lerp(32.5, 30.2, u)];
    camTarget = [0.0, 1.5, 22.2];
    fov = 48;
  } else if (t < 9.38) {
    // SHOT 4 (02 LEAD - "Every house had thick curtains"): 3D Bedroom Window as 3D Pleated Crimson Velvet Curtains slide shut!
    const u = glide((t - 7.85) / 1.53);
    season = 2.0;
    camEye = [lerp(-0.4, 0.2, u), 102.65, lerp(20.6, 19.6, u)];
    camTarget = [0.0, 102.65, 16.0];
    fov = 44;
  } else if (t < 11.58) {
    // SHOT 5 (02 LEAD - "Every door had three locks"): 3D Close-up on the Heavy Oak Plank Door & 3 Sliding 3D Brass Deadbolts!
    const u = glide((t - 9.38) / 2.20);
    season = 2.0;
    camEye = [lerp(0.15, 0.45, u), 2.12, lerp(25.2, 24.5, u)];
    camTarget = [0.55, 2.10, 22.5];
    fov = 40;
  } else if (t < 13.75) {
    // SHOT 6 (02 LEAD - "And nobody was allowed to make a sound after the evening bell"): Low-angle 3D Stone Bell Tower!
    const u = glide((t - 11.58) / 2.17);
    season = 2.0;
    camEye = [lerp(-3.5, -5.0, u), lerp(6.8, 8.4, u), lerp(-1.8, -4.2, u)];
    camTarget = [-9.5, 16.8, -14.0];
    fov = 48;
  } else if (t < 17.12) {
    // SHOT 7 (03 BODY 1): Inside the 3D Upstairs Bedroom walking across ochre floorboards with the water glass
    const u = glide((t - 13.75) / 3.37);
    season = 1.0;
    camEye = [lerp(-1.0, 0.35, u), 102.2, lerp(24.6, 23.2, u)];
    camTarget = [lerp(0.1, 0.75, u), 101.2, 18.8];
    fov = 50;
  } else if (t < 18.68) {
    // SHOT 8 (03 BODY 1 - "Until one night, I accidentally dropped a glass. It shattered."):
    // Low-angle 3D Bedroom Oak Table & Plank Floor as the crystal goblet falls and shatters in 3D space!
    const u = glide((t - 17.12) / 1.56);
    season = 1.0;
    camEye = [lerp(0.2, 0.5, u), lerp(101.6, 101.1, u), lerp(22.4, 21.4, u)];
    camTarget = [1.25, 100.45, 18.8];
    fov = 45;
  } else if (t < 20.95) {
    // SHOT 9 (03 BODY 1 - "And something outside my window whispered, 'I heard you.'"):
    // Push-in on the 3D Paned Bedroom Window as the glowing-eyed Mimic whispers outside!
    const u = glide((t - 18.68) / 2.27);
    season = 1.0;
    camEye = [lerp(0.45, 0.12, u), 102.15, lerp(23.2, 21.4, u)];
    camTarget = [0.0, 101.55, 16.2];
    fov = 46;
  } else if (t < 23.95) {
    // SHOT 10 (04 OPEN LOOP - "Footsteps circled my house"): Exterior orbit around the 3D cottage & cobblestones
    const u = glide((t - 20.95) / 3.00);
    season = 1.0;
    camEye = [lerp(-6.0, 3.8, u), 3.4, lerp(32.0, 29.8, u)];
    camTarget = [0.0, 1.5, 22.0];
    fov = 50;
  } else if (t < 28.75) {
    // SHOT 11 (04 OPEN LOOP - "Something knocked three times. And my mother whispered, 'Whatever happens, don't answer it.'")
    const u = glide((t - 23.95) / 4.80);
    season = 1.0;
    camEye = [lerp(-0.5, 0.3, u), 102.1, lerp(23.8, 22.5, u)];
    camTarget = [0.0, 101.25, 18.5];
    fov = 48;
  } else if (t < 32.35) {
    // SHOT 12 (05 BODY 2 - "The next morning, I asked my mother what lived outside. She started crying.")
    const u = glide((t - 28.75) / 3.60);
    season = 0.0; // Sun-kissed morning day!
    camEye = [lerp(-1.8, 1.4, u), 2.5, lerp(31.2, 29.2, u)];
    camTarget = [0.0, 1.4, 23.5];
    fov = 48;
  } else if (t < 35.75) {
    // SHOT 13 (05 BODY 2 - "Creatures came out of the forest searching for people who made noise"):
    // 3D Forest Edge with lush trees, glowing mushrooms & emerging shadow creatures
    const u = glide((t - 32.35) / 3.40);
    season = 1.0;
    camEye = [lerp(9.5, 13.0, u), 2.7, lerp(16.5, 12.2, u)];
    camTarget = [20.5, 1.4, 4.5];
    fov = 50;
  } else if (t < 38.65) {
    // SHOT 14 (06 OPEN LOOP - "That evening, I hid under my bed. At midnight, I heard my mother screaming.")
    const u = glide((t - 35.75) / 2.90);
    season = 1.0;
    camEye = [lerp(-0.2, -0.85, u), 101.15, lerp(23.2, 22.0, u)];
    camTarget = [-2.5, 100.65, 19.3];
    fov = 48;
  } else if (t < 43.25) {
    // SHOT 15 (06 OPEN LOOP - "I ran outside. But the entire village was standing perfectly still, staring at my house. And my mother was standing beside them.")
    const u = glide((t - 38.65) / 4.60);
    season = 1.0;
    camEye = [lerp(-1.4, 2.0, u), lerp(3.0, 3.4, u), lerp(34.0, 35.8, u)];
    camTarget = [0.0, 1.5, 25.0];
    fov = 50;
  } else if (t < 46.18) {
    // SHOT 16 (07 BODY 3 - "I looked back at my bedroom window. The woman who had been screaming wasn't my mother. It was something wearing her face."):
    // Low-angle 3D shot looking up at the 2nd-story half-timbered gable window at (0, 5.15, 22.6)!
    const u = glide((t - 43.25) / 2.93);
    season = 3.0;
    camEye = [lerp(-0.5, 0.35, u), lerp(3.2, 3.8, u), lerp(30.2, 28.4, u)];
    camTarget = [0.0, 4.55, 22.6];
    fov = 46;
  } else if (t < 48.60) {
    // SHOT 17 (07 BODY 3 - "Then the real Queen Blossom appeared and told everyone to cover their ears.")
    const u = glide((t - 46.18) / 2.42);
    season = 3.0;
    camEye = [lerp(-1.6, 1.5, u), 2.75, lerp(33.2, 30.8, u)];
    camTarget = [0.0, 1.5, 24.8];
    fov = 50;
  } else if (t < 50.85) {
    // SHOT 18 (07 BODY 3 - "Because the creatures outside didn't hunt people who made noise. They hunted people who could hear them."):
    // 3D Village Square + Parchment Audit Callout Cards (matching @RicksClips3000 / south_sea_bubble_short.mp4!)
    const u = glide((t - 48.60) / 2.25);
    season = 2.0;
    camEye = [lerp(-2.2, 2.2, u), 3.1, lerp(32.5, 31.0, u)];
    camTarget = [0.0, 1.6, 23.5];
    fov = 48;
  } else if (t < 52.00) {
    // SHOT 19 (07 BODY 3 - "And now, one of them knew I could.")
    const u = glide((t - 50.85) / 1.15);
    season = 3.0;
    camEye = [0.0, 2.55, lerp(30.2, 27.8, u)];
    camTarget = [0.0, 1.55, 22.8];
    fov = 46;
  } else {
    // SHOT 20 (08 CTA - "Would you survive one night in this kingdom? Follow for another world.")
    const u = glide((t - 52.00) / 4.00);
    season = 2.0;
    camEye = [lerp(0.0, -3.2, u), lerp(3.0, 7.8, u), lerp(30.2, 40.5, u)];
    camTarget = [0.0, lerp(1.5, 3.0, u), lerp(22.0, 10.0, u)];
    fov = 50;
  }

  camEye[0] += shakeX;
  camEye[1] += shakeY;

  const { view, proj } = render3DWorld(camEye, camTarget, fov, season, t, bellAngle, curtainClose, lockSlide);

  // Queue 3D-Projected 2D Reference Characters, Props & Parchment Callout Cards
  const drawables = [];
  function queueActor(wx, wy, wz, opts) {
    const p = project3D(wx, wy, wz, view, proj);
    if (!p) return;
    drawables.push({
      depth: p.depth,
      draw: () => drawStickCharacter({ ...opts, x: p.x, y: p.y, scale: p.scale * (opts.scaleMul || 0.0118), timeSec: t })
    });
  }

  if (t < 3.15) {
    // Villagers & Protagonist whispering in the 3D Fairy Kingdom Square + Top Parchment Hook Banner
    queueActor(-2.8, 0, 25.0, { role: 'villager', facing: 1, pose: 'whisper', talkAmt, seed: 1 });
    queueActor(-1.1, 0, 25.2, { role: 'villager', facing: -1, pose: 'idle', talkAmt: 0, seed: 2 });
    queueActor(2.6, 0, 26.2, { role: 'villager', facing: -1, pose: 'whisper', talkAmt, seed: 3 });
    queueActor(0.4, 0, 27.6, { role: 'protagonist', facing: 1, pose: 'whisper', talkAmt, seed: 4 });
    drawables.push({
      depth: 0.05,
      draw: () => drawParchmentBanner(W/2, 220, 880, 132, 'KINGDOM OF FAIRIES // SUNSET DECREE', 'RULE #1: WHISPER AFTER SUNSET', '#15803d', true, smoothstep(0.1, 0.5, t))
    });
  } else if (t < 4.75) {
    // The King whispering with finger to his lips ("Even the King.")
    queueActor(0.0, 0, 23.2, { role: 'king', facing: 1, pose: 'whisper', talkAmt, scaleMul: 0.0132, seed: 10 });
    queueActor(-2.3, 0, 24.4, { role: 'villager', facing: 1, pose: 'idle', seed: 11 });
    queueActor(2.3, 0, 24.4, { role: 'villager', facing: -1, pose: 'idle', seed: 12 });
    drawables.push({
      depth: 0.05,
      draw: () => drawParchmentBanner(W/2, 220, 840, 128, 'ROYAL CHARTER // NIGHT CURFEW', 'EVEN THE KING MUST WHISPER', '#b45309', false, 1.0)
    });
  } else if (t < 7.85) {
    // "Because the last person who screamed at night was never seen again."
    const vanishP = clamp((t - 5.85) / 0.85, 0, 1);
    if (vanishP < 0.98) {
      queueActor(0.0, 0, 23.8, {
        role: 'villager', facing: 1, pose: 'shock', expr: 'scream',
        talkAmt: 0.95, alpha: 1.0 - vanishP, scaleMul: 0.0128 * (1 - vanishP * 0.35), seed: 15
      });
    }
    const pCenter = project3D(0.0, 1.4, 23.8, view, proj);
    if (pCenter && t >= 5.65 && t < 7.10) {
      drawables.push({
        depth: pCenter.depth - 0.1,
        draw: () => {
          const dt = t - 5.65;
          fxRing(pCenter.x, pCenter.y, dt * 210, '#f59e0b', 6.5, clamp(1 - dt * 0.75, 0, 1));
          if (dt < 0.45) fxBurst(pCenter.x, pCenter.y, 105 * (1 - dt / 0.45), 12, '#fde047');
        }
      });
    }
  } else if (t < 9.38) {
    // 3D Bedroom Window as 3D Pleated Crimson Velvet Curtains slide shut + Protagonist pulling them
    queueActor(-0.95, 100.0, 17.2, { role: 'protagonist', facing: 1, pose: 'walk', walkPhase: t * 8.0, scaleMul: 0.0122 });
    const pWin = project3D(0.0, 102.65, 16.25, view, proj);
    if (pWin && curtainClose > 0.88) {
      drawables.push({
        depth: pWin.depth - 0.2,
        draw: () => fxBurst(pWin.x, pWin.y, 58, 10, '#fde047')
      });
    }
    drawables.push({
      depth: 0.05,
      draw: () => drawParchmentBanner(W/2, 220, 860, 128, 'NIGHTFALL PROTOCOL // STEP 01', 'THICK VELVET CURTAINS SEALED ✓', '#15803d', false, 1.0)
    });
  } else if (t < 11.58) {
    // 3D Heavy Oak Door & 3 Sliding 3D Brass Deadbolts + Spark Bursts at 9.65s, 10.30s, 10.95s
    const lockYs = [2.65, 2.10, 1.55];
    const lockTimes = [9.65, 10.30, 10.95];
    for (let i = 0; i < 3; i++) {
      const pLock = project3D(0.82, lockYs[i], 22.72, view, proj);
      if (pLock) {
        drawables.push({
          depth: pLock.depth - 0.2,
          draw: () => {
            const locked = t >= lockTimes[i] + 0.15;
            ctx.fillStyle = locked ? '#16a34a' : '#ca8a04';
            ctx.strokeStyle = INK; ctx.lineWidth = 5;
            ctx.beginPath(); ctx.arc(pLock.x - 195, pLock.y, 34, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
            ctx.fillStyle = '#ffffff'; ctx.font = '900 32px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
            ctx.fillText(locked ? '✓' : String(i + 1), pLock.x - 195, pLock.y + 2);
            const dt = t - lockTimes[i];
            if (dt >= 0 && dt < 0.30) {
              fxBurst(pLock.x, pLock.y, 72 * (1 - dt / 0.30), 10, '#fef08a');
              fxRing(pLock.x, pLock.y, 130 * (dt / 0.30), '#facc15', 6, 1 - dt / 0.30);
            }
          }
        });
      }
    }
    drawables.push({
      depth: 0.05,
      draw: () => drawParchmentBanner(W/2, 220, 860, 128, 'NIGHTFALL PROTOCOL // STEP 02', 'THREE HEAVY BRASS DEADBOLTS ✓', '#15803d', false, 1.0)
    });
  } else if (t < 13.75) {
    // 3D Stone Evening Bell Tower tolling with concentric golden acoustic rings
    const pBell = project3D(-9.5, 17.4, -14.0, view, proj);
    if (pBell) {
      drawables.push({
        depth: pBell.depth - 0.5,
        draw: () => {
          for (const strike of [11.75, 12.65]) {
            const dt = t - strike;
            if (dt >= 0 && dt < 1.35) {
              fxRing(pBell.x, pBell.y, 45 + dt * 380, '#fde047', 7.5, 1 - dt / 1.35);
              fxRing(pBell.x, pBell.y, 20 + dt * 250, '#fb923c', 5.5, 1 - dt / 1.35);
            }
          }
        }
      });
    }
  } else if (t < 17.12) {
    // 3D Bedroom: Protagonist carrying crystal water goblet toward the 3D oak side table
    const u = clamp((t - 13.75) / 3.2, 0, 1);
    const px = lerp(-0.8, 0.82, u);
    queueActor(px, 100.0, 19.1, {
      role: 'protagonist', facing: 1, pose: u < 0.85 ? 'walk' : 'hold_glass',
      walkPhase: t * 9.5, talkAmt, scaleMul: 0.0135
    });
    const pGlass = project3D(px + 0.52, 101.38, 18.8, view, proj);
    if (pGlass) {
      drawables.push({
        depth: pGlass.depth - 0.2,
        draw: () => {
          ctx.fillStyle = 'rgba(186, 230, 253, 0.90)'; ctx.strokeStyle = INK; ctx.lineWidth = 4.5;
          ctx.beginPath(); ctx.roundRect(pGlass.x - 16, pGlass.y - 24, 32, 42, 6); ctx.fill(); ctx.stroke();
        }
      });
    }
  } else if (t < 18.68) {
    // 3D Bedroom Low-Angle: Crystal goblet falling off the 3D oak table at (1.35, 101.2, 18.8) and shattering on the 3D plank floor at (1.15, 100.05, 19.1)!
    queueActor(0.35, 100.0, 19.2, {
      role: 'protagonist', facing: 1, pose: 'shock', expr: 'shock', scaleMul: 0.0132
    });
    if (t < 17.85) {
      const fallP = clamp((t - 17.12) / 0.73, 0, 1);
      const gx = lerp(1.38, 1.18, fallP);
      const gy = lerp(101.28, 100.12, fallP * fallP);
      const pG = project3D(gx, gy, 19.0, view, proj);
      if (pG) {
        drawables.push({
          depth: pG.depth - 0.2,
          draw: () => {
            ctx.save();
            ctx.translate(pG.x, pG.y);
            ctx.rotate(fallP * 2.6);
            ctx.fillStyle = 'rgba(186, 230, 253, 0.92)'; ctx.strokeStyle = INK; ctx.lineWidth = 5;
            ctx.beginPath(); ctx.roundRect(-24, -36, 48, 72, 8); ctx.fill(); ctx.stroke();
            ctx.restore();
          }
        });
      }
    } else {
      // 17.85s+: Shatter in 3D space on the ochre plank floor!
      const dt = t - 17.85;
      const pHit = project3D(1.18, 100.06, 19.0, view, proj);
      if (pHit) {
        drawables.push({
          depth: pHit.depth - 0.3,
          draw: () => {
            if (dt < 0.34) fxBurst(pHit.x, pHit.y, 145 * (1 - dt / 0.34), 14, '#e0f2fe', INK);
            fxRing(pHit.x, pHit.y, dt * 440, '#38bdf8', 6.5, clamp(1 - dt * 1.2, 0, 1));
            ctx.fillStyle = 'rgba(56, 189, 248, 0.52)';
            ctx.beginPath(); ctx.ellipse(pHit.x, pHit.y + 12, Math.min(220, 60 + dt * 260), 28, 0, 0, Math.PI * 2); ctx.fill();
            for (let i = 0; i < 14; i++) {
              const ang = -Math.PI * 0.92 + (i / 13) * Math.PI * 0.84;
              const spd = 290 + (i % 5) * 120;
              const sx = pHit.x + Math.cos(ang) * spd * dt;
              const sy = Math.min(pHit.y + 18 + (i % 3) * 10, pHit.y + Math.sin(ang) * spd * dt + 460 * dt * dt);
              ctx.save();
              ctx.translate(sx, sy);
              ctx.rotate(dt * (6 + i));
              ctx.fillStyle = '#e0f2fe'; ctx.strokeStyle = INK; ctx.lineWidth = 4;
              ctx.beginPath(); ctx.moveTo(0, -20); ctx.lineTo(18, 12); ctx.lineTo(-15, 15); ctx.closePath();
              ctx.fill(); ctx.stroke();
              ctx.restore();
            }
          }
        });
      }
    }
  } else if (t < 20.95) {
    // 3D Bedroom Window: Mimic outside window whispering "I heard you." while Protagonist freezes
    queueActor(0.0, 100.45, 15.2, { role: 'mimic', facing: 1, pose: 'whisper', talkAmt: 0.8, scaleMul: 0.0135 });
    queueActor(0.72, 100.0, 18.9, { role: 'protagonist', facing: -1, pose: 'froze', expr: 'shock', talkAmt: 0, scaleMul: 0.0135 });
    const pWin = project3D(0.0, 102.5, 16.0, view, proj);
    if (pWin && t >= 19.30) {
      drawables.push({
        depth: pWin.depth - 0.8,
        draw: () => {
          drawWhisperWaves(pWin.x, pWin.y, 1, t, '#ec4899', 1.4);
          drawParchmentBanner(W/2, 230, 820, 130, 'OUTSIDE THE BEDROOM WINDOW', '"I HEARD YOU."', '#dc2626', true, smoothstep(19.30, 19.60, t));
        }
      });
    }
  } else if (t < 23.95) {
    // 3D Exterior Cottage: Mimic stalking around the cobblestone perimeter
    const u = glide((t - 20.95) / 3.00);
    const mx = lerp(-5.2, 0.0, u), mz = lerp(20.0, 23.2, u);
    queueActor(mx, 0.0, mz, { role: 'mimic', facing: 1, pose: u < 0.88 ? 'walk' : 'idle', walkPhase: t * 7.5, scaleMul: 0.013 });
    for (let k = 0; k < 5; k++) {
      const ft = 21.3 + k * 0.48;
      if (t >= ft) {
        const fu = clamp((ft - 20.95) / 3.0, 0, 1);
        const pStep = project3D(lerp(-5.2, 0.0, fu), 0.08, lerp(20.0, 23.2, fu), view, proj);
        if (pStep) {
          drawables.push({
            depth: pStep.depth + 0.1,
            draw: () => fxRing(pStep.x, pStep.y, 28, '#22d3ee', 4.5, clamp(1 - (t - ft) * 0.45, 0, 0.85))
          });
        }
      }
    }
  } else if (t < 28.75) {
    // 3D Bedroom: 3 heavy knocks (24.18, 24.83, 25.48) + Mother whispering "Whatever happens, don't answer it."
    queueActor(0.58, 100.0, 19.2, { role: 'protagonist', facing: -1, pose: 'froze', expr: 'fear', talkAmt: 0, scaleMul: 0.0135 });
    queueActor(-0.62, 100.0, 19.0, {
      role: 'mother', facing: 1, pose: t >= 26.1 ? 'point_warn' : 'whisper',
      expr: 'fear', talkAmt: t >= 26.1 ? talkAmt : 0, scaleMul: 0.0135
    });
    const pWin = project3D(0.0, 102.5, 16.2, view, proj);
    if (pWin) {
      drawables.push({
        depth: pWin.depth - 0.5,
        draw: () => {
          for (const kt of [24.18, 24.83, 25.48]) {
            const dt = t - kt;
            if (dt >= 0 && dt < 0.45) {
              fxBurst(pWin.x, pWin.y, 92 * (1 - dt / 0.45), 10, '#fbbf24');
              fxRing(pWin.x, pWin.y, 45 + dt * 290, '#f43f5e', 6.5, 1 - dt / 0.45);
            }
          }
          if (t >= 26.45) {
            drawParchmentBanner(W/2, 230, 880, 132, 'MOTHER\'S WARNING // 3 KNOCKS', '"WHATEVER HAPPENS, DON\'T ANSWER IT."', '#dc2626', true, smoothstep(26.45, 26.75, t));
          }
        }
      });
    }
  } else if (t < 32.35) {
    // Bright Morning Daylight on the 3D Cobblestone Plaza: Mother crying with animated teardrops
    queueActor(-0.85, 0.0, 24.2, { role: 'protagonist', facing: 1, pose: 'idle', expr: 'neutral', talkAmt: t < 30.3 ? talkAmt : 0, scaleMul: 0.0135 });
    queueActor(0.85, 0.0, 24.2, { role: 'mother', facing: -1, pose: 'cry', expr: 'cry', talkAmt: t >= 30.3 ? talkAmt : 0, scaleMul: 0.0135 });
  } else if (t < 35.75) {
    // 3D Forest Edge: Creatures emerging from the lush trees & glowing mushrooms
    const u = glide((t - 32.35) / 3.40);
    queueActor(lerp(21.5, 17.2, u), 0.0, 5.5, { role: 'mimic', facing: -1, pose: 'walk', walkPhase: t * 6.5, scaleMul: 0.013, seed: 31 });
    queueActor(lerp(24.0, 19.0, u), 0.0, 2.2, { role: 'mimic', facing: -1, pose: 'walk', walkPhase: t * 6.5 + 1.5, scaleMul: 0.013, seed: 32 });
    queueActor(lerp(22.5, 18.0, u), 0.0, 8.6, { role: 'mimic', facing: -1, pose: 'walk', walkPhase: t * 6.5 + 3.0, scaleMul: 0.013, seed: 33 });
  } else if (t < 38.65) {
    // Hiding under the 3D Wooden Bed & hearing the midnight scream at 36.95s
    queueActor(-2.5, 100.0, 19.6, { role: 'protagonist', facing: 1, pose: 'crouch', expr: t >= 36.9 ? 'shock' : 'fear', scaleMul: 0.0108 });
    if (t >= 36.90) {
      const dt = t - 36.90;
      drawables.push({
        depth: 0.1,
        draw: () => {
          fxRing(W / 2, 460, (dt * 350) % 480, '#f43f5e', 7, 0.85);
          drawParchmentBanner(W/2, 230, 840, 132, '12:00 AM MIDNIGHT // UPSTAIRS', 'MOTHER SCREAMING IN THE BEDROOM!', '#dc2626', true, 1.0);
        }
      });
    }
  } else if (t < 43.25) {
    // Running outside into the 3D Cobblestone Square -> Entire village standing still staring at the house + Real Mother beside them!
    const runP = clamp((t - 38.65) / 1.45, 0, 1);
    queueActor(lerp(0.0, -1.6, runP), 0.0, lerp(23.2, 26.8, runP), {
      role: 'protagonist', facing: -1, pose: runP < 0.92 ? 'run' : 'shock',
      walkPhase: t * 14.0, expr: 'shock', scaleMul: 0.0128
    });
    queueActor(1.35, 0.0, 27.0, { role: 'mother', facing: -1, pose: 'idle', expr: 'shock', scaleMul: 0.0128, seed: 40 });
    queueActor(-3.2, 0.0, 27.5, { role: 'villager', facing: 1, pose: 'idle', expr: 'shock', scaleMul: 0.0122, seed: 41 });
    queueActor(-0.1, 0.0, 28.1, { role: 'villager', facing: 1, pose: 'idle', expr: 'shock', scaleMul: 0.0122, seed: 42 });
    queueActor(2.9, 0.0, 27.6, { role: 'villager', facing: -1, pose: 'idle', expr: 'shock', scaleMul: 0.0122, seed: 43 });
  } else if (t < 46.18) {
    // Low-angle 3D shot looking up at the 2nd-story gable window at (0, 5.15, 22.6):
    // First disguised as Mother, then at 44.50s the Mother mask peels off in the 3D window to reveal the Mimic!
    const morphP = clamp((t - 44.45) / 0.65, 0, 1);
    const pWin = project3D(0.0, 3.85, 22.65, view, proj);
    if (pWin) {
      drawables.push({
        depth: pWin.depth - 0.2,
        draw: () => {
          if (morphP < 0.42) {
            drawStickCharacter({ x: pWin.x, y: pWin.y + 80, scale: pWin.scale * 0.0094, facing: 1, role: 'mother', pose: 'shock', expr: 'scream', talkAmt: 0.9, timeSec: t });
          } else {
            const shake = Math.sin(t * 55) * 7 * morphP;
            drawStickCharacter({ x: pWin.x + shake, y: pWin.y + 80, scale: pWin.scale * 0.0096, facing: 1, role: 'mimic', pose: 'shock', expr: 'scream', talkAmt: 0.9, timeSec: t });
            // Mother face mask peeling off to the right!
            ctx.save();
            ctx.translate(pWin.x + 85 * morphP, pWin.y - 120 + 30 * morphP);
            ctx.rotate(0.48 * morphP);
            ctx.fillStyle = SKIN; ctx.strokeStyle = INK; ctx.lineWidth = 6;
            ctx.beginPath(); ctx.arc(0, 0, 52, -Math.PI * 0.4, Math.PI * 0.6); ctx.closePath();
            ctx.fill(); ctx.stroke();
            ctx.restore();
            fxRing(pWin.x, pWin.y - 110, 120 + ((t * 210) % 160), '#f43f5e', 5.5, 0.8);
          }
          drawParchmentBanner(W/2, 220, 860, 130, '2ND-FLOOR BEDROOM WINDOW // IMPOSTER', 'IT WAS WEARING MY MOTHER\'S FACE!', '#dc2626', true, smoothstep(44.50, 44.85, t));
        }
      });
    }
  } else if (t < 48.60) {
    // Queen Blossom appears with glowing iridescent fairy wings & golden crown, telling everyone to cover their ears!
    queueActor(0.0, 0.0, 25.0, { role: 'queen_blossom', facing: 1, pose: 'cover_ears', expr: 'shock', talkAmt, scaleMul: 0.014 });
    queueActor(-2.2, 0.0, 26.2, { role: 'protagonist', facing: 1, pose: 'cover_ears', expr: 'shock', scaleMul: 0.0125 });
    queueActor(2.2, 0.0, 26.2, { role: 'mother', facing: -1, pose: 'cover_ears', expr: 'shock', scaleMul: 0.0125 });
    queueActor(-3.9, 0.0, 27.0, { role: 'villager', facing: 1, pose: 'cover_ears', expr: 'shock', scaleMul: 0.012, seed: 51 });
    queueActor(3.9, 0.0, 27.0, { role: 'villager', facing: -1, pose: 'cover_ears', expr: 'shock', scaleMul: 0.012, seed: 52 });
  } else if (t < 50.85) {
    // 3D Village Square Twist Reveal with Parchment Comparison Cards + 3D Actors!
    queueActor(-1.15, 0.0, 25.2, { role: 'mimic', facing: 1, pose: 'whisper', talkAmt: 0.7, scaleMul: 0.0128 });
    queueActor(1.15, 0.0, 25.2, { role: 'protagonist', facing: -1, pose: 'froze', expr: 'shock', scaleMul: 0.0128 });
    const pMimic = project3D(-1.15, 1.6, 25.2, view, proj);
    const pHero = project3D(1.15, 1.6, 25.2, view, proj);
    drawables.push({
      depth: 0.05,
      draw: () => {
        if (pMimic) drawWhisperWaves(pMimic.x + 60, pMimic.y - 40, 1, t, '#ec4899', 1.65);
        if (pHero && t >= 49.55) {
          fxRing(pHero.x, pHero.y - 45, 78 + Math.sin(t * 12) * 10, '#dc2626', 6.5, 0.95);
        }
        drawParchmentBanner(W/2, 230, 900, 138, 'MYTH // FALSE BELIEF (CROSSED OUT ✗)', '✗ HUNTING PEOPLE WHO MAKE NOISE', '#dc2626', true, smoothstep(48.60, 48.95, t));
        if (t >= 49.55) {
          drawParchmentBanner(W/2, 410, 900, 138, 'THE DARK TRUTH // REAL TARGET ✓', '✓ HUNTING ANYONE WHO CAN HEAR THEM!', '#15803d', false, smoothstep(49.55, 49.90, t));
        }
      }
    });
  } else {
    // Final Revelation & CTA ("And now, one of them knew I could." / "Would you survive one night in this kingdom? Follow for another world.")
    queueActor(0.0, 0.0, 24.2, { role: 'protagonist', facing: 1, pose: 'cover_ears', expr: 'shock', scaleMul: 0.0138 });
    queueActor(0.0, 3.8, 22.4, { role: 'mimic', facing: 1, pose: 'whisper', scaleMul: 0.0125 });
    if (t >= 52.00) {
      drawables.push({
        depth: 0.05,
        draw: () => drawParchmentBanner(W/2, 250, 900, 165, 'WOULD YOU SURVIVE ONE NIGHT HERE?', 'FOLLOW FOR ANOTHER WORLD', '#15803d', false, smoothstep(52.00, 52.50, t))
      });
    }
  }

  drawables.sort((a, b) => b.depth - a.depth);
  for (const d of drawables) d.draw();

  drawSubtitles(t);
}

// ============================================================================
// 8. INTERACTIVE PLAYER + HEADLESS BATCH CAPTURE API
// ============================================================================
let playing = false, currentT = 0, lastNow = performance.now();
const playBtn = document.getElementById('playBtn');
const scrub = document.getElementById('scrub');
const timeLbl = document.getElementById('timeLbl');

function updateUI() {
  scrub.value = currentT.toFixed(3);
  timeLbl.textContent = `${currentT.toFixed(2)}s / ${DURATION.toFixed(2)}s`;
}
playBtn.addEventListener('click', () => { playing = !playing; lastNow = performance.now(); });
scrub.addEventListener('input', (e) => {
  playing = false;
  currentT = parseFloat(e.target.value) || 0;
  renderFrameAtTime(currentT);
  updateUI();
});
function tick(now) {
  if (playing) {
    const dt = (now - lastNow) / 1000;
    lastNow = now;
    currentT += dt;
    if (currentT >= DURATION) currentT = 0;
    renderFrameAtTime(currentT);
    updateUI();
  }
  requestAnimationFrame(tick);
}

window.seekAndRender = function(timeSec) {
  playing = false;
  currentT = clamp(timeSec, 0, DURATION);
  renderFrameAtTime(currentT);
  updateUI();
  return true;
};

window.renderBatch = function(startFrame, count, fps = 30) {
  playing = false;
  const out = [];
  for (let i = 0; i < count; i++) {
    const f = startFrame + i;
    const t = (f + 0.5) / fps;
    renderFrameAtTime(t);
    out.push(canvas.toDataURL('image/jpeg', 0.90).split(',')[1]);
  }
  return out;
};

if (location.search.includes('headless=1')) document.body.classList.add('headless');
renderFrameAtTime(0.0);
requestAnimationFrame(tick);
</script>
</body>
</html>
'''

html_out = (
    HTML_TEMPLATE
    .replace("__SUBTITLES_JSON__", json.dumps(SUBTITLES))
    .replace("__VOICE_ENV_JSON__", json.dumps(voice_env))
)

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_out)

print(f"Wrote upgraded {OUT_HTML} ({os.path.getsize(OUT_HTML):,} bytes)")
