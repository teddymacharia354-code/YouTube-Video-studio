// Realistic 3D Architectural & Structural World Building (build.ts)
// Features: Haussmann limestone city blocks with zinc mansard roofs, volumetric multi-lobe 3D trees/hedges,
// sightline culling (never blocking camera rays), and the blueprint 3D Eiffel Tower with open 1st-floor gallery,
// real inclined switchback staircases inside piers, and double-deck hydraulic elevator tracks.
import * as THREE from "three";
import { twoTone } from "./shade";

export type V3 = [number, number, number];
export type Kit = Record<string, THREE.Object3D>;
export type Ray = { o: THREE.Vector3; d: THREE.Vector3; len: number; core: boolean };

export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const lam = (col: THREE.ColorRepresentation, map?: THREE.Texture) =>
  twoTone(new THREE.MeshLambertMaterial({ color: col, ...(map ? { map } : {}) }));

export const boxGeo = (wx: number, wy: number, wz: number) => new THREE.BoxGeometry(wx, wy, wz);

/** Sightline Culler: Ensures no background building or tree ever blocks a camera-to-subject ray */
export function blocksSightline(pos: V3, radius: number, rays: Ray[]): boolean {
  const p = V(...pos);
  for (const r of rays) {
    const t = p.clone().sub(r.o).dot(r.d);
    if (t > 1.0 && t < r.len - 1.0) {
      const closest = r.o.clone().addScaledVector(r.d, t);
      if (closest.distanceTo(p) < radius * (r.core ? 1.35 : 0.95)) return true;
    }
  }
  return false;
}
