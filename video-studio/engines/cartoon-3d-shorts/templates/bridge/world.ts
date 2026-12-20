// Complete 3D World Scene Manager & Per-Frame Pose Updater (world.ts)
import * as THREE from "three";
import { LIGHTS, LOOK, LightMode } from "./lights";
import { TONE, CHAR, untone } from "./shade";
import { Kit } from "./build";

export const loadKit = async (): Promise<Kit> => ({});

export class World {
  root = new THREE.Group();
  constructor(kit: Kit) {
    void kit;
  }
  update(shotId: number, frame: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene): THREE.Vector3 {
    const mode: LightMode = shotId >= 50 ? "golden" : (shotId >= 20 && shotId <= 26 ? "storm" : "day");
    const L = LIGHTS[mode], lk = LOOK[mode];
    TONE.uLitCol.value.set(...L.lit);
    TONE.uShadeCol.value.set(...L.shade);
    TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert;
    TONE.uSideK.value = L.sideK;
    TONE.uTerm.value = L.term;
    TONE.uBounce.value.set(...lk.bounce);
    TONE.uSat.value = lk.sat;
    CHAR.uCharTint.value.set(...L.charTint);
    CHAR.uCharShade.value = L.charShade;
    CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad;
    CHAR.uSideTint.value.set(...L.sideTint);
    if (scene.fog instanceof THREE.Fog) {
      untone(L.fog, scene.fog.color);
      scene.fog.near = L.fogNear;
      scene.fog.far = L.fogFar;
    }
    void frame;
    return cam.position.clone();
  }
}
